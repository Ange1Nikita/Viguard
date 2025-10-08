"""
Тесты для хранилища обработанных писем.
"""
import pytest
from pathlib import Path
from app.storage import MessageStorage


@pytest.mark.asyncio
class TestMessageStorage:
    """Тесты для MessageStorage."""
    
    async def test_init_db(self, temp_dir):
        """Тест инициализации базы данных."""
        db_path = temp_dir / "test.db"
        storage = MessageStorage(str(db_path))
        
        await storage.init_db()
        
        # Проверяем что файл БД создан
        assert db_path.exists()
    
    async def test_mark_and_check_processed(self, temp_dir):
        """Тест маркировки и проверки обработанных писем."""
        db_path = temp_dir / "test.db"
        storage = MessageStorage(str(db_path))
        await storage.init_db()
        
        # Письмо ещё не обработано
        is_processed = await storage.is_processed(123, "INBOX")
        assert is_processed is False
        
        # Помечаем как обработанное
        await storage.mark_processed(
            uid=123,
            mailbox="INBOX",
            subject="Test Email",
            message_id="<test@example.com>"
        )
        
        # Теперь должно быть обработано
        is_processed = await storage.is_processed(123, "INBOX")
        assert is_processed is True
    
    async def test_idempotency(self, temp_dir):
        """Тест идемпотентности - повторная маркировка не должна вызывать ошибок."""
        db_path = temp_dir / "test.db"
        storage = MessageStorage(str(db_path))
        await storage.init_db()
        
        # Помечаем дважды
        await storage.mark_processed(123, "INBOX", "Test", "<test@test.com>")
        await storage.mark_processed(123, "INBOX", "Test", "<test@test.com>")
        
        # Должно быть обработано
        assert await storage.is_processed(123, "INBOX") is True
    
    async def test_get_all_processed_uids(self, temp_dir):
        """Тест получения всех обработанных UID."""
        db_path = temp_dir / "test.db"
        storage = MessageStorage(str(db_path))
        await storage.init_db()
        
        # Добавляем несколько UID
        await storage.mark_processed(1, "INBOX", "Test 1", "<1@test.com>")
        await storage.mark_processed(2, "INBOX", "Test 2", "<2@test.com>")
        await storage.mark_processed(3, "SENT", "Test 3", "<3@test.com>")
        
        # Получаем UID для INBOX
        inbox_uids = await storage.get_all_processed_uids("INBOX")
        assert 1 in inbox_uids
        assert 2 in inbox_uids
        assert 3 not in inbox_uids  # Это из другого mailbox
        
        # Получаем UID для SENT
        sent_uids = await storage.get_all_processed_uids("SENT")
        assert 3 in sent_uids
        assert 1 not in sent_uids
    
    async def test_different_mailboxes(self, temp_dir):
        """Тест что одинаковые UID в разных mailbox'ах различаются."""
        db_path = temp_dir / "test.db"
        storage = MessageStorage(str(db_path))
        await storage.init_db()
        
        # Один и тот же UID в разных mailbox'ах
        await storage.mark_processed(100, "INBOX", "Test", "<test@test.com>")
        
        # В INBOX обработан
        assert await storage.is_processed(100, "INBOX") is True
        
        # В SENT не обработан
        assert await storage.is_processed(100, "SENT") is False
    
    async def test_cleanup_old_records(self, temp_dir):
        """Тест очистки старых записей."""
        db_path = temp_dir / "test.db"
        storage = MessageStorage(str(db_path))
        await storage.init_db()
        
        # Добавляем записи
        await storage.mark_processed(1, "INBOX", "Test 1", "<1@test.com>")
        await storage.mark_processed(2, "INBOX", "Test 2", "<2@test.com>")
        
        # Пытаемся удалить записи старше 90 дней
        # (наши записи свежие, поэтому ничего не удалится)
        deleted = await storage.cleanup_old_records(days=90)
        assert deleted == 0
        
        # Проверяем что записи остались
        assert await storage.is_processed(1, "INBOX") is True
        assert await storage.is_processed(2, "INBOX") is True

