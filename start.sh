#!/bin/bash
# Скрипт быстрого старта для Linux/Mac

set -e

echo "🚀 Gmail → Telegram Bot - Быстрый старт"
echo "========================================"

# Проверяем .env
if [ ! -f .env ]; then
    echo "❌ Файл .env не найден!"
    echo "Создайте .env файл на основе env_example.txt"
    echo ""
    echo "Команда:"
    echo "  cp env_example.txt .env"
    echo ""
    echo "Затем отредактируйте .env и заполните ваши данные."
    exit 1
fi

echo "✓ Файл .env найден"

# Проверяем Docker
if command -v docker &> /dev/null; then
    echo "✓ Docker установлен"
    
    echo ""
    echo "Запуск через Docker Compose..."
    docker compose up -d
    
    echo ""
    echo "✓ Контейнер запущен!"
    echo ""
    echo "Проверьте логи:"
    echo "  docker compose logs -f"
    echo ""
    echo "Остановить:"
    echo "  docker compose down"
    
else
    echo "⚠ Docker не найден, запуск через Python..."
    
    # Проверяем Python
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 не установлен!"
        exit 1
    fi
    
    echo "✓ Python установлен"
    
    # Создаём виртуальное окружение если нет
    if [ ! -d "venv" ]; then
        echo "Создание виртуального окружения..."
        python3 -m venv venv
    fi
    
    echo "Активация виртуального окружения..."
    source venv/bin/activate
    
    echo "Установка зависимостей..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    
    echo ""
    echo "✓ Зависимости установлены!"
    echo ""
    echo "Запуск бота..."
    python -m app.main
fi

