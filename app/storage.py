"""
Хранилище обработанных UID писем (SQLite для идемпотентности).
"""
import aiosqlite
from pathlib import Path
from typing import Set
from loguru import logger


class MessageStorage:
    """Хранилище для отслеживания обработанных писем."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_db_dir()
    
    def _ensure_db_dir(self) -> None:
        """Создать директорию для БД если не существует."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    async def init_db(self) -> None:
        """Инициализировать базу данных."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS processed_messages (
                    uid INTEGER PRIMARY KEY,
                    mailbox TEXT NOT NULL,
                    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    subject TEXT,
                    message_id TEXT
                )
            """)
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_mailbox_uid 
                ON processed_messages(mailbox, uid)
            """)
            await db.commit()
        logger.info(f"База данных инициализирована: {self.db_path}")
    
    async def is_processed(self, uid: int, mailbox: str) -> bool:
        """Проверить, было ли письмо уже обработано."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT 1 FROM processed_messages WHERE uid = ? AND mailbox = ?",
                (uid, mailbox)
            )
            result = await cursor.fetchone()
            return result is not None
    
    async def mark_processed(
        self,
        uid: int,
        mailbox: str,
        subject: str = "",
        message_id: str = ""
    ) -> None:
        """Отметить письмо как обработанное."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT OR IGNORE INTO processed_messages (uid, mailbox, subject, message_id)
                VALUES (?, ?, ?, ?)
                """,
                (uid, mailbox, subject, message_id)
            )
            await db.commit()
        logger.debug(f"Письмо UID={uid} отмечено как обработанное")
    
    async def get_all_processed_uids(self, mailbox: str) -> Set[int]:
        """Получить все обработанные UID для указанного mailbox."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT uid FROM processed_messages WHERE mailbox = ?",
                (mailbox,)
            )
            rows = await cursor.fetchall()
            return {row[0] for row in rows}
    
    async def cleanup_old_records(self, days: int = 90) -> int:
        """Удалить записи старше указанного количества дней."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                DELETE FROM processed_messages 
                WHERE processed_at < datetime('now', '-' || ? || ' days')
                """,
                (days,)
            )
            await db.commit()
            deleted = cursor.rowcount
        logger.info(f"Удалено {deleted} старых записей из БД")
        return deleted

