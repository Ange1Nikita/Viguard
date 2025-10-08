"""
Вспомогательные утилиты.
"""
import asyncio
import signal
from typing import Optional
from pathlib import Path
from loguru import logger


class GracefulShutdown:
    """Контекст для graceful shutdown при получении SIGINT/SIGTERM."""
    
    def __init__(self):
        self.shutdown_event = asyncio.Event()
        self._original_sigint = None
        self._original_sigterm = None
    
    def setup(self) -> None:
        """Установить обработчики сигналов."""
        self._original_sigint = signal.signal(signal.SIGINT, self._signal_handler)
        self._original_sigterm = signal.signal(signal.SIGTERM, self._signal_handler)
        logger.info("Graceful shutdown handlers установлены")
    
    def _signal_handler(self, signum, frame) -> None:
        """Обработчик сигналов остановки."""
        logger.warning(f"Получен сигнал {signal.Signals(signum).name}, начинаем graceful shutdown...")
        self.shutdown_event.set()
    
    async def wait(self) -> None:
        """Ждать сигнала остановки."""
        await self.shutdown_event.wait()
    
    def is_shutdown_requested(self) -> bool:
        """Проверить, был ли запрошен shutdown."""
        return self.shutdown_event.is_set()


def ensure_dir(path: str) -> Path:
    """Создать директорию если не существует."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def sanitize_filename(filename: str, max_length: int = 200) -> str:
    """
    Очистить имя файла от недопустимых символов.
    
    Args:
        filename: Исходное имя файла
        max_length: Максимальная длина имени
        
    Returns:
        Безопасное имя файла
    """
    import re
    # Убираем недопустимые символы для Windows/Linux
    safe_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', filename)
    # Ограничиваем длину
    if len(safe_name) > max_length:
        name_part, ext = Path(safe_name).stem, Path(safe_name).suffix
        safe_name = name_part[:max_length - len(ext)] + ext
    return safe_name or "unnamed_file"


async def cleanup_temp_files(temp_dir: str, pattern: str = "*") -> int:
    """
    Удалить временные файлы.
    
    Args:
        temp_dir: Директория с временными файлами
        pattern: Паттерн для поиска файлов
        
    Returns:
        Количество удаленных файлов
    """
    import aiofiles.os
    
    count = 0
    temp_path = Path(temp_dir)
    
    if not temp_path.exists():
        return 0
    
    for file_path in temp_path.glob(pattern):
        if file_path.is_file():
            try:
                await aiofiles.os.remove(str(file_path))
                count += 1
            except Exception as e:
                logger.warning(f"Не удалось удалить {file_path}: {e}")
    
    return count


def format_email_list(emails: list[str], max_display: int = 10) -> str:
    """
    Форматировать список email адресов для отображения.
    
    Args:
        emails: Список email адресов
        max_display: Максимальное количество адресов для отображения
        
    Returns:
        Отформатированная строка
    """
    if not emails:
        return "—"
    
    if len(emails) <= max_display:
        return ", ".join(emails)
    
    displayed = ", ".join(emails[:max_display])
    remaining = len(emails) - max_display
    return f"{displayed} ... (ещё {remaining})"

