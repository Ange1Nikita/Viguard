"""
Настройка логирования через loguru.
"""
import sys
from loguru import logger
from app.settings import settings


def setup_logger() -> None:
    """Настроить логгер приложения."""
    logger.remove()  # Удаляем дефолтный хэндлер
    
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True,
    )
    
    # Дополнительно пишем в файл
    logger.add(
        "data/logs/bot_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="30 days",
        level=settings.log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )
    
    logger.info(f"Logger инициализирован. Уровень: {settings.log_level}")

