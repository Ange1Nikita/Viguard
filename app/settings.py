"""
Конфигурация приложения через Pydantic Settings.
"""
from typing import Literal, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения из переменных окружения."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Telegram
    telegram_bot_token: str = Field(..., description="Токен Telegram-бота")
    telegram_chat_id: str = Field(..., description="ID чата для пересылки писем")
    
    # IMAP
    imap_host: str = Field(default="imap.gmail.com", description="IMAP хост")
    imap_port: int = Field(default=993, description="IMAP порт")
    imap_user: str = Field(..., description="Email пользователя")
    imap_password: Optional[str] = Field(default=None, description="Пароль приложения (App Password)")
    imap_xoauth2_token: Optional[str] = Field(default=None, description="XOAUTH2 токен для SASL")
    imap_sent_mailbox: str = Field(
        default="[Gmail]/Sent Mail",
        description="Папка отправленных писем (для RU может быть другой)"
    )
    
    # Настройки работы
    poll_idle_timeout_sec: int = Field(
        default=1740,
        description="Таймаут IDLE в секундах (~29 минут, best practice для Gmail)"
    )
    safe_mode: bool = Field(
        default=True,
        description="Если True - не удаляем письма, только логируем"
    )
    max_text_preview_chars: int = Field(
        default=4000,
        description="Максимальная длина текста в сообщении Telegram"
    )
    
    # Логирование
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO",
        description="Уровень логирования"
    )
    
    # База данных
    database_path: str = Field(
        default="data/processed.db",
        description="Путь к SQLite базе данных"
    )
    
    # Временные файлы
    temp_dir: str = Field(
        default="data/temp",
        description="Папка для временных вложений"
    )
    
    @field_validator("imap_password", "imap_xoauth2_token")
    @classmethod
    def validate_auth(cls, v: Optional[str], info) -> Optional[str]:
        """Проверяем, что хотя бы один метод аутентификации указан."""
        if info.data.get("imap_password") is None and info.data.get("imap_xoauth2_token") is None:
            if v is None:
                raise ValueError(
                    "Необходимо указать либо IMAP_PASSWORD, либо IMAP_XOAUTH2_TOKEN"
                )
        return v
    
    @property
    def use_xoauth2(self) -> bool:
        """Используем XOAUTH2, если токен указан (приоритет над паролем)."""
        return bool(self.imap_xoauth2_token)
    
    @property
    def imap_auth_token(self) -> str:
        """Возвращает токен для аутентификации."""
        if self.use_xoauth2:
            return self.imap_xoauth2_token or ""
        return self.imap_password or ""


settings = Settings()

