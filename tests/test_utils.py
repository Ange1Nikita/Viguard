"""
Тесты для утилит.
"""
import pytest
from pathlib import Path
from app.utils import sanitize_filename, format_email_list, ensure_dir


class TestUtils:
    """Тесты для вспомогательных функций."""
    
    def test_sanitize_filename(self):
        """Тест очистки имён файлов."""
        # Нормальное имя
        assert sanitize_filename("document.pdf") == "document.pdf"
        
        # Недопустимые символы
        assert "/" not in sanitize_filename("folder/file.txt")
        assert "\\" not in sanitize_filename("folder\\file.txt")
        assert ":" not in sanitize_filename("file:name.txt")
        assert "*" not in sanitize_filename("file*.txt")
        
        # Длинное имя
        long_name = "a" * 300 + ".txt"
        result = sanitize_filename(long_name, max_length=200)
        assert len(result) <= 200
        assert result.endswith(".txt")
        
        # Пустое имя
        assert sanitize_filename("") == "unnamed_file"
    
    def test_format_email_list(self):
        """Тест форматирования списка email адресов."""
        # Пустой список
        assert format_email_list([]) == "—"
        
        # Один email
        assert format_email_list(["test@example.com"]) == "test@example.com"
        
        # Несколько email
        emails = ["one@test.com", "two@test.com", "three@test.com"]
        result = format_email_list(emails)
        assert "one@test.com" in result
        assert "two@test.com" in result
        
        # Много email (больше лимита)
        many_emails = [f"user{i}@test.com" for i in range(20)]
        result = format_email_list(many_emails, max_display=5)
        assert "user0@test.com" in result
        assert "ещё 15" in result or "..." in result
    
    def test_ensure_dir(self, temp_dir):
        """Тест создания директории."""
        new_dir = temp_dir / "test" / "nested" / "directory"
        
        # Директория не существует
        assert not new_dir.exists()
        
        # Создаём
        result = ensure_dir(str(new_dir))
        
        # Проверяем
        assert new_dir.exists()
        assert new_dir.is_dir()
        assert result == new_dir
        
        # Повторный вызов не должен вызывать ошибок
        result2 = ensure_dir(str(new_dir))
        assert result2 == new_dir


class TestGracefulShutdown:
    """Тесты для graceful shutdown."""
    
    def test_shutdown_event_creation(self):
        """Тест создания shutdown event."""
        from app.utils import GracefulShutdown
        
        shutdown = GracefulShutdown()
        assert not shutdown.is_shutdown_requested()
    
    def test_shutdown_setup(self):
        """Тест установки обработчиков сигналов."""
        from app.utils import GracefulShutdown
        
        shutdown = GracefulShutdown()
        shutdown.setup()
        
        # После setup обработчики должны быть установлены
        assert not shutdown.is_shutdown_requested()


@pytest.mark.asyncio
class TestAsyncUtils:
    """Тесты для асинхронных утилит."""
    
    async def test_cleanup_temp_files(self, temp_dir):
        """Тест очистки временных файлов."""
        from app.utils import cleanup_temp_files
        
        # Создаём несколько файлов
        (temp_dir / "file1.txt").write_text("test")
        (temp_dir / "file2.txt").write_text("test")
        (temp_dir / "file3.dat").write_text("test")
        
        # Удаляем все .txt файлы
        count = await cleanup_temp_files(str(temp_dir), "*.txt")
        
        assert count == 2
        assert not (temp_dir / "file1.txt").exists()
        assert not (temp_dir / "file2.txt").exists()
        assert (temp_dir / "file3.dat").exists()  # Этот остался
        
        # Удаляем оставшиеся
        count = await cleanup_temp_files(str(temp_dir), "*")
        assert count == 1
    
    async def test_cleanup_nonexistent_dir(self):
        """Тест очистки несуществующей директории."""
        from app.utils import cleanup_temp_files
        
        count = await cleanup_temp_files("/nonexistent/path")
        assert count == 0

