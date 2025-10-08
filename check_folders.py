"""
Скрипт для проверки доступных папок в Gmail.
"""
import asyncio
import aioimaplib
from app.settings import settings


async def list_folders():
    """Показать все доступные папки в Gmail."""
    print("Подключение к Gmail...")
    
    # Подключаемся
    client = aioimaplib.IMAP4_SSL(
        host=settings.imap_host,
        port=settings.imap_port,
        timeout=30
    )
    
    await client.wait_hello_from_server()
    
    # Авторизуемся
    print(f"Авторизация: {settings.imap_user}")
    response = await client.login(settings.imap_user, settings.imap_password)
    
    if response.result != "OK":
        print(f"❌ Ошибка авторизации: {response}")
        return
    
    print("✅ Успешно подключились!\n")
    
    # Получаем список всех папок
    print("Получаем список папок...")
    response = await client.list('""', '*')
    
    if response.result != "OK":
        print(f"❌ Ошибка получения списка: {response}")
        return
    
    print("\n" + "="*60)
    print("ДОСТУПНЫЕ ПАПКИ В GMAIL:")
    print("="*60)
    
    sent_folders = []
    
    for line in response.lines:
        # Парсим строку типа: ('(\\HasNoChildren) "/" "INBOX"',)
        if isinstance(line, bytes):
            line = line.decode('utf-8', errors='replace')
        
        line_str = str(line)
        
        # Извлекаем имя папки (после последних кавычек)
        if '"' in line_str:
            parts = line_str.split('"')
            if len(parts) >= 4:
                folder_name = parts[-2]
                print(f"  • {folder_name}")
                
                # Ищем папки "Отправленные"
                if any(keyword in folder_name.lower() for keyword in ['sent', 'отправлен']):
                    sent_folders.append(folder_name)
    
    print("="*60)
    
    if sent_folders:
        print("\n🎯 НАЙДЕНЫ ПАПКИ 'ОТПРАВЛЕННЫЕ':")
        print("="*60)
        for folder in sent_folders:
            print(f"  ✅ {folder}")
        print("="*60)
        
        print("\n📝 ДОБАВЬТЕ В .env ФАЙЛ:")
        print(f'IMAP_SENT_MAILBOX={sent_folders[0]}')
    else:
        print("\n⚠️ Папки 'Отправленные' не найдены!")
        print("Проверьте список выше и найдите нужную папку вручную.")
    
    # Отключаемся
    await client.logout()
    print("\n✅ Готово!")


if __name__ == "__main__":
    asyncio.run(list_folders())

