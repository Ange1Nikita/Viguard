@echo off
chcp 65001 >nul
echo ========================================
echo Активация удаления писем
echo ========================================
echo.

REM Обновляем .env из env.ready
echo Обновление .env файла...
copy /Y env.ready .env >nul

if %errorlevel% equ 0 (
    echo ✅ Конфигурация обновлена!
    echo.
    echo SAFE_MODE=false
    echo.
    echo Теперь письма будут УДАЛЯТЬСЯ после
    echo успешной доставки в Telegram.
    echo.
    echo ========================================
    echo Перезапустите бота:
    echo   python -m app.main
    echo ========================================
) else (
    echo ❌ Ошибка обновления .env
)
echo.
pause

