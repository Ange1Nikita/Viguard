# 🎯 НАЧНИТЕ ОТСЮДА

Добро пожаловать в **Gmail → Telegram Email Forwarder**!

## ⚡ Быстрый старт за 3 шага

### 1️⃣ Настройте .env файл

```bash
# Скопируйте пример
cp env_example.txt .env

# Отредактируйте и заполните:
# - TELEGRAM_BOT_TOKEN (из @BotFather)
# - TELEGRAM_CHAT_ID (из @userinfobot)
# - IMAP_USER (ваш Gmail)
# - IMAP_PASSWORD (App Password без пробелов)
```

**Ваши данные уже в .env:**
- ✅ Bot Token: `7438689345:AAEJ3jCYxUf0u1iyqtGqWWsSJJGd_cbnYyA`
- ✅ Email: `serviceviguard@gmail.com`
- ✅ App Password: `vmtzvvywbnophqig`
- ⚠️ **Нужно добавить:** `TELEGRAM_CHAT_ID`

### 2️⃣ Получите Chat ID

1. Найдите в Telegram: [@userinfobot](https://t.me/userinfobot)
2. Отправьте `/start`
3. Скопируйте ваш **ID** (например: `123456789`)
4. Добавьте в `.env`:
   ```env
   TELEGRAM_CHAT_ID=123456789
   ```

### 3️⃣ Запустите бота

**Windows (двойной клик):**
```
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

**Docker:**
```bash
docker compose up -d
docker compose logs -f
```

## 🧪 Проверка работы

1. **Отправьте письмо** с Gmail кому-нибудь
2. **Проверьте Telegram** — письмо должно прийти от бота
3. **Готово!** 🎉

## 📚 Документация

- 📖 **[README.md](README.md)** — полная документация
- 🚀 **[QUICKSTART.md](QUICKSTART.md)** — быстрый старт (5 мин)
- 🌐 **[DEPLOYMENT.md](DEPLOYMENT.md)** — развёртывание на VPS/Cloud
- 📊 **[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)** — структура проекта
- 📝 **[CHANGELOG.md](CHANGELOG.md)** — история изменений

## ⚙️ Важные настройки

### Safe Mode (по умолчанию: включён)

```env
SAFE_MODE=true   # Письма НЕ удаляются (для тестирования)
SAFE_MODE=false  # Письма удаляются после пересылки
```

⚠️ **Рекомендация:** Протестируйте с `SAFE_MODE=true`, затем измените на `false`

### Имя папки "Отправленные"

```env
# Для английского Gmail
IMAP_SENT_MAILBOX=[Gmail]/Sent Mail

# Для русского Gmail (если не работает)
IMAP_SENT_MAILBOX=[Gmail]/Отправленные
```

## 🔧 Быстрые команды

```bash
# Локальный запуск
python -m app.main

# Docker
docker compose up -d      # Запуск
docker compose logs -f    # Логи
docker compose down       # Остановка

# Тесты
pytest tests/ -v

# Линтинг
ruff check app/ tests/
```

## ❓ Проблемы?

### Бот не подключается к Gmail

✅ **Решения:**
- Проверьте App Password (16 символов, без пробелов)
- Включите IMAP в Gmail: [настройки](https://mail.google.com/mail/u/0/#settings/fwdandpop)
- Убедитесь что 2FA включена (для App Password)

### Telegram не получает сообщения

✅ **Решения:**
- Напишите боту `/start` в Telegram
- Проверьте `TELEGRAM_CHAT_ID` (может быть отрицательным для групп)
- Добавьте бота в группу как админа (для групповых чатов)

### Папка "Отправленные" не найдена

✅ **Решение:**
Измените `IMAP_SENT_MAILBOX` в `.env`:
```env
# Попробуйте эти варианты:
IMAP_SENT_MAILBOX=[Gmail]/Sent Mail
IMAP_SENT_MAILBOX=[Gmail]/Отправленные
IMAP_SENT_MAILBOX=Sent
```

## 🎯 Что дальше?

### После успешного тестирования:

1. ✅ **Отключите Safe Mode:**
   ```env
   SAFE_MODE=false
   ```

2. ✅ **Разверните на сервере** (VPS, Railway, Fly.io)
   - См. [DEPLOYMENT.md](DEPLOYMENT.md)

3. ✅ **Настройте мониторинг** логов и алертов

4. ✅ **Опубликуйте образ** в GHCR через GitHub Actions
   - Создайте tag: `git tag v1.0.0 && git push origin v1.0.0`

## 🆘 Поддержка

- 📖 **Документация:** [README.md](README.md)
- 🐛 **Troubleshooting:** см. раздел в README
- 💬 **Issues:** создайте issue на GitHub

---

## ✅ Чеклист первого запуска

- [ ] Gmail IMAP включён
- [ ] App Password создан (16 символов)
- [ ] Telegram Bot создан (@BotFather)
- [ ] Chat ID получен (@userinfobot)
- [ ] `.env` файл создан и заполнен
- [ ] `TELEGRAM_CHAT_ID` добавлен в `.env`
- [ ] Боту написан `/start` в Telegram
- [ ] `SAFE_MODE=true` для тестирования
- [ ] Бот запущен (start.bat / start.sh / docker)
- [ ] Тестовое письмо отправлено
- [ ] Письмо получено в Telegram ✅

---

**🚀 Готовы? Начинайте с шага 1!**

Удачи! 🎉

