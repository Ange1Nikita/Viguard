"""
Тест распознавания видео файлов.
"""
from pathlib import Path

# Список расширений видео
VIDEO_EXTENSIONS = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v', '.3gp']

def test_file(filename, content_type=""):
    """Тест определения видео."""
    path = Path(filename)
    is_video = (
        content_type.startswith("video/") or
        path.suffix.lower() in VIDEO_EXTENSIONS
    )
    
    result = "📹 ВИДЕО" if is_video else "📁 В АРХИВ"
    print(f"{result:15} | {filename:30} | content_type: {content_type}")

print("=" * 80)
print("ТЕСТ РАСПОЗНАВАНИЯ ВИДЕО")
print("=" * 80)
print()

# Примеры с правильным content_type
print("📋 С правильным content_type:")
test_file("video.mp4", "video/mp4")
test_file("video.avi", "video/x-msvideo")
test_file("photo.jpg", "image/jpeg")
test_file("document.pdf", "application/pdf")
print()

# Примеры с неправильным content_type (часто в Gmail)
print("📋 С application/octet-stream (часто в Gmail):")
test_file("video.mp4", "application/octet-stream")
test_file("video.avi", "application/octet-stream")
test_file("video.mov", "application/octet-stream")
test_file("photo.jpg", "application/octet-stream")
test_file("document.pdf", "application/octet-stream")
print()

# Все поддерживаемые форматы видео
print("📋 Все поддерживаемые форматы видео:")
for ext in VIDEO_EXTENSIONS:
    test_file(f"video{ext}", "application/octet-stream")
print()

print("=" * 80)
print("✅ ГОТОВО!")
print("=" * 80)
print()
print("Если видео НЕ отправляется после архива:")
print("1. Проверьте расширение файла")
print("2. Включите LOG_LEVEL=DEBUG в .env")
print("3. Посмотрите в логах строки 'Видео:' и 'В архив:'")


