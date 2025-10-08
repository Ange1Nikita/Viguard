"""
IMAP клиент с поддержкой IDLE для мониторинга новых писем.
"""
import asyncio
from typing import Optional, List, Set
import aioimaplib
from loguru import logger
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from app.settings import settings
from app.storage import MessageStorage


class IMAPClient:
    """IMAP клиент для работы с Gmail."""
    
    def __init__(self, storage: MessageStorage):
        self.storage = storage
        self.client: Optional[aioimaplib.IMAP4_SSL] = None
        self.is_connected = False
        self._idle_task: Optional[asyncio.Task] = None
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=60),
        retry=retry_if_exception_type((aioimaplib.AioImapException, ConnectionError)),
        reraise=True
    )
    async def connect(self) -> None:
        """Подключиться к IMAP серверу."""
        logger.info(f"Подключение к IMAP: {settings.imap_host}:{settings.imap_port}")
        
        self.client = aioimaplib.IMAP4_SSL(
            host=settings.imap_host,
            port=settings.imap_port,
            timeout=30
        )
        
        await self.client.wait_hello_from_server()
        
        # Аутентификация
        if settings.use_xoauth2:
            logger.info("Аутентификация через XOAUTH2")
            auth_string = f"user={settings.imap_user}\x01auth=Bearer {settings.imap_auth_token}\x01\x01"
            response = await self.client.authenticate("XOAUTH2", lambda x: auth_string)
        else:
            logger.info("Аутентификация через пароль")
            response = await self.client.login(settings.imap_user, settings.imap_auth_token)
        
        if response.result != "OK":
            raise aioimaplib.AioImapException(f"Ошибка аутентификации: {response}")
        
        self.is_connected = True
        logger.info("✓ Успешно подключились к IMAP")
    
    async def disconnect(self) -> None:
        """Отключиться от IMAP сервера."""
        if self._idle_task:
            self._idle_task.cancel()
            try:
                await self._idle_task
            except asyncio.CancelledError:
                pass
        
        if self.client and self.is_connected:
            try:
                await self.client.logout()
                logger.info("Отключились от IMAP")
            except Exception as e:
                logger.warning(f"Ошибка при отключении: {e}")
            finally:
                self.is_connected = False
    
    async def select_mailbox(self, mailbox: str = None) -> None:
        """
        Выбрать mailbox для работы.
        
        Args:
            mailbox: Имя mailbox (по умолчанию из настроек)
        """
        if not self.client or not self.is_connected:
            raise RuntimeError("IMAP клиент не подключен")
        
        mailbox = mailbox or settings.imap_sent_mailbox
        
        # Пробуем несколько вариантов названия папки "Отправленные"
        possible_names = [
            mailbox,
            "[Gmail]/Sent Mail",
            "[Gmail]/Отправленные",
            "Sent",
            "Отправленные"
        ]
        
        selected = False
        for name in possible_names:
            try:
                response = await self.client.select(name)
                if response.result == "OK":
                    logger.info(f"✓ Выбран mailbox: {name}")
                    selected = True
                    break
            except Exception as e:
                logger.debug(f"Не удалось выбрать mailbox '{name}': {e}")
                continue
        
        if not selected:
            raise aioimaplib.AioImapException(
                f"Не удалось выбрать ни один из mailbox: {possible_names}"
            )
    
    async def fetch_new_uids(self) -> List[int]:
        """
        Получить список новых UID писем (которые ещё не обработаны).
        
        Returns:
            Список новых UID
        """
        if not self.client or not self.is_connected:
            raise RuntimeError("IMAP клиент не подключен")
        
        # Обновляем состояние mailbox (чтобы видеть только что пришедшие письма)
        await self.client.noop()
        
        # Получаем все UID в mailbox
        response = await self.client.uid_search("ALL")
        
        if response.result != "OK":
            logger.warning(f"Ошибка при поиске писем: {response}")
            return []
        
        # Парсим UID из ответа
        uid_data = response.lines[0].decode('utf-8') if response.lines else ""
        all_uids = [int(uid) for uid in uid_data.split() if uid.isdigit()]
        
        # Получаем уже обработанные UID
        processed_uids = await self.storage.get_all_processed_uids(settings.imap_sent_mailbox)
        
        # Находим новые
        new_uids = [uid for uid in all_uids if uid not in processed_uids]
        
        if new_uids:
            logger.info(f"Найдено {len(new_uids)} новых писем (всего: {len(all_uids)})")
        
        return sorted(new_uids)
    
    async def fetch_email_by_uid(self, uid: int) -> Optional[bytes]:
        """
        Получить письмо по UID.
        
        Args:
            uid: UID письма
            
        Returns:
            Сырые байты письма или None
        """
        if not self.client or not self.is_connected:
            raise RuntimeError("IMAP клиент не подключен")
        
        try:
            response = await self.client.uid("fetch", str(uid), "(RFC822)")
            
            if response.result != "OK":
                logger.warning(f"Ошибка при получении письма UID={uid}: {response}")
                return None
            
            # Извлекаем тело письма из ответа
            for line in response.lines:
                if isinstance(line, bytes) and b"RFC822" in line:
                    # Следующая строка содержит само письмо
                    idx = response.lines.index(line)
                    if idx + 1 < len(response.lines):
                        return response.lines[idx + 1]
            
            logger.warning(f"Не удалось извлечь тело письма UID={uid}")
            return None
            
        except Exception as e:
            logger.error(f"Ошибка при получении письма UID={uid}: {e}")
            return None
    
    async def delete_email(self, uid: int) -> bool:
        """
        Удалить письмо (пометить как удалённое и выполнить EXPUNGE).
        
        Args:
            uid: UID письма
            
        Returns:
            True если успешно удалено
        """
        if not self.client or not self.is_connected:
            raise RuntimeError("IMAP клиент не подключен")
        
        if settings.safe_mode:
            logger.info(f"SAFE_MODE: пропускаем удаление письма UID={uid}")
            return True
        
        try:
            # Помечаем как удалённое
            response = await self.client.uid("store", str(uid), "+FLAGS", r"(\Deleted)")
            
            if response.result != "OK":
                logger.warning(f"Ошибка при пометке письма как удалённое UID={uid}: {response}")
                return False
            
            # Выполняем EXPUNGE для окончательного удаления
            response = await self.client.expunge()
            
            if response.result != "OK":
                logger.warning(f"Ошибка при EXPUNGE: {response}")
                return False
            
            logger.info(f"✓ Письмо UID={uid} успешно удалено")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при удалении письма UID={uid}: {e}")
            return False
    
    async def idle_loop(self, callback, shutdown_event: asyncio.Event) -> None:
        """
        IDLE цикл для мониторинга новых писем.
        
        Args:
            callback: Асинхронная функция для обработки новых писем
            shutdown_event: Event для остановки цикла
        """
        while not shutdown_event.is_set():
            try:
                if not self.is_connected:
                    await self.connect()
                    await self.select_mailbox()
                
                logger.info("Запускаем IDLE режим...")
                
                # Запускаем IDLE
                idle_task = await self.client.idle_start(timeout=settings.poll_idle_timeout_sec)
                
                # Ждём события или таймаута
                try:
                    while not shutdown_event.is_set():
                        # Проверяем события с небольшим таймаутом
                        msg = await asyncio.wait_for(
                            self.client.wait_server_push(),
                            timeout=1.0
                        )
                        
                        if msg:
                            logger.debug(f"IDLE событие: {msg}")
                            
                            # Если есть новые письма
                            if b"EXISTS" in msg or b"RECENT" in msg:
                                logger.info("Обнаружены новые письма!")
                                
                                # Останавливаем IDLE
                                await self.client.idle_done()
                                
                                # Обрабатываем новые письма
                                await callback()
                                
                                # Перезапускаем IDLE
                                break
                        
                except asyncio.TimeoutError:
                    # Нормальная ситуация - продолжаем ждать
                    pass
                
                # Завершаем IDLE если не завершили ранее
                try:
                    await self.client.idle_done()
                except:
                    pass
                
                logger.info("IDLE цикл завершён, переподключение...")
                await self.disconnect()
                
            except asyncio.CancelledError:
                logger.info("IDLE цикл отменён")
                break
            except Exception as e:
                logger.error(f"Ошибка в IDLE цикле: {e}")
                await self.disconnect()
                
                if not shutdown_event.is_set():
                    logger.info("Переподключение через 10 секунд...")
                    try:
                        await asyncio.wait_for(shutdown_event.wait(), timeout=10.0)
                        break  # Shutdown запрошен
                    except asyncio.TimeoutError:
                        pass  # Продолжаем работу

