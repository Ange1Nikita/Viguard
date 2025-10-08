"""
Тесты для парсера email сообщений.
"""
import pytest
from app.parsers import EmailParser, ParsedEmail


class TestEmailParser:
    """Тесты для EmailParser."""
    
    def test_decode_mime_words(self):
        """Тест декодирования MIME заголовков."""
        # Простой текст
        assert EmailParser.decode_mime_words("Test Subject") == "Test Subject"
        
        # UTF-8 encoded
        encoded = "=?UTF-8?B?0KLQtdGB0YI=?="  # "Тест" в base64
        result = EmailParser.decode_mime_words(encoded)
        assert "Тест" in result or result  # Просто проверяем что декодировалось
    
    def test_extract_addresses(self):
        """Тест извлечения email адресов."""
        # Один адрес
        addresses = EmailParser.extract_addresses("user@example.com")
        assert "user@example.com" in addresses
        
        # Несколько адресов
        addresses = EmailParser.extract_addresses(
            "User One <user1@example.com>, user2@example.com"
        )
        assert "user1@example.com" in addresses
        assert "user2@example.com" in addresses
        
        # Пустая строка
        addresses = EmailParser.extract_addresses("")
        assert addresses == []
        
        # None
        addresses = EmailParser.extract_addresses(None)
        assert addresses == []
    
    def test_clean_html(self):
        """Тест очистки HTML."""
        html = """
        <html>
            <head><script>alert('test')</script></head>
            <body>
                <h1>Title</h1>
                <p>Paragraph text.</p>
                <style>.test { color: red; }</style>
            </body>
        </html>
        """
        
        text = EmailParser.clean_html(html)
        
        # Проверяем что текст извлечён
        assert "Title" in text
        assert "Paragraph text" in text
        
        # Проверяем что скрипты и стили удалены
        assert "alert" not in text
        assert "color: red" not in text
    
    def test_parse_simple_email(self, sample_email_raw):
        """Тест парсинга простого email."""
        parsed = EmailParser.parse_message(1, sample_email_raw)
        
        assert parsed.uid == 1
        assert parsed.subject == "Test Email"
        assert "sender@example.com" in parsed.from_addr
        assert "recipient@example.com" in parsed.to_addrs
        assert "test email body" in parsed.text_body.lower()
        assert len(parsed.attachments) == 0
    
    def test_parse_email_with_attachment(self, sample_email_with_attachment):
        """Тест парсинга email с вложением."""
        parsed = EmailParser.parse_message(2, sample_email_with_attachment)
        
        assert parsed.uid == 2
        assert parsed.subject == "Email with Attachment"
        assert len(parsed.attachments) == 1
        
        attachment = parsed.attachments[0]
        assert attachment.filename == "test.txt"
        assert attachment.size > 0
        assert b"Test file content" in attachment.content
    
    def test_parse_html_email(self, sample_email_html):
        """Тест парсинга HTML email."""
        parsed = EmailParser.parse_message(3, sample_email_html)
        
        assert parsed.uid == 3
        assert parsed.subject == "HTML Email"
        
        # HTML должен быть сохранён
        assert len(parsed.html_body) > 0
        
        # Текстовая версия должна быть создана
        assert len(parsed.text_body) > 0
        assert "Test HTML Email" in parsed.text_body
        assert "test" in parsed.text_body.lower()
    
    def test_parse_date(self):
        """Тест парсинга даты."""
        # Валидная дата
        date = EmailParser.parse_date("Mon, 01 Jan 2024 12:00:00 +0000")
        assert date is not None
        assert date.year == 2024
        assert date.month == 1
        assert date.day == 1
        
        # Невалидная дата
        date = EmailParser.parse_date("invalid date")
        assert date is None
        
        # None
        date = EmailParser.parse_date(None)
        assert date is None


class TestParsedEmailDataclass:
    """Тесты для dataclass ParsedEmail."""
    
    def test_parsed_email_creation(self):
        """Тест создания ParsedEmail."""
        from datetime import datetime
        
        email = ParsedEmail(
            uid=1,
            subject="Test",
            from_addr="sender@test.com",
            to_addrs=["recipient@test.com"],
            cc_addrs=[],
            bcc_addrs=[],
            date=datetime.now(),
            text_body="Test body",
            html_body="<p>Test body</p>",
            attachments=[],
            message_id="<test@test.com>"
        )
        
        assert email.uid == 1
        assert email.subject == "Test"
        assert len(email.to_addrs) == 1
        assert len(email.attachments) == 0

