@echo off
chcp 65001 >nul
echo ========================================
echo Gmail -^> Telegram Bot - Быстрая настройка
echo ========================================
echo.

REM Переименовываем env.ready в .env
if exist env.ready (
    echo ✓ Переименование env.ready в .env...
    copy /Y env.ready .env >nul
    echo ✓ Файл .env создан с вашими данными!
    echo.
) else (
    echo ❌ Файл env.ready не найден!
    pause
    exit /b 1
)

echo ============================================
echo ✅ НАСТРОЙКА ЗАВЕРШЕНА!
echo ============================================
echo.
echo Ваши данные в .env:
echo   • Telegram Bot: 7438689345:AAEJ...
echo   • Chat ID: 3178822711
echo   • Gmail: serviceviguard@gmail.com
echo   • App Password: настроен
echo.
echo ============================================
echo 🚀 ЗАПУСК БОТА
echo ============================================
echo.
echo Выберите способ запуска:
echo.
echo   1. Python (локально)
echo   2. Docker Compose
echo   3. Выход (настроить позже)
echo.
set /p choice="Ваш выбор (1-3): "

if "%choice%"=="1" goto python_run
if "%choice%"=="2" goto docker_run
if "%choice%"=="3" goto end

:python_run
echo.
echo Запуск через Python...
echo.
if not exist venv (
    echo Создание виртуального окружения...
    python -m venv venv
)
echo Активация виртуального окружения...
call venv\Scripts\activate.bat
echo Установка зависимостей...
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo.
echo ✓ Зависимости установлены!
echo.
echo Запуск бота...
python -m app.main
goto end

:docker_run
echo.
echo Запуск через Docker Compose...
docker compose up -d
echo.
echo ✓ Контейнер запущен!
echo.
echo Просмотр логов:
echo   docker compose logs -f
echo.
echo Остановка:
echo   docker compose down
echo.
pause
goto end

:end
echo.
echo ============================================
echo Готово! Бот настроен.
echo ============================================
echo.
echo 📚 Документация:
echo   • START_HERE.md - начните отсюда
echo   • README.md - полная документация
echo   • SETUP_ENV.md - настройка окружения
echo.
pause

