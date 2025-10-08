@echo off
REM Скрипт быстрого старта для Windows

echo ======================================
echo Gmail -^> Telegram Bot - Быстрый старт
echo ======================================
echo.

REM Проверяем .env
if not exist .env (
    echo ❌ Файл .env не найден!
    echo Создайте .env файл на основе env_example.txt
    echo.
    echo Команда:
    echo   copy env_example.txt .env
    echo.
    echo Затем отредактируйте .env и заполните ваши данные.
    pause
    exit /b 1
)

echo ✓ Файл .env найден
echo.

REM Проверяем Docker
docker --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Docker установлен
    echo.
    echo Запуск через Docker Compose...
    docker compose up -d
    
    echo.
    echo ✓ Контейнер запущен!
    echo.
    echo Проверьте логи:
    echo   docker compose logs -f
    echo.
    echo Остановить:
    echo   docker compose down
    echo.
    pause
    exit /b 0
)

echo ⚠ Docker не найден, запуск через Python...
echo.

REM Проверяем Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python не установлен!
    pause
    exit /b 1
)

echo ✓ Python установлен
echo.

REM Создаём виртуальное окружение если нет
if not exist venv (
    echo Создание виртуального окружения...
    python -m venv venv
)

echo Активация виртуального окружения...
call venv\Scripts\activate.bat

echo Установка зависимостей...
python -m pip install -q --upgrade pip
pip install -q -r requirements.txt

echo.
echo ✓ Зависимости установлены!
echo.
echo Запуск бота...
python -m app.main

pause

