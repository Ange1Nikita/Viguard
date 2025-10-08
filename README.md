# Gmail → Telegram Email Forwarder

🤖 Production-готовый Python-бот для мониторинга папки "Отправленные" в Gmail и автоматической пересылки писем в Telegram с последующим удалением.

## 📋 Особенности

- ✅ **IMAP IDLE** — мгновенное получение новых писем (push-подобный режим)
- ✅ **Полная пересылка** — текст, тема, получатели, все вложения (фото, видео, документы)
- ✅ **Идемпотентность** — SQLite хранилище обработанных писем, дедупликация
- ✅ **Автоудаление** — после подтверждённой доставки в Telegram (с Safe Mode)
- ✅ **Graceful Shutdown** — корректная остановка по SIGINT/SIGTERM
- ✅ **Docker** — ready-to-deploy контейнер с healthcheck
- ✅ **CI/CD** — GitHub Actions для тестов, линтинга и публикации в ghcr.io
- ✅ **Надёжность** — автопереподключение, экспоненциальные retry, обработка ошибок
- ✅ **Типизация** — полная типизация кода, Pydantic настройки

## 🛠 Технологии

- **Python 3.11+**
- **aiogram** — современный асинхронный фреймворк для Telegram Bot API
- **aioimaplib** — асинхронный IMAP клиент с IDLE
- **aiosqlite** — асинхронная работа с SQLite
- **pydantic** — валидация настроек
- **tenacity** — умные retry для сетевых запросов
- **beautifulsoup4** — парсинг HTML из писем
- **loguru** — красивое логирование
- **uvloop** — ускорение event loop (Linux)

### Почему aiogram?

Выбран **aiogram** вместо python-telegram-bot:
- 🚀 Полностью асинхронный из коробки (built on asyncio)
- 📦 Активная разработка и современный API (v3.x)
- 🎯 Оптимизирован для высоконагруженных ботов
- 💪 Отличная документация и большое комьюнити

## 📁 Структура проекта

```
.
├── app/
│   ├── main.py              # Точка входа приложения
│   ├── settings.py          # Pydantic настройки из .env
│   ├── logger.py            # Конфигурация loguru
│   ├── storage.py           # SQLite хранилище обработанных UID
│   ├── imap_client.py       # IMAP клиент с IDLE
│   ├── telegram_client.py   # Telegram отправка сообщений/файлов
│   ├── parsers.py           # Парсинг MIME email сообщений
│   ├── processor.py         # Бизнес-логика обработки писем
│   └── utils.py             # Вспомогательные функции
├── tests/                   # Pytest тесты
├── .github/workflows/       # GitHub Actions CI/CD
├── Dockerfile               # Многослойный Docker образ
├── docker-compose.yml       # Compose для локального запуска
├── requirements.txt         # Python зависимости
├── .env.example             # Пример настроек
├── .gitignore
└── README.md
```

## 🚀 Быстрый старт

### 1. Настройка Gmail

#### Включение IMAP

1. Откройте [настройки Gmail](https://mail.google.com/mail/u/0/#settings/fwdandpop)
2. Перейдите в раздел **"Пересылка и POP/IMAP"**
3. Включите **"Доступ по протоколу IMAP"**
4. Сохраните изменения

#### Создание App Password (при включённой 2FA)

1. Откройте [Безопасность аккаунта Google](https://myaccount.google.com/security)
2. Включите **двухфакторную аутентификацию** (если ещё не включена)
3. Перейдите в **"Пароли приложений"** (App Passwords)
4. Выберите **"Другое"** и введите название (например, "Gmail Bot")
5. Скопируйте сгенерированный 16-символьный пароль (формат: `xxxx xxxx xxxx xxxx`)

> **Важно:** Пароль приложения показывается только один раз! Сохраните его.

#### Альтернатива: XOAUTH2

Для OAuth2 аутентификации:
1. Создайте проект в [Google Cloud Console](https://console.cloud.google.com/)
2. Включите Gmail API
3. Создайте OAuth2 credentials
4. Получите refresh token и используйте `IMAP_XOAUTH2_TOKEN`

### 2. Настройка Telegram

#### Создание бота

1. Найдите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям (название, username)
4. Скопируйте **токен** бота (формат: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

#### Получение Chat ID

**Вариант 1: Через @userinfobot**
1. Найдите [@userinfobot](https://t.me/userinfobot)
2. Отправьте `/start`
3. Скопируйте ваш **User ID** (например: `123456789`)

**Вариант 2: Через API**
```bash
# Отправьте любое сообщение боту, затем:
curl https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
# В ответе найдите "chat":{"id": ...}
```

**Для группового чата:**
1. Добавьте бота в группу
2. Сделайте его администратором
3. Используйте метод выше для получения chat ID (будет отрицательным, например: `-1001234567890`)

### 3. Конфигурация

Создайте файл `.env` в корне проекта:

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
# Telegram
TELEGRAM_BOT_TOKEN=7438689345:AAEJ3jCYxUf0u1iyqtGqWWsSJJGd_cbnYyA
TELEGRAM_CHAT_ID=YOUR_CHAT_ID_HERE

# IMAP
IMAP_HOST=imap.gmail.com
IMAP_PORT=993
IMAP_USER=serviceviguard@gmail.com
IMAP_PASSWORD=vmtzvvywbnophqig

# Mailbox (для русского интерфейса попробуйте [Gmail]/Отправленные)
IMAP_SENT_MAILBOX=[Gmail]/Sent Mail

# Safe Mode (true - не удалять письма, только пересылать)
SAFE_MODE=true

# Остальные настройки (опционально)
POLL_IDLE_TIMEOUT_SEC=1740
MAX_TEXT_PREVIEW_CHARS=4000
LOG_LEVEL=INFO
```

> **⚠️ SAFE_MODE:** При `SAFE_MODE=true` письма **НЕ удаляются** после пересылки, только логируются. Для production установите `false` после тестирования.

### 4. Локальный запуск

#### Через Python

```bash
# Создайте виртуальное окружение
python -m venv venv

# Активируйте (Windows)
venv\Scripts\activate

# Активируйте (Linux/Mac)
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Запустите бота
python -m app.main
```

#### Через Docker Compose

```bash
# Соберите и запустите
docker compose up -d

# Посмотрите логи
docker compose logs -f

# Остановите
docker compose down
```

### 5. Проверка работы

1. Отправьте письмо с вашего Gmail аккаунта
2. Проверьте папку "Отправленные"
3. Бот должен переслать письмо в Telegram
4. Проверьте логи:
   ```bash
   # Docker
   docker compose logs -f
   
   # Локально
   tail -f data/logs/bot_*.log
   ```

## 🐳 Docker

### Локальная сборка

```bash
# Сборка образа
docker build -t gmail-telegram-forwarder .

# Запуск контейнера
docker run -d \
  --name gmail-bot \
  --restart always \
  -v $(pwd)/data:/app/data \
  --env-file .env \
  gmail-telegram-forwarder
```

### Публикация в GHCR (GitHub Container Registry)

#### Подготовка

1. Создайте Personal Access Token (PAT):
   - Откройте [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
   - Нажмите **"Generate new token (classic)"**
   - Выберите scope: `write:packages`, `read:packages`, `delete:packages`
   - Скопируйте токен

2. Логин в GHCR:
```bash
echo "YOUR_PAT" | docker login ghcr.io -u YOUR_GITHUB_USERNAME --password-stdin
```

#### Ручная публикация

```bash
# Замените на свой username/repo
export GITHUB_USER=your-username
export REPO_NAME=bot_viguard

# Сборка и пуш
docker build -t ghcr.io/$GITHUB_USER/$REPO_NAME:latest .
docker push ghcr.io/$GITHUB_USER/$REPO_NAME:latest
```

#### Автоматическая публикация через GitHub Actions

1. **Настройка секретов в репозитории** (Settings → Secrets and variables → Actions):
   - `GHCR_TOKEN` — ваш PAT (или используйте встроенный `GITHUB_TOKEN`)
   - (Опционально для smoke-test):
     - `TELEGRAM_BOT_TOKEN`
     - `TELEGRAM_CHAT_ID`
     - `IMAP_USER`
     - `IMAP_PASSWORD`

2. **Создайте релиз**:
```bash
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```

3. GitHub Actions автоматически:
   - Запустит тесты и линтинг
   - Соберёт Docker образ
   - Опубликует в `ghcr.io/YOUR_USERNAME/bot_viguard:1.0.0` и `:latest`

### Использование опубликованного образа

```bash
# Скачайте образ
docker pull ghcr.io/your-username/bot_viguard:latest

# Запустите
docker run -d \
  --name gmail-bot \
  --restart always \
  -v $(pwd)/data:/app/data \
  --env-file .env \
  ghcr.io/your-username/bot_viguard:latest
```

## ☁️ Deployment на VPS

### Подготовка VPS

```bash
# Обновите систему
sudo apt update && sudo apt upgrade -y

# Установите Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Добавьте пользователя в группу docker
sudo usermod -aG docker $USER
```

### Развёртывание

```bash
# Клонируйте репозиторий или создайте папку
mkdir gmail-bot && cd gmail-bot

# Создайте .env файл (скопируйте ваши настройки)
nano .env

# Создайте docker-compose.yml (или скопируйте из репо)
nano docker-compose.yml

# Запустите
docker compose up -d

# Автозапуск при перезагрузке (уже настроено через restart: always)
```

### Мониторинг

```bash
# Статус
docker compose ps

# Логи
docker compose logs -f

# Рестарт
docker compose restart

# Обновление до новой версии
docker compose pull
docker compose up -d
```

## 🔧 CI/CD с GitHub Actions

### Workflow: CI (`.github/workflows/ci.yml`)

**Триггеры:** push, pull_request, manual

**Этапы:**
1. **Lint** — проверка кода (ruff, flake8)
2. **Test** — запуск pytest с coverage
3. **Build** — сборка Docker образа

### Workflow: Release (`.github/workflows/release.yml`)

**Триггеры:** push тегов `v*.*.*`, manual

**Этапы:**
1. **Build and Push** — сборка и публикация в ghcr.io
2. **Smoke Test** (опционально) — быстрая проверка образа

### Использование GitHub Actions для 24/7 работы? ❌

**Важно:** GitHub Actions **НЕ предназначен** для круглосуточного хостинга ботов:
- ❌ Ограничение времени выполнения (max 6 часов для workflow)
- ❌ Не гарантируется стабильность соединения
- ❌ Нарушение Terms of Service

**Правильный подход:**
- ✅ Используйте Actions для **CI/CD** (тесты, сборка, публикация)
- ✅ Для **24/7 работы** используйте:
  - VPS (DigitalOcean, Linode, Hetzner, AWS EC2)
  - PaaS (Fly.io, Railway, Render)
  - Managed container services (AWS ECS, Google Cloud Run)

## 📊 Мониторинг и логи

### Структура логов

```
data/logs/
  └── bot_2024-10-02.log  # Ротация каждый день, хранение 30 дней
```

### Уровни логирования

- `DEBUG` — подробная информация о каждой операции
- `INFO` — основные события (подключение, обработка писем)
- `WARNING` — предупреждения (неудачные попытки удаления)
- `ERROR` — ошибки (сбои отправки, парсинга)

### Примеры логов

```
2024-10-02 10:30:15 | INFO     | app.main:main:45 - Запуск Gmail → Telegram пересылки писем
2024-10-02 10:30:16 | INFO     | app.imap_client:connect:45 - ✓ Успешно подключились к IMAP
2024-10-02 10:30:17 | INFO     | app.processor:process_new_emails:35 - Начинаем обработку 3 новых писем
2024-10-02 10:30:20 | INFO     | app.telegram_client:send_email:125 - ✓ Отправлен текст письма UID=123
2024-10-02 10:30:22 | INFO     | app.processor:_process_single_email:78 - ✓ Письмо UID=123 успешно отправлено
```

## ⚙️ Настройки (`.env`)

| Параметр | Обязательный | По умолчанию | Описание |
|----------|--------------|--------------|----------|
| `TELEGRAM_BOT_TOKEN` | ✅ | — | Токен бота из @BotFather |
| `TELEGRAM_CHAT_ID` | ✅ | — | ID чата для пересылки |
| `IMAP_HOST` | ❌ | `imap.gmail.com` | IMAP хост |
| `IMAP_PORT` | ❌ | `993` | IMAP порт (SSL) |
| `IMAP_USER` | ✅ | — | Email пользователя |
| `IMAP_PASSWORD` | ⚠️ | — | App Password (если не XOAUTH2) |
| `IMAP_XOAUTH2_TOKEN` | ⚠️ | — | OAuth2 токен (приоритетнее пароля) |
| `IMAP_SENT_MAILBOX` | ❌ | `[Gmail]/Sent Mail` | Имя папки "Отправленные" |
| `POLL_IDLE_TIMEOUT_SEC` | ❌ | `1740` (29 мин) | Таймаут IDLE (best practice) |
| `SAFE_MODE` | ❌ | `true` | Не удалять письма, только логировать |
| `MAX_TEXT_PREVIEW_CHARS` | ❌ | `4000` | Макс. длина текста в сообщении |
| `LOG_LEVEL` | ❌ | `INFO` | Уровень логирования |
| `DATABASE_PATH` | ❌ | `data/processed.db` | Путь к SQLite БД |
| `TEMP_DIR` | ❌ | `data/temp` | Папка для временных файлов |

⚠️ **Примечание:** Требуется либо `IMAP_PASSWORD`, либо `IMAP_XOAUTH2_TOKEN`. Если указаны оба — используется XOAUTH2.

## 🔐 Безопасность

- ✅ **Non-root контейнер** — Docker запускается от пользователя `appuser`
- ✅ **Секреты через .env** — не храните токены в коде
- ✅ **.gitignore** — `.env` и `data/` исключены из git
- ✅ **App Passwords** — вместо основного пароля Google
- ⚠️ **SAFE_MODE** — для тестирования без удаления писем

## ⚠️ Известные ограничения Gmail IMAP

### Квоты Gmail

- **Отправка/получение:** ~500 MB/день
- **IMAP connections:** до 15 одновременных подключений
- **IMAP commands:** ограничение по частоте (rate limiting)

### IDLE таймауты

- Gmail автоматически закрывает IDLE соединение через ~29 минут
- **Решение:** `POLL_IDLE_TIMEOUT_SEC=1740` (29 мин) — бот автоматически переподключается

### Имя папки "Отправленные"

Зависит от языка интерфейса Gmail:
- 🇬🇧 Английский: `[Gmail]/Sent Mail`
- 🇷🇺 Русский: `[Gmail]/Отправленные` или `[Gmail]/Sent Mail`
- 🇩🇪 Немецкий: `[Gmail]/Gesendet`

**Решение:** бот автоматически пробует несколько вариантов (см. `imap_client.py:select_mailbox`)

### Рекомендации

- Используйте **App Password** с 2FA
- Не превышайте квоты (мониторьте через логи)
- При rate limiting — увеличьте задержки или используйте Gmail API

## 🧪 Тестирование

### Локально

```bash
# Установите dev зависимости
pip install pytest pytest-asyncio pytest-cov

# Запустите все тесты
pytest tests/ -v

# С coverage
pytest tests/ --cov=app --cov-report=html

# Конкретный тест
pytest tests/test_parsers.py::TestEmailParser::test_parse_simple_email -v
```

### В Docker

```bash
docker build -t gmail-telegram-test .
docker run --rm gmail-telegram-test pytest tests/ -v
```

## 🐛 Troubleshooting

### Бот не подключается к IMAP

**Ошибка:** `Authentication failed`

**Решения:**
1. Проверьте App Password (без пробелов: `vmtzvvywbnophqig`)
2. Убедитесь что IMAP включён в Gmail
3. Проверьте `IMAP_USER` (полный email: `user@gmail.com`)

### Бот не находит папку "Отправленные"

**Ошибка:** `Не удалось выбрать ни один из mailbox`

**Решения:**
1. Измените `IMAP_SENT_MAILBOX` на `[Gmail]/Отправленные` (для RU)
2. Проверьте имя папки в Gmail интерфейсе
3. Используйте логи (уровень DEBUG) для просмотра доступных папок

### Telegram не получает сообщения

**Решения:**
1. Проверьте `TELEGRAM_BOT_TOKEN`
2. Убедитесь что вы написали боту `/start`
3. Для группы — добавьте бота и сделайте админом
4. Проверьте `TELEGRAM_CHAT_ID` (может быть отрицательным для групп)

### Большие вложения не отправляются

**Лимиты Telegram:**
- Фото: до 10 MB
- Видео: до 50 MB (через API)
- Документы: до 50 MB

**Решение:** большие видео автоматически отправляются как `document`

### Письма обрабатываются повторно

**Причина:** проблема с БД или `data/` не смонтирован

**Решения:**
1. Проверьте что `data/` смонтирован (Docker volume)
2. Убедитесь что `data/processed.db` имеет правильные права
3. Очистите БД: `rm data/processed.db` и перезапустите

## 📚 Дополнительные ресурсы

- [Aiogram Documentation](https://docs.aiogram.dev/)
- [Gmail IMAP Documentation](https://developers.google.com/gmail/imap/imap-smtp)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Docker Documentation](https://docs.docker.com/)

## 📝 TODO / Будущие улучшения

- [ ] Поддержка нескольких mailbox одновременно
- [ ] Web-интерфейс для управления (опционально)
- [ ] Metrics/Prometheus для мониторинга
- [ ] Поддержка других почтовых сервисов (Outlook, Yahoo)
- [ ] Фильтрация писем по правилам (отправитель, тема)
- [ ] Telegram команды для управления ботом

## 🤝 Contribution

Pull requests приветствуются! Перед созданием PR:
1. Убедитесь что тесты проходят: `pytest tests/`
2. Проверьте линтинг: `ruff check app/ tests/`
3. Добавьте тесты для новой функциональности

## 📄 Лицензия

MIT License - используйте как хотите!

## 👤 Автор

Создано для мониторинга отправленных писем Gmail с автоматической пересылкой в Telegram.

---

**⚡ Ready for production! Deploy and forget.**

