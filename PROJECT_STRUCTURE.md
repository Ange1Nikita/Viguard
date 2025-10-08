# Структура проекта Gmail → Telegram Forwarder

```
BOT_Viguard/
│
├── app/                          # Основной код приложения
│   ├── __init__.py              # Инициализация пакета
│   ├── main.py                  # Точка входа, запуск приложения
│   ├── settings.py              # Pydantic настройки из .env
│   ├── logger.py                # Конфигурация логирования (loguru)
│   ├── storage.py               # SQLite хранилище обработанных UID
│   ├── imap_client.py           # IMAP клиент с IDLE поддержкой
│   ├── telegram_client.py       # Telegram Bot API (aiogram)
│   ├── parsers.py               # MIME email парсер
│   ├── processor.py             # Бизнес-логика обработки писем
│   └── utils.py                 # Вспомогательные функции
│
├── tests/                        # Тесты (pytest)
│   ├── __init__.py
│   ├── conftest.py              # Pytest fixtures
│   ├── test_parsers.py          # Тесты парсера
│   ├── test_storage.py          # Тесты хранилища
│   └── test_utils.py            # Тесты утилит
│
├── .github/                      # GitHub Actions CI/CD
│   └── workflows/
│       ├── ci.yml               # Continuous Integration
│       └── release.yml          # Release & Publish to GHCR
│
├── data/                         # Данные (не в git)
│   ├── processed.db             # SQLite БД обработанных писем
│   ├── temp/                    # Временные файлы вложений
│   └── logs/                    # Лог-файлы (ротация каждый день)
│
├── Dockerfile                    # Multi-stage Docker образ
├── docker-compose.yml            # Docker Compose конфигурация
├── .dockerignore                 # Исключения для Docker build
│
├── requirements.txt              # Python зависимости (production)
├── requirements-dev.txt          # Dev зависимости (тесты, линтеры)
│
├── .env                          # Переменные окружения (не в git!)
├── env_example.txt               # Пример .env файла
│
├── pytest.ini                    # Конфигурация pytest
├── Makefile                      # Makefile для удобства
│
├── start.sh                      # Скрипт запуска (Linux/Mac)
├── start.bat                     # Скрипт запуска (Windows)
│
├── README.md                     # Полная документация
├── QUICKSTART.md                 # Быстрый старт за 5 минут
├── CHANGELOG.md                  # История изменений
├── LICENSE                       # MIT License
├── .gitignore                    # Git исключения
├── .gitattributes                # Git атрибуты (LF нормализация)
└── PROJECT_STRUCTURE.md          # Этот файл
```

## 📦 Модули приложения

### `app/main.py`
- Точка входа приложения
- Инициализация компонентов
- Graceful shutdown
- Периодическая очистка

### `app/settings.py`
- Pydantic Settings для .env
- Валидация конфигурации
- Поддержка IMAP_PASSWORD и XOAUTH2

### `app/logger.py`
- Настройка loguru
- Цветной вывод в stderr
- Ротация логов (30 дней)

### `app/storage.py`
- SQLite хранилище
- Идемпотентность (дедупликация)
- Отслеживание обработанных UID
- Очистка старых записей

### `app/imap_client.py`
- Асинхронный IMAP клиент (aioimaplib)
- IDLE для мгновенного получения
- Автопереподключение
- Retry логика
- Поддержка XOAUTH2 и password

### `app/telegram_client.py`
- Aiogram 3.x для Telegram Bot API
- Отправка текста, фото, видео, документов
- Медиагруппы (до 10 файлов)
- Retry с tenacity

### `app/parsers.py`
- MIME email парсер
- Извлечение заголовков, тела, вложений
- HTML → plain text (BeautifulSoup4)
- Декодирование MIME-слов

### `app/processor.py`
- Оркестрация обработки
- Семафор для ограничения параллелизма
- Парсинг → Отправка → Удаление
- Обработка ошибок

### `app/utils.py`
- GracefulShutdown (SIGINT/SIGTERM)
- Очистка временных файлов
- Санитизация имён файлов
- Форматирование email списков

## 🧪 Тесты

- **Юнит-тесты**: парсер, хранилище, утилиты
- **Фикстуры**: примеры email сообщений
- **Coverage**: pytest-cov для отчётов
- **Async**: pytest-asyncio для async функций

## 🐳 Docker

- **Multi-stage build**: оптимизация размера
- **Non-root user**: безопасность
- **Healthcheck**: мониторинг контейнера
- **Volumes**: персистентность данных

## 🚀 CI/CD

### CI (`.github/workflows/ci.yml`)
1. Lint (ruff, flake8)
2. Tests (pytest + coverage)
3. Docker build (кэширование)

### Release (`.github/workflows/release.yml`)
1. Build multi-arch (amd64, arm64)
2. Push to ghcr.io
3. Tagging (semver)
4. (Optional) Smoke test

## 📊 Размеры

- **Docker образ**: ~150-200 MB (slim Python)
- **SQLite БД**: ~100 KB (1000 писем)
- **Логи**: ~1-5 MB/день (зависит от объёма)

## 🔗 Зависимости

### Production
- aiogram 3.3.0 — Telegram Bot
- aioimaplib 1.0.1 — IMAP IDLE
- aiosqlite 0.19.0 — Async SQLite
- pydantic 2.5.3 — Settings валидация
- tenacity 8.2.3 — Retry логика
- loguru 0.7.2 — Логирование
- beautifulsoup4 4.12.2 — HTML парсинг
- aiofiles 23.2.1 — Async файлы

### Development
- pytest 7.4.3
- pytest-asyncio 0.21.1
- pytest-cov 4.1.0
- ruff 0.1.9
- flake8 6.1.0
- mypy 1.7.1

## 📈 Производительность

- **Обработка писем**: параллельно (до 3 одновременно)
- **IDLE**: мгновенное получение (< 1 сек)
- **Память**: ~50-100 MB (зависит от размера вложений)
- **CPU**: минимальное (IDLE режим)

## 🔐 Безопасность

- ✅ .env исключён из git
- ✅ Non-root Docker контейнер
- ✅ App Password вместо основного
- ✅ Валидация всех входных данных
- ✅ Санитизация имён файлов

## 📝 Лицензия

MIT — свободное использование в коммерческих и некоммерческих проектах.

