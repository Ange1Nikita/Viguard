# 🚀 Руководство по развёртыванию

Полное руководство по развёртыванию Gmail → Telegram бота на различных платформах.

## 📋 Предварительные требования

- ✅ Gmail с включённым IMAP
- ✅ App Password (16 символов)
- ✅ Telegram Bot Token
- ✅ Telegram Chat ID

## 🖥️ Локальный запуск (Development)

### Вариант 1: Автоматический скрипт

**Windows:**
```cmd
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

### Вариант 2: Ручной запуск

```bash
# 1. Создайте .env
cp env_example.txt .env
# Отредактируйте .env

# 2. Создайте виртуальное окружение
python -m venv venv

# 3. Активируйте
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Установите зависимости
pip install -r requirements.txt

# 5. Запустите
python -m app.main
```

## 🐳 Docker (Production)

### Docker Compose (рекомендуется)

```bash
# 1. Создайте .env файл
cp env_example.txt .env
# Отредактируйте .env

# 2. Запустите
docker compose up -d

# 3. Проверьте логи
docker compose logs -f

# 4. Остановите
docker compose down
```

### Docker CLI

```bash
# Сборка
docker build -t gmail-telegram-bot .

# Запуск
docker run -d \
  --name gmail-bot \
  --restart always \
  -v $(pwd)/data:/app/data \
  --env-file .env \
  gmail-telegram-bot

# Логи
docker logs -f gmail-bot

# Остановка
docker stop gmail-bot
docker rm gmail-bot
```

## ☁️ VPS (Ubuntu/Debian)

### Подготовка сервера

```bash
# 1. Обновление системы
sudo apt update && sudo apt upgrade -y

# 2. Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 3. Установка Docker Compose
sudo apt install docker-compose-plugin -y

# 4. Перелогиньтесь
exit
# Подключитесь снова
```

### Развёртывание

```bash
# 1. Создайте директорию
mkdir -p ~/gmail-telegram-bot
cd ~/gmail-telegram-bot

# 2. Клонируйте репозиторий (или скачайте файлы)
git clone https://github.com/YOUR_USERNAME/bot_viguard.git .

# Или используйте готовый образ из GHCR
# Создайте только docker-compose.yml и .env

# 3. Создайте .env
nano .env
# Вставьте ваши настройки (см. env_example.txt)

# 4. Запустите
docker compose up -d

# 5. Проверьте статус
docker compose ps
docker compose logs -f
```

### Автозапуск (Systemd)

Если не используете Docker Compose:

```bash
# Создайте systemd service
sudo nano /etc/systemd/system/gmail-telegram-bot.service
```

```ini
[Unit]
Description=Gmail to Telegram Email Forwarder
After=docker.service
Requires=docker.service

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/gmail-telegram-bot
ExecStart=/usr/bin/docker compose up
ExecStop=/usr/bin/docker compose down
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Активация
sudo systemctl daemon-reload
sudo systemctl enable gmail-telegram-bot
sudo systemctl start gmail-telegram-bot

# Проверка
sudo systemctl status gmail-telegram-bot
```

## 🌐 PaaS платформы

### Railway.app

1. Зарегистрируйтесь на [Railway](https://railway.app/)
2. Создайте новый проект
3. Подключите GitHub репозиторий
4. Добавьте переменные окружения (из .env)
5. Deploy автоматически запустится

**Примечание:** Railway предоставляет $5/месяц бесплатно.

### Fly.io

```bash
# 1. Установите flyctl
curl -L https://fly.io/install.sh | sh

# 2. Логин
fly auth login

# 3. Создайте приложение
fly launch

# 4. Установите secrets
fly secrets set TELEGRAM_BOT_TOKEN="your_token"
fly secrets set TELEGRAM_CHAT_ID="your_chat_id"
fly secrets set IMAP_USER="your_email"
fly secrets set IMAP_PASSWORD="your_password"

# 5. Deploy
fly deploy

# 6. Логи
fly logs
```

### Render.com

1. Зарегистрируйтесь на [Render](https://render.com/)
2. Создайте новый **Docker** сервис
3. Подключите GitHub репозиторий
4. Добавьте Environment Variables
5. Deploy

**Преимущество:** бесплатный tier доступен.

## 🖥️ AWS EC2

### Настройка EC2

```bash
# 1. Создайте EC2 инстанс (Ubuntu 22.04 LTS)
# 2. Подключитесь по SSH
ssh -i your-key.pem ubuntu@your-ec2-ip

# 3. Установите Docker (см. раздел VPS выше)

# 4. Клонируйте репозиторий
git clone https://github.com/YOUR_USERNAME/bot_viguard.git
cd bot_viguard

# 5. Настройте .env
nano .env

# 6. Запустите
docker compose up -d
```

### Security Group

Откройте только необходимые порты:
- ✅ 22 (SSH) — только ваш IP
- ❌ Остальные порты закрыты (бот работает исходящие соединения)

## 🔄 Обновление

### Docker Compose

```bash
# 1. Остановите
docker compose down

# 2. Обновите код
git pull

# 3. Пересоберите (если изменился Dockerfile)
docker compose build

# 4. Запустите
docker compose up -d
```

### С GHCR образом

```bash
# 1. Обновите образ
docker compose pull

# 2. Перезапустите
docker compose up -d
```

## 📊 Мониторинг

### Логи

```bash
# Docker Compose
docker compose logs -f

# Docker CLI
docker logs -f gmail-bot

# Файловые логи
tail -f data/logs/bot_*.log
```

### Healthcheck

```bash
# Проверка статуса контейнера
docker ps

# Детали healthcheck
docker inspect gmail-bot | grep -A 10 Health
```

### Автоматические алерты

Настройте мониторинг через:
- **UptimeRobot** — проверка доступности
- **Sentry** — отслеживание ошибок
- **Prometheus + Grafana** — метрики

## 🔒 Безопасность

### Рекомендации

1. ✅ **Используйте App Password**, не основной пароль Gmail
2. ✅ **Храните .env в безопасности**, не коммитьте в git
3. ✅ **Обновляйте зависимости** регулярно
4. ✅ **Мониторьте логи** на подозрительную активность
5. ✅ **Ограничьте доступ к VPS** (firewall, SSH keys)

### Секреты в CI/CD

Для GitHub Actions:
1. Settings → Secrets and variables → Actions
2. Добавьте:
   - `GHCR_TOKEN` (или используйте `GITHUB_TOKEN`)
   - (Опционально) `TELEGRAM_BOT_TOKEN`, `IMAP_PASSWORD` и т.д.

## 🐛 Troubleshooting

### Контейнер не запускается

```bash
# Проверьте логи
docker compose logs

# Проверьте .env
cat .env

# Пересоберите
docker compose build --no-cache
docker compose up -d
```

### Проблемы с правами (Linux)

```bash
# Измените владельца data/ на вашего пользователя
sudo chown -R $USER:$USER data/

# Или используйте Docker volumes
docker volume create gmail_bot_data
# Измените docker-compose.yml
```

### Высокое потребление ресурсов

- Проверьте размер `data/temp/` — удалите старые файлы
- Уменьшите `MAX_TEXT_PREVIEW_CHARS`
- Ограничьте параллелизм в `processor.py` (уменьшите Semaphore)

## 📚 Дополнительные ресурсы

- [Docker документация](https://docs.docker.com/)
- [GitHub Actions](https://docs.github.com/en/actions)
- [Railway документация](https://docs.railway.app/)
- [Fly.io документация](https://fly.io/docs/)

## ✅ Чеклист для Production

- [ ] App Password создан и проверен
- [ ] SAFE_MODE=false (после тестирования)
- [ ] Docker образ собран и работает
- [ ] .env файл настроен корректно
- [ ] Логи мониторятся
- [ ] Автозапуск настроен (systemd / restart: always)
- [ ] Backups настроены (data/processed.db)
- [ ] Алерты настроены (опционально)
- [ ] Документация прочитана полностью

---

**🎉 Готово! Бот работает 24/7!**

Для получения помощи смотрите [README.md](README.md) или создайте Issue на GitHub.

