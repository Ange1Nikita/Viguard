# 🚀 Быстрый старт

## За 5 минут до первого запуска

### 1. Клонируйте репозиторий
```bash
git clone https://github.com/your-username/bot_viguard.git
cd bot_viguard
```

### 2. Настройте .env файл

#### Способ 1: Через существующий .env
Если файл `.env` уже есть с вашими данными - пропустите этот шаг.

#### Способ 2: Создайте новый .env
```bash
# Linux/Mac
cp env_example.txt .env

# Windows (PowerShell)
Copy-Item env_example.txt .env
```

Откройте `.env` и заполните:

```env
# Ваш токен бота из @BotFather
TELEGRAM_BOT_TOKEN=7438689345:AAEJ3jCYxUf0u1iyqtGqWWsSJJGd_cbnYyA

# Ваш Chat ID (получить через @userinfobot)
TELEGRAM_CHAT_ID=YOUR_CHAT_ID_HERE

# Email и app password
IMAP_USER=serviceviguard@gmail.com
IMAP_PASSWORD=vmtz vvyw bnop hqig  # без пробелов: vmtzvvywbnophqig

# Остальное можно не менять
SAFE_MODE=true  # Для начала не удаляем письма
```

### 3. Запустите бота

#### Docker (рекомендуется)
```bash
docker compose up -d
docker compose logs -f
```

#### Локально (Python)
```bash
# Создайте виртуальное окружение
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Запустите
python -m app.main
```

### 4. Проверьте работу

1. **Отправьте письмо** с вашего Gmail аккаунта кому-нибудь
2. **Проверьте Telegram** — бот должен переслать письмо
3. **Проверьте логи**:
   ```bash
   # Docker
   docker compose logs -f
   
   # Локально
   tail -f data/logs/bot_*.log
   ```

## 🎯 Первый запуск - чеклист

- [ ] Gmail IMAP включён
- [ ] App Password создан (16 символов без пробелов)
- [ ] Telegram бот создан через @BotFather
- [ ] Chat ID получен через @userinfobot
- [ ] Файл `.env` создан и заполнен
- [ ] `SAFE_MODE=true` для тестирования
- [ ] Бот запущен (Docker или локально)
- [ ] Тестовое письмо отправлено и получено в Telegram

## 🔧 Частые проблемы

### Бот не запускается

**Проверьте:**
1. Файл `.env` существует в корне проекта
2. `TELEGRAM_BOT_TOKEN` правильный (проверьте в @BotFather)
3. `IMAP_PASSWORD` без пробелов (16 символов)

### Не пересылает письма

**Проверьте:**
1. Вы написали боту `/start` в Telegram
2. `TELEGRAM_CHAT_ID` правильный
3. Письма попадают в папку "Отправленные"
4. Проверьте логи на ошибки

### Папка "Отправленные" не найдена

**Измените** `IMAP_SENT_MAILBOX`:
- Английский Gmail: `[Gmail]/Sent Mail`
- Русский Gmail: `[Gmail]/Отправленные`

## 📚 Дальнейшие шаги

После успешного тестирования:

1. **Отключите Safe Mode** — письма будут удаляться после пересылки:
   ```env
   SAFE_MODE=false
   ```

2. **Разверните на VPS** для 24/7 работы (см. README.md)

3. **Настройте мониторинг** логов и метрик

## 🆘 Нужна помощь?

Смотрите полную документацию в [README.md](README.md) или раздел **Troubleshooting**.

