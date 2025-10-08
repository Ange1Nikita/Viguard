# Changelog

Все заметные изменения в этом проекте будут документироваться в этом файле.

Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.0.0/),
и проект придерживается [Semantic Versioning](https://semver.org/lang/ru/).

## [1.0.0] - 2024-10-02

### Added
- ✨ Первый релиз production-готового бота
- 🔄 IMAP IDLE мониторинг папки "Отправленные"
- 📨 Полная пересылка писем в Telegram (текст + все вложения)
- 🗑️ Автоматическое удаление после подтверждённой доставки
- 💾 SQLite хранилище для идемпотентности
- 🐳 Docker контейнер с multi-stage build
- 🚀 GitHub Actions CI/CD (тесты, линтинг, публикация в ghcr.io)
- 🧪 Pytest тесты с coverage
- 📝 Подробная документация в README
- 🔐 Safe Mode для безопасного тестирования
- 🔄 Graceful shutdown (SIGINT/SIGTERM)
- ♻️ Автоматическое переподключение при обрыве IMAP
- 📊 Красивое логирование через loguru
- ⚡ Поддержка uvloop для производительности (Linux)

### Technical
- Python 3.11+
- aiogram 3.3.0 для Telegram Bot API
- aioimaplib 1.0.1 для IMAP IDLE
- Pydantic настройки и валидация
- Tenacity для retry логики
- BeautifulSoup4 для парсинга HTML писем
- Асинхронная архитектура (asyncio)

### Supported
- 🔐 IMAP авторизация: App Password и XOAUTH2
- 📎 Типы вложений: фото, видео, документы
- 📦 Медиагруппы для batch отправки (до 10 файлов)
- 🌍 Автоопределение имени папки "Отправленные" (multilang)
- 🔄 IDLE timeout handling (29 минут best practice)
- 📊 Healthcheck для Docker контейнера

## [Unreleased]

### Planned
- Поддержка нескольких mailbox одновременно
- Web-интерфейс для управления
- Prometheus metrics
- Фильтрация писем по правилам
- Telegram команды для управления ботом
- Поддержка других почтовых сервисов

