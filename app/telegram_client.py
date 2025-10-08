"""
Telegram клиент для отправки сообщений и файлов.
"""
import asyncio
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime
import zipfile

from aiogram import Bot
from aiogram.types import (
    InputFile,
    InputMediaPhoto,
    InputMediaVideo,
    InputMediaDocument,
    FSInputFile,
)
from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter
from loguru import logger
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from app.settings import settings
from app.parsers import ParsedEmail, EmailAttachment
from app.utils import sanitize_filename, format_email_list


class TelegramClient:
    """Клиент для отправки сообщений в Telegram."""
    
    def __init__(self):
        self.bot = Bot(token=settings.telegram_bot_token)
        self.chat_id = settings.telegram_chat_id
    
    async def close(self) -> None:
        """Закрыть соединение с Telegram."""
        await self.bot.session.close()
    
    def _extract_date_from_subject(self, subject: str) -> str:
        """
        Извлечь дату из темы письма.
        
        Args:
            subject: Тема письма
            
        Returns:
            Дата в формате DD.MM.YYYY HH:MM:SS или пустая строка
        """
        import re
        from datetime import datetime
        
        # Паттерн для даты в формате: YYYY-MM-DD HH:MM:SS
        pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})'
        match = re.search(pattern, subject)
        
        if match:
            date_str = match.group(1)
            try:
                # Парсим дату из темы
                dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
                # Форматируем в нужный формат
                return dt.strftime("%d.%m.%Y %H:%M:%S")
            except Exception as e:
                logger.warning(f"Не удалось распарсить дату из темы: {e}")
                return ""
        
        return ""
    
    def _format_message_header(self, email: ParsedEmail) -> str:
        """
        Форматировать заголовок сообщения с метаданными письма (компактный формат).
        
        Args:
            email: Распарсенное письмо
            
        Returns:
            Форматированная строка
        """
        lines = []
        
        # Тема
        lines.append(f"<b>Тема:</b> {email.subject}")
        
        # Кому
        if email.to_addrs:
            to_list = ", ".join(email.to_addrs[:3])  # Первые 3 адреса
            if len(email.to_addrs) > 3:
                to_list += f" и ещё {len(email.to_addrs) - 3}"
            lines.append(f"<b>Кому:</b> {to_list}")
        
        # Дата (извлекаем из темы письма)
        date_from_subject = self._extract_date_from_subject(email.subject)
        if date_from_subject:
            lines.append(f"<b>Дата:</b> {date_from_subject}")
        elif email.date:
            # Если не удалось извлечь из темы - используем дату из заголовка
            date_str = email.date.strftime("%d.%m.%Y %H:%M:%S")
            lines.append(f"<b>Дата:</b> {date_str}")
        
        # Вложения
        if email.attachments:
            lines.append(f"<b>Вложений:</b> {len(email.attachments)}")
        
        return "\n".join(lines)
    
    async def _save_attachment_to_temp(
        self,
        attachment: EmailAttachment,
        temp_dir: str
    ) -> Path:
        """
        Сохранить вложение во временную папку.
        
        Args:
            attachment: Вложение
            temp_dir: Временная директория
            
        Returns:
            Путь к сохранённому файлу
        """
        import aiofiles
        from app.utils import ensure_dir
        
        ensure_dir(temp_dir)
        
        safe_filename = sanitize_filename(attachment.filename)
        file_path = Path(temp_dir) / f"{attachment.size}_{safe_filename}"
        
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(attachment.content)
        
        return file_path
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(TelegramAPIError),
        reraise=True
    )
    async def send_text_message(self, text: str) -> int:
        """
        Отправить текстовое сообщение.
        
        Args:
            text: Текст сообщения
            
        Returns:
            ID отправленного сообщения
        """
        message = await self.bot.send_message(
            chat_id=self.chat_id,
            text=text,
            parse_mode="HTML"
        )
        return message.message_id
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(TelegramAPIError),
        reraise=True
    )
    async def send_document(self, file_path: Path, caption: str = "") -> int:
        """
        Отправить файл как документ.
        
        Args:
            file_path: Путь к файлу
            caption: Подпись
            
        Returns:
            ID отправленного сообщения
        """
        document = FSInputFile(str(file_path))
        message = await self.bot.send_document(
            chat_id=self.chat_id,
            document=document,
            caption=caption[:1024] if caption else None
        )
        return message.message_id
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(TelegramAPIError),
        reraise=True
    )
    async def send_photo(self, file_path: Path, caption: str = "") -> int:
        """
        Отправить фото.
        
        Args:
            file_path: Путь к файлу
            caption: Подпись
            
        Returns:
            ID отправленного сообщения
        """
        photo = FSInputFile(str(file_path))
        message = await self.bot.send_photo(
            chat_id=self.chat_id,
            photo=photo,
            caption=caption[:1024] if caption else None
        )
        return message.message_id
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(TelegramAPIError),
        reraise=True
    )
    async def send_video(self, file_path: Path, caption: str = "") -> int:
        """
        Отправить видео.
        
        Args:
            file_path: Путь к файлу
            caption: Подпись
            
        Returns:
            ID отправленного сообщения
        """
        video = FSInputFile(str(file_path))
        message = await self.bot.send_video(
            chat_id=self.chat_id,
            video=video,
            caption=caption[:1024] if caption else None
        )
        return message.message_id
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(TelegramAPIError),
        reraise=True
    )
    async def send_media_group(self, media_files: List[Path], media_type: str = "photo") -> List[int]:
        """
        Отправить медиагруппу (до 10 файлов).
        
        Args:
            media_files: Список путей к файлам
            media_type: Тип медиа ('photo', 'video', 'document')
            
        Returns:
            Список ID отправленных сообщений
        """
        if not media_files:
            return []
        
        # Telegram поддерживает до 10 файлов в медиагруппе
        media_files = media_files[:10]
        
        media = []
        for file_path in media_files:
            input_file = FSInputFile(str(file_path))
            
            if media_type == "photo":
                media.append(InputMediaPhoto(media=input_file))
            elif media_type == "video":
                media.append(InputMediaVideo(media=input_file))
            else:
                media.append(InputMediaDocument(media=input_file))
        
        messages = await self.bot.send_media_group(
            chat_id=self.chat_id,
            media=media
        )
        
        return [msg.message_id for msg in messages]
    
    async def send_email(self, email: ParsedEmail) -> bool:
        """
        Отправить письмо в Telegram.
        
        Args:
            email: Распарсенное письмо
            
        Returns:
            True если успешно отправлено
        """
        try:
            # Обработка flood control с автоматическим retry
            return await self._send_email_with_retry(email)
        except Exception as e:
            logger.error(f"Ошибка при отправке письма UID={email.uid} в Telegram: {e}")
            return False
    
    async def _send_email_with_retry(self, email: ParsedEmail, max_retries: int = 3) -> bool:
        """
        Отправить письмо с автоматическим retry при flood control.
        
        Args:
            email: Распарсенное письмо
            max_retries: Максимальное количество попыток
            
        Returns:
            True если успешно отправлено
        """
        for attempt in range(max_retries):
            try:
                return await self._do_send_email(email)
            except TelegramRetryAfter as e:
                retry_after = e.retry_after + 1  # +1 секунда для надёжности
                logger.warning(
                    f"Flood control: ждём {retry_after} секунд "
                    f"(попытка {attempt + 1}/{max_retries})"
                )
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_after)
                else:
                    raise
        return False
    
    async def _do_send_email(self, email: ParsedEmail) -> bool:
        """
        Непосредственная отправка письма (без retry логики).
        
        Args:
            email: Распарсенное письмо
            
        Returns:
            True если успешно отправлено
        """
        try:
            # 1. Отправляем компактное описание
            description = self._format_message_header(email)
            await self.send_text_message(description)
            logger.info(f"✓ Отправлено описание письма UID={email.uid}")
            
            # Небольшая задержка
            await asyncio.sleep(0.5)
            
            # 2. Отправляем вложения (архив + видео)
            if email.attachments:
                await self._send_attachments(email)
            else:
                logger.info("Вложений нет")
            
            return True
        except TelegramRetryAfter:
            # Пробрасываем дальше для retry логики
            raise
        except Exception as e:
            # Другие ошибки логируем и возвращаем False
            logger.error(f"Критическая ошибка при отправке UID={email.uid}: {e}")
            raise
    
    async def _create_zip_archive(
        self, 
        files: List[Path], 
        archive_name: str
    ) -> Path:
        """
        Создать ZIP архив из файлов.
        
        Args:
            files: Список путей к файлам
            archive_name: Имя архива
            
        Returns:
            Путь к созданному архиву
        """
        archive_path = Path(settings.temp_dir) / archive_name
        
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in files:
                # Добавляем файл в архив с его именем (без пути)
                zipf.write(file_path, file_path.name)
        
        logger.info(f"Создан архив {archive_name} ({len(files)} файлов)")
        return archive_path
    
    async def _send_attachments(self, email: ParsedEmail) -> None:
        """
        Отправить все вложения письма.
        Файлы (кроме видео) упаковываются в ZIP архив.
        
        Args:
            email: Распарсенное письмо
        """
        # Группируем вложения по типам
        videos = []
        other_files = []  # Фото + документы
        
        # Сохраняем вложения во временные файлы
        temp_files = []
        
        for attachment in email.attachments:
            file_path = await self._save_attachment_to_temp(attachment, settings.temp_dir)
            temp_files.append(file_path)
            
            # Определяем тип по content_type И по расширению
            is_video = (
                attachment.content_type.startswith("video/") or
                file_path.suffix.lower() in ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.3gp']
            )
            
            if is_video:
                # Видео отправляем отдельно
                videos.append(file_path)
                logger.debug(f"Видео: {file_path.name} (type: {attachment.content_type})")
            else:
                # Всё остальное (фото, документы) в архив
                other_files.append(file_path)
                logger.debug(f"В архив: {file_path.name} (type: {attachment.content_type})")
        
        try:
            # 1. Создаём и отправляем архив с файлами (если есть)
            if other_files:
                # Создаём имя архива на основе темы письма
                safe_subject = "".join(c for c in email.subject[:50] if c.isalnum() or c in (' ', '-', '_'))
                archive_name = f"{safe_subject}_файлы.zip" if safe_subject else f"email_{email.uid}_files.zip"
                
                # Создаём архив
                archive_path = await self._create_zip_archive(other_files, archive_name)
                temp_files.append(archive_path)
                
                # Отправляем архив
                await self.send_document(archive_path, caption=f"📁 Вложения ({len(other_files)} файлов)")
                logger.info(f"✓ Отправлен архив с {len(other_files)} файлами")
                
                # Небольшая задержка
                await asyncio.sleep(1.0)
            
            # 2. Отправляем видео по одному
            for i, video in enumerate(videos):
                try:
                    await self.send_video(video, caption=f"🎥 {video.name}")
                    logger.info(f"✓ Отправлено видео: {video.name}")
                except Exception as e:
                    # Если не удалось как видео - отправляем как документ
                    logger.warning(f"Не удалось отправить как видео, отправляем как документ: {e}")
                    await self.send_document(video, caption=f"🎥 {video.name}")
                    logger.info(f"✓ Отправлено видео (как документ): {video.name}")
                
                # Задержка между видео
                if i < len(videos) - 1:
                    await asyncio.sleep(1.0)
            
            if videos:
                logger.info(f"✓ Отправлено видео: {len(videos)} шт")
            
        finally:
            # Удаляем временные файлы
            import aiofiles.os
            for temp_file in temp_files:
                try:
                    await aiofiles.os.remove(temp_file)
                except Exception as e:
                    logger.warning(f"Не удалось удалить временный файл {temp_file}: {e}")

