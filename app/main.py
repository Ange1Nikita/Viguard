"""
Главный модуль приложения.
"""
import asyncio
import sys
from pathlib import Path

from loguru import logger

from app.settings import settings
from app.logger import setup_logger
from app.storage import MessageStorage
from app.imap_client import IMAPClient
from app.telegram_client import TelegramClient
from app.processor import EmailProcessor
from app.utils import GracefulShutdown, ensure_dir, cleanup_temp_files


async def main() -> None:
    """Главная функция приложения."""
    
    # Настраиваем логирование
    setup_logger()
    
    logger.info("=" * 60)
    logger.info("Запуск Gmail → Telegram пересылки писем")
    logger.info("=" * 60)
    logger.info(f"IMAP: {settings.imap_user}@{settings.imap_host}")
    logger.info(f"Telegram Chat ID: {settings.telegram_chat_id}")
    logger.info(f"Mailbox: {settings.imap_sent_mailbox}")
    logger.info(f"Safe Mode: {settings.safe_mode}")
    logger.info(f"IDLE Timeout: {settings.poll_idle_timeout_sec}s")
    logger.info("=" * 60)
    
    # Создаём необходимые директории
    ensure_dir(settings.temp_dir)
    ensure_dir(Path(settings.database_path).parent)
    ensure_dir("data/logs")
    
    # Инициализируем компоненты
    storage = MessageStorage(settings.database_path)
    await storage.init_db()
    
    imap_client = IMAPClient(storage)
    telegram_client = TelegramClient()
    processor = EmailProcessor(imap_client, telegram_client, storage)
    
    # Настраиваем graceful shutdown
    shutdown = GracefulShutdown()
    shutdown.setup()
    
    try:
        # Первичная синхронизация существующих писем
        logger.info("Выполняем первичную синхронизацию...")
        await processor.sync_existing_emails()
        
        # Очищаем старые временные файлы
        cleaned = await cleanup_temp_files(settings.temp_dir)
        if cleaned:
            logger.info(f"Удалено {cleaned} временных файлов")
        
        # Запускаем мониторинг новых писем
        logger.info("✓ Инициализация завершена, переходим в режим мониторинга")
        logger.info("Нажмите Ctrl+C для остановки")
        
        # Запускаем задачу мониторинга
        monitor_task = asyncio.create_task(
            processor.start_monitoring(shutdown.shutdown_event)
        )
        
        # Периодическая очистка старых записей в БД
        async def periodic_cleanup():
            while not shutdown.is_shutdown_requested():
                await asyncio.sleep(86400)  # Раз в сутки
                if not shutdown.is_shutdown_requested():
                    await storage.cleanup_old_records(days=90)
        
        cleanup_task = asyncio.create_task(periodic_cleanup())
        
        # Ждём сигнала остановки
        await shutdown.wait()
        
        # Отменяем задачи
        monitor_task.cancel()
        cleanup_task.cancel()
        
        try:
            await monitor_task
        except asyncio.CancelledError:
            pass
        
        try:
            await cleanup_task
        except asyncio.CancelledError:
            pass
        
    except KeyboardInterrupt:
        logger.info("Получен сигнал KeyboardInterrupt")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)
    finally:
        # Очистка ресурсов
        logger.info("Завершение работы...")
        
        try:
            await imap_client.disconnect()
        except Exception as e:
            logger.warning(f"Ошибка при отключении IMAP: {e}")
        
        try:
            await telegram_client.close()
        except Exception as e:
            logger.warning(f"Ошибка при закрытии Telegram: {e}")
        
        # Финальная очистка временных файлов
        try:
            cleaned = await cleanup_temp_files(settings.temp_dir)
            if cleaned:
                logger.info(f"Удалено {cleaned} временных файлов при завершении")
        except Exception as e:
            logger.warning(f"Ошибка при очистке временных файлов: {e}")
        
        logger.info("✓ Приложение остановлено")


def run() -> None:
    """Точка входа для запуска приложения."""
    try:
        # Используем uvloop если доступен (Linux)
        try:
            import uvloop
            uvloop.install()
            logger.info("Используем uvloop для лучшей производительности")
        except ImportError:
            logger.debug("uvloop не доступен, используем стандартный event loop")
        
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Приложение остановлено пользователем")
    except Exception as e:
        logger.error(f"Фатальная ошибка: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    run()

