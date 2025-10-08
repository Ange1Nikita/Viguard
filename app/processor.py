"""
Процессор для обработки писем: парсинг, отправка, удаление.
"""
import asyncio
from typing import List
from loguru import logger

from app.imap_client import IMAPClient
from app.telegram_client import TelegramClient
from app.parsers import EmailParser, ParsedEmail
from app.storage import MessageStorage
from app.settings import settings


class EmailProcessor:
    """Процессор для обработки email сообщений."""
    
    def __init__(
        self,
        imap_client: IMAPClient,
        telegram_client: TelegramClient,
        storage: MessageStorage
    ):
        self.imap = imap_client
        self.telegram = telegram_client
        self.storage = storage
        self.parser = EmailParser()
        
        # Семафор для ограничения параллельной обработки
        # Уменьшено до 1 для избежания SSL ошибок с Gmail IMAP
        self._semaphore = asyncio.Semaphore(1)  # Максимум 1 письмо одновременно
    
    async def process_new_emails(self, shutdown_event: asyncio.Event = None) -> None:
        """Обработать все новые письма из mailbox."""
        try:
            # Получаем список новых UID
            new_uids = await self.imap.fetch_new_uids()
            
            if not new_uids:
                logger.debug("Новых писем нет")
                return
            
            logger.info(f"Начинаем обработку {len(new_uids)} новых писем")
            
            # Обрабатываем письма последовательно с задержками
            results = []
            for i, uid in enumerate(new_uids):
                # Проверяем флаг shutdown
                if shutdown_event and shutdown_event.is_set():
                    logger.warning(f"Shutdown запрошен, прерываем обработку (обработано {i}/{len(new_uids)})")
                    break
                
                result = await self._process_single_email(uid)
                results.append(result)
                
                # Задержка между письмами (избегаем Telegram rate limiting)
                if i < len(new_uids) - 1:  # Не задерживаем после последнего
                    # Используем wait вместо sleep для быстрого прерывания
                    delay = 5.0  # 5 секунд между письмами
                    if shutdown_event:
                        try:
                            await asyncio.wait_for(shutdown_event.wait(), timeout=delay)
                            break  # Если shutdown установлен - выходим
                        except asyncio.TimeoutError:
                            pass  # Timeout - продолжаем
                    else:
                        await asyncio.sleep(delay)
            
            # Подсчитываем результаты
            success_count = sum(1 for r in results if r is True)
            error_count = sum(1 for r in results if isinstance(r, Exception) or r is False)
            
            logger.info(
                f"Обработка завершена: успешно={success_count}, ошибок={error_count}"
            )
            logger.info("→ process_new_emails завершается")
            
        except Exception as e:
            logger.error(f"Ошибка при обработке новых писем: {e}", exc_info=True)
            raise
    
    async def _process_single_email(self, uid: int) -> bool:
        """
        Обработать одно письмо.
        
        Args:
            uid: UID письма
            
        Returns:
            True если успешно обработано
        """
        async with self._semaphore:
            try:
                # Проверяем, не обработано ли уже (идемпотентность)
                if await self.storage.is_processed(uid, settings.imap_sent_mailbox):
                    logger.debug(f"Письмо UID={uid} уже обработано, пропускаем")
                    return True
                
                logger.info(f"Обработка письма UID={uid}")
                
                # 1. Получаем сырое письмо
                raw_email = await self.imap.fetch_email_by_uid(uid)
                if not raw_email:
                    logger.warning(f"Не удалось получить письмо UID={uid}")
                    return False
                
                # 2. Парсим письмо
                parsed_email = self.parser.parse_message(uid, raw_email)
                
                # 3. Отправляем в Telegram
                success = await self.telegram.send_email(parsed_email)
                
                if not success:
                    logger.error(f"Не удалось отправить письмо UID={uid} в Telegram")
                    return False
                
                logger.info(f"✓ Письмо UID={uid} успешно отправлено в Telegram")
                
                # 4. Помечаем как обработанное
                await self.storage.mark_processed(
                    uid=uid,
                    mailbox=settings.imap_sent_mailbox,
                    subject=parsed_email.subject,
                    message_id=parsed_email.message_id
                )
                
                # 5. Удаляем из почты (если не SAFE_MODE)
                deleted = await self.imap.delete_email(uid)
                
                if not deleted:
                    logger.warning(
                        f"Не удалось удалить письмо UID={uid}, "
                        "но оно уже отправлено и помечено как обработанное"
                    )
                
                return True
                
            except Exception as e:
                logger.error(f"Ошибка при обработке письма UID={uid}: {e}", exc_info=True)
                return False
    
    async def sync_existing_emails(self) -> None:
        """
        Синхронизировать существующие письма при старте.
        Обрабатываются только новые письма, которых нет в БД.
        """
        logger.info("Начинаем синхронизацию существующих писем...")
        
        try:
            await self.imap.connect()
            await self.imap.select_mailbox()
            
            # Обрабатываем новые письма
            await self.process_new_emails()
            
            logger.info("✓ Синхронизация завершена")
            
        except Exception as e:
            logger.error(f"Ошибка при синхронизации: {e}", exc_info=True)
    
    async def start_monitoring(self, shutdown_event: asyncio.Event) -> None:
        """
        Запустить мониторинг новых писем через активный опрос каждые 5 секунд.
        
        Args:
            shutdown_event: Event для остановки мониторинга
        """
        logger.info("🔄 Запускаем активный мониторинг новых писем...")
        logger.info("   • После обработки писем - сразу проверяем новые")
        logger.info("   • Если новых нет - ждём 5 секунд и проверяем снова")
        logger.info("")
        
        check_interval = 5  # Проверка каждые 5 секунд если нет писем
        iteration = 0
        
        while not shutdown_event.is_set():
            iteration += 1
            from datetime import datetime
            current_time = datetime.now().strftime("%H:%M:%S")
            logger.info(f"━━━ [{current_time}] Проверка #{iteration} ━━━")
            try:
                # Проверяем соединение
                if not self.imap.is_connected:
                    logger.info("Переподключение к IMAP...")
                    await self.imap.connect()
                    await self.imap.select_mailbox()
                
                # Проверяем новые письма
                new_uids = await self.imap.fetch_new_uids()
                
                if new_uids:
                    # Есть новые письма - обрабатываем
                    logger.info(f"✉️  Найдено {len(new_uids)} новых писем - обрабатываем")
                    await self.process_new_emails(shutdown_event)
                    logger.info("✅ Обработка завершена, СРАЗУ проверяем новые письма...")
                    continue  # Идём на следующую итерацию БЕЗ задержки
                else:
                    # Нет новых писем - ждём 5 секунд
                    logger.info("⏳ Новых писем нет, ждём 5 секунд...")
                
                # Если shutdown запрошен - выходим
                if shutdown_event.is_set():
                    break
                
                # Ждём 5 секунд или до shutdown
                try:
                    await asyncio.wait_for(
                        shutdown_event.wait(), 
                        timeout=check_interval
                    )
                    break  # Shutdown запрошен
                except asyncio.TimeoutError:
                    pass  # Таймаут - продолжаем работу
                
            except asyncio.CancelledError:
                logger.info("Мониторинг отменён")
                break
            except Exception as e:
                logger.error(f"❌ Ошибка в цикле мониторинга: {e}", exc_info=True)
                await self.imap.disconnect()
                
                if not shutdown_event.is_set():
                    logger.info("Переподключение через 10 секунд...")
                    try:
                        await asyncio.wait_for(
                            shutdown_event.wait(),
                            timeout=10.0
                        )
                        logger.info("Shutdown получен во время ожидания")
                        break  # Shutdown запрошен
                    except asyncio.TimeoutError:
                        logger.info("🔄 Переподключаемся...")
                        pass  # Продолжаем работу
        
        logger.info(f"⛔ Мониторинг остановлен (всего итераций: {iteration})")

