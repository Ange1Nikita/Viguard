# ⚙️ Настройка .env файла

## ✅ Ваши данные уже подготовлены!

Файл `env.ready` содержит все ваши данные:

- ✅ **Telegram Bot Token:** `7438689345:AAEJ3jCYxUf0u1iyqtGqWWsSJJGd_cbnYyA`
- ✅ **Gmail:** `serviceviguard@gmail.com`
- ✅ **App Password:** `vmtzvvywbnophqig` (без пробелов)
- ⚠️ **Chat ID:** нужно получить (см. ниже)

---

## 📝 ШАГ 1: Переименуйте файл

**Вариант A: Через Проводник**
1. Откройте папку проекта в Проводнике Windows
2. Найдите файл `env.ready`
3. Переименуйте его в `.env` (с точкой в начале)

**Вариант B: Через PowerShell**
```powershell
Rename-Item env.ready .env
```

**Вариант C: Через командную строку**
```cmd
ren env.ready .env
```

---

## 🆔 ШАГ 2: Получите Telegram Chat ID

### Способ 1: Через @userinfobot (рекомендуется)

1. Откройте Telegram
2. Найдите бота: **[@userinfobot](https://t.me/userinfobot)**
3. Напишите: `/start`
4. Бот пришлёт ваш **ID** (например: `123456789`)
5. Скопируйте это число

### Способ 2: Через @getidsbot

1. Найдите: **[@getidsbot](https://t.me/getidsbot)**
2. Напишите: `/start`
3. Скопируйте **Your user ID**

### Способ 3: Через API (для продвинутых)

```bash
# Отправьте боту любое сообщение, затем:
curl "https://api.telegram.org/bot7438689345:AAEJ3jCYxUf0u1iyqtGqWWsSJJGd_cbnYyA/getUpdates"

# В ответе найдите: "chat":{"id": 123456789}
```

---

## ✏️ ШАГ 3: Добавьте Chat ID в .env

Откройте файл `.env` любым текстовым редактором и заполните:

```env
TELEGRAM_CHAT_ID=123456789  # ← вставьте ваш ID
```

**Пример готового .env:**
```env
TELEGRAM_BOT_TOKEN=7438689345:AAEJ3jCYxUf0u1iyqtGqWWsSJJGd_cbnYyA
TELEGRAM_CHAT_ID=123456789
IMAP_USER=serviceviguard@gmail.com
IMAP_PASSWORD=vmtzvvywbnophqig
# ... остальное уже настроено
```

---

## 🚀 ШАГ 4: Запустите бота

### Windows
Двойной клик на файл:
```
start.bat
```

### Linux/Mac
```bash
chmod +x start.sh
./start.sh
```

### Docker
```bash
docker compose up -d
docker compose logs -f
```

---

## 🧪 ШАГ 5: Проверьте работу

1. **Отправьте письмо** с Gmail (`serviceviguard@gmail.com`) кому-нибудь
2. **Проверьте Telegram** — письмо должно прийти от бота
3. **Проверьте логи:**
   ```bash
   # Docker
   docker compose logs -f
   
   # Локально
   tail -f data/logs/bot_*.log
   ```

---

## 🔐 Информация о паролях

### Для IMAP (используется в боте)
- **App Password:** `vmtz vvyw bnop hqig` → в .env: `vmtzvvywbnophqig` (без пробелов)
- Это специальный пароль приложения для доступа к Gmail через IMAP

### Основной пароль Gmail (для справки)
- **Email:** `serviceviguard@gmail.com`
- **Пароль:** `fgmv fjkg ofup figo`
- ⚠️ Этот пароль НЕ используется в боте (только App Password)!

---

## ⚠️ Важные замечания

### Safe Mode
По умолчанию `SAFE_MODE=true` — письма **НЕ удаляются** после пересылки.

**После тестирования** измените на:
```env
SAFE_MODE=false  # Теперь письма будут удаляться
```

### Папка "Отправленные"
Если бот не находит папку, попробуйте:
```env
# Для русского Gmail
IMAP_SENT_MAILBOX=[Gmail]/Отправленные

# Для английского Gmail (по умолчанию)
IMAP_SENT_MAILBOX=[Gmail]/Sent Mail
```

---

## ✅ Чеклист

- [ ] Файл `env.ready` переименован в `.env`
- [ ] Chat ID получен через @userinfobot
- [ ] Chat ID добавлен в `.env`
- [ ] Боту написан `/start` в Telegram
- [ ] Бот запущен (start.bat / start.sh / docker)
- [ ] Тестовое письмо отправлено
- [ ] Письмо получено в Telegram ✅

---

## 🆘 Проблемы?

### Не могу переименовать в .env
Windows может не показывать расширения файлов. Используйте команду:
```cmd
ren env.ready .env
```

### Бот не видит .env файл
Убедитесь что файл называется именно `.env` (с точкой) и находится в корне проекта:
```
BOT_Viguard/
├── .env          ← должен быть здесь!
├── app/
├── docker-compose.yml
└── ...
```

### Telegram не получает сообщения
1. Проверьте что Chat ID правильный (число)
2. Напишите боту `/start` в Telegram
3. Для группы — добавьте бота как админа

---

## 📚 Дополнительно

- Полная документация: [README.md](README.md)
- Быстрый старт: [START_HERE.md](START_HERE.md)
- Развёртывание: [DEPLOYMENT.md](DEPLOYMENT.md)

---

**🎉 Готово! Теперь запускайте бота!**

