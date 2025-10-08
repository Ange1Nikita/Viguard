"""
Тест цикла мониторинга (без реального IMAP).
"""
import asyncio
from loguru import logger

logger.remove()
logger.add(lambda msg: print(msg, end=""), format="{time:HH:mm:ss} | {level} | {message}")

async def test_monitoring():
    """Тест бесконечного цикла мониторинга."""
    
    shutdown_event = asyncio.Event()
    check_interval = 5
    iteration = 0
    
    logger.info("Запуск теста мониторинга...")
    logger.info("Цикл должен работать БЕСКОНЕЧНО (Ctrl+C для остановки)")
    logger.info("")
    
    while not shutdown_event.is_set():
        try:
            iteration += 1
            logger.info(f"[Итерация {iteration}] Проверка новых писем...")
            
            # Имитация проверки
            await asyncio.sleep(0.1)
            has_new = iteration % 3 == 0  # Каждая 3-я итерация "находим" письма
            
            if has_new:
                logger.info(f"  → Найдено писем (имитация)")
                await asyncio.sleep(0.5)  # Имитация обработки
                logger.info(f"  → Обработка завершена, СРАЗУ проверяем снова")
                continue  # Без задержки
            else:
                logger.info(f"  → Новых нет, ждём {check_interval} секунд...")
            
            # Ждём
            try:
                await asyncio.wait_for(
                    shutdown_event.wait(),
                    timeout=check_interval
                )
                break  # Shutdown
            except asyncio.TimeoutError:
                pass  # Продолжаем
                
        except KeyboardInterrupt:
            logger.info("\n[Ctrl+C] Остановка...")
            break
    
    logger.info("Мониторинг остановлен")

if __name__ == "__main__":
    print("=" * 60)
    print("ТЕСТ БЕСКОНЕЧНОГО ЦИКЛА МОНИТОРИНГА")
    print("=" * 60)
    print()
    print("Цикл должен работать бесконечно:")
    print("  - Каждые 5 секунд проверяет 'письма'")
    print("  - Каждую 3-ю итерацию 'находит' письма")
    print("  - После обработки СРАЗУ проверяет снова")
    print()
    print("Нажмите Ctrl+C для остановки")
    print("=" * 60)
    print()
    
    try:
        asyncio.run(test_monitoring())
    except KeyboardInterrupt:
        print("\nТест завершён")
    
    print()
    print("=" * 60)
    print("Если тест остановился сам - есть проблема в логике!")
    print("Если остановился по Ctrl+C - всё работает правильно!")
    print("=" * 60)


