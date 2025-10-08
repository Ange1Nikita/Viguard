"""
Парсинг email сообщений (MIME).
"""
import email
from email import policy
from email.message import Message, EmailMessage
from email.header import decode_header
from typing import Optional, List, Tuple
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
from bs4 import BeautifulSoup
from loguru import logger


@dataclass
class EmailAttachment:
    """Вложение письма."""
    filename: str
    content_type: str
    content: bytes
    size: int


@dataclass
class ParsedEmail:
    """Распарсенное письмо."""
    uid: int
    subject: str
    from_addr: str
    to_addrs: List[str]
    cc_addrs: List[str]
    bcc_addrs: List[str]
    date: Optional[datetime]
    text_body: str
    html_body: str
    attachments: List[EmailAttachment]
    message_id: str


class EmailParser:
    """Парсер email сообщений."""
    
    @staticmethod
    def decode_mime_words(s: str) -> str:
        """
        Декодировать MIME-закодированные заголовки.
        
        Args:
            s: Строка с MIME-кодировкой
            
        Returns:
            Декодированная строка
        """
        decoded_fragments = []
        for fragment, encoding in decode_header(s):
            if isinstance(fragment, bytes):
                try:
                    decoded_fragments.append(
                        fragment.decode(encoding or 'utf-8', errors='replace')
                    )
                except (LookupError, UnicodeDecodeError):
                    decoded_fragments.append(fragment.decode('utf-8', errors='replace'))
            else:
                decoded_fragments.append(fragment)
        return ''.join(decoded_fragments)
    
    @staticmethod
    def extract_addresses(header: Optional[str]) -> List[str]:
        """
        Извлечь email адреса из заголовка.
        
        Args:
            header: Строка заголовка (To, Cc, Bcc)
            
        Returns:
            Список email адресов
        """
        if not header:
            return []
        
        # Декодируем заголовок
        decoded = EmailParser.decode_mime_words(header)
        
        # Используем регулярку для извлечения email адресов
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, decoded)
        
        return list(set(emails))  # Убираем дубликаты
    
    @staticmethod
    def clean_html(html: str) -> str:
        """
        Очистить HTML и преобразовать в читаемый текст.
        
        Args:
            html: HTML содержимое
            
        Returns:
            Очищенный текст
        """
        soup = BeautifulSoup(html, 'html.parser')
        
        # Удаляем скрипты и стили
        for script in soup(['script', 'style']):
            script.decompose()
        
        # Получаем текст
        text = soup.get_text(separator='\n')
        
        # Убираем лишние пустые строки
        lines = [line.strip() for line in text.splitlines()]
        lines = [line for line in lines if line]
        
        return '\n'.join(lines)
    
    @staticmethod
    def extract_body(msg: EmailMessage) -> Tuple[str, str]:
        """
        Извлечь текстовое тело письма.
        
        Args:
            msg: Email сообщение
            
        Returns:
            Кортеж (plain_text, html_text)
        """
        plain_text = ""
        html_text = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                # Пропускаем вложения
                if "attachment" in content_disposition:
                    continue
                
                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        decoded = payload.decode(charset, errors='replace')
                        
                        if content_type == "text/plain":
                            plain_text += decoded
                        elif content_type == "text/html":
                            html_text += decoded
                except Exception as e:
                    logger.warning(f"Ошибка при декодировании части письма: {e}")
        else:
            # Не multipart сообщение
            content_type = msg.get_content_type()
            try:
                payload = msg.get_payload(decode=True)
                if payload:
                    charset = msg.get_content_charset() or 'utf-8'
                    decoded = payload.decode(charset, errors='replace')
                    
                    if content_type == "text/plain":
                        plain_text = decoded
                    elif content_type == "text/html":
                        html_text = decoded
            except Exception as e:
                logger.warning(f"Ошибка при декодировании письма: {e}")
        
        return plain_text.strip(), html_text.strip()
    
    @staticmethod
    def extract_attachments(msg: EmailMessage) -> List[EmailAttachment]:
        """
        Извлечь вложения из письма.
        
        Args:
            msg: Email сообщение
            
        Returns:
            Список вложений
        """
        attachments = []
        
        for part in msg.walk():
            content_disposition = str(part.get("Content-Disposition", ""))
            
            # Ищем вложения
            if "attachment" in content_disposition or part.get_filename():
                filename = part.get_filename()
                
                if filename:
                    # Декодируем имя файла
                    filename = EmailParser.decode_mime_words(filename)
                    
                    try:
                        content = part.get_payload(decode=True)
                        if content:
                            attachment = EmailAttachment(
                                filename=filename,
                                content_type=part.get_content_type(),
                                content=content,
                                size=len(content)
                            )
                            attachments.append(attachment)
                            logger.debug(
                                f"Найдено вложение: {filename} "
                                f"({attachment.size} bytes, {attachment.content_type})"
                            )
                    except Exception as e:
                        logger.warning(f"Ошибка при извлечении вложения {filename}: {e}")
        
        return attachments
    
    @staticmethod
    def parse_date(date_str: Optional[str]) -> Optional[datetime]:
        """
        Распарсить дату письма.
        
        Args:
            date_str: Строка с датой
            
        Returns:
            Объект datetime или None
        """
        if not date_str:
            return None
        
        try:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
        except Exception as e:
            logger.warning(f"Не удалось распарсить дату '{date_str}': {e}")
            return None
    
    @classmethod
    def parse_message(cls, uid: int, raw_email: bytes) -> ParsedEmail:
        """
        Распарсить email сообщение.
        
        Args:
            uid: UID письма
            raw_email: Сырые байты письма
            
        Returns:
            Объект ParsedEmail
        """
        msg = email.message_from_bytes(raw_email, policy=policy.default)
        
        # Извлекаем заголовки
        subject = cls.decode_mime_words(msg.get("Subject", "(без темы)"))
        from_addr = cls.decode_mime_words(msg.get("From", ""))
        to_addrs = cls.extract_addresses(msg.get("To"))
        cc_addrs = cls.extract_addresses(msg.get("Cc"))
        bcc_addrs = cls.extract_addresses(msg.get("Bcc"))
        date = cls.parse_date(msg.get("Date"))
        message_id = msg.get("Message-ID", "")
        
        # Извлекаем тело
        plain_text, html_text = cls.extract_body(msg)
        
        # Если нет plain text, но есть HTML - конвертируем
        if not plain_text and html_text:
            plain_text = cls.clean_html(html_text)
        
        # Извлекаем вложения
        attachments = cls.extract_attachments(msg)
        
        parsed = ParsedEmail(
            uid=uid,
            subject=subject,
            from_addr=from_addr,
            to_addrs=to_addrs,
            cc_addrs=cc_addrs,
            bcc_addrs=bcc_addrs,
            date=date,
            text_body=plain_text,
            html_body=html_text,
            attachments=attachments,
            message_id=message_id
        )
        
        logger.info(
            f"Письмо UID={uid} распарсено: '{subject}', "
            f"вложений: {len(attachments)}"
        )
        
        return parsed

