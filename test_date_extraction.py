"""
Тест извлечения даты из темы письма.
"""
import re
from datetime import datetime


def extract_date_from_subject(subject: str) -> str:
    """Извлечь дату из темы письма."""
    # Паттерн для даты в формате: YYYY-MM-DD HH:MM:SS
    pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})'
    match = re.search(pattern, subject)
    
    if match:
        date_str = match.group(1)
        try:
            # Парсим дату из темы
            dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
            # Форматируем в нужный формат
            return dt.strftime("%d.%m.%Y %H:%M:%S")
        except Exception as e:
            print(f"Ошибка: {e}")
            return ""
    
    return ""


print("=" * 80)
print("ТЕСТ ИЗВЛЕЧЕНИЯ ДАТЫ ИЗ ТЕМЫ ПИСЬМА")
print("=" * 80)
print()

# Тестовые темы
test_subjects = [
    "Р027УУ93(Сигнализация усталости от вождения Уровень 2) 2025-10-02 03:51:16",
    "Х151РЕ123(Тревога без забегания на долгое время Уровень 1) 2025-10-02 08:42:27",
    "Тема без даты",
    "2024-12-31 23:59:59 Дата в начале",
    "Дата в середине 2025-01-15 12:30:45 темы",
]

for i, subject in enumerate(test_subjects, 1):
    print(f"Тест {i}:")
    print(f"  Тема: {subject}")
    date = extract_date_from_subject(subject)
    if date:
        print(f"  ✅ Дата: {date}")
    else:
        print(f"  ❌ Дата не найдена")
    print()

print("=" * 80)
print("Ваши темы писем:")
print("  Формат: ...текст... YYYY-MM-DD HH:MM:SS")
print("  Пример: Р027УУ93(...) 2025-10-02 03:51:16")
print()
print("Дата в описании: DD.MM.YYYY HH:MM:SS")
print("  Пример: 02.10.2025 03:51:16")
print("=" * 80)


