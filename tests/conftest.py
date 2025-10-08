"""
Pytest конфигурация и fixtures.
"""
import pytest
import asyncio
from pathlib import Path
import tempfile
import shutil


@pytest.fixture(scope="session")
def event_loop():
    """Создаём event loop для всех async тестов."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_dir():
    """Временная директория для тестов."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    # Очищаем после теста
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def sample_email_raw():
    """Пример сырого email сообщения."""
    return b"""From: sender@example.com
To: recipient@example.com
Subject: Test Email
Date: Mon, 01 Jan 2024 12:00:00 +0000
Message-ID: <test123@example.com>
Content-Type: text/plain; charset="utf-8"

This is a test email body.
"""


@pytest.fixture
def sample_email_with_attachment():
    """Пример email с вложением."""
    return b"""From: sender@example.com
To: recipient@example.com
Subject: Email with Attachment
Date: Mon, 01 Jan 2024 12:00:00 +0000
Message-ID: <test456@example.com>
MIME-Version: 1.0
Content-Type: multipart/mixed; boundary="----=_Part_123"

------=_Part_123
Content-Type: text/plain; charset="utf-8"

Email body with attachment.

------=_Part_123
Content-Type: application/octet-stream; name="test.txt"
Content-Disposition: attachment; filename="test.txt"
Content-Transfer-Encoding: base64

VGVzdCBmaWxlIGNvbnRlbnQ=

------=_Part_123--
"""


@pytest.fixture
def sample_email_html():
    """Пример email с HTML."""
    return b"""From: sender@example.com
To: recipient@example.com
Subject: HTML Email
Date: Mon, 01 Jan 2024 12:00:00 +0000
Message-ID: <test789@example.com>
MIME-Version: 1.0
Content-Type: text/html; charset="utf-8"

<html>
<head><title>Test</title></head>
<body>
<h1>Test HTML Email</h1>
<p>This is a <strong>test</strong> email.</p>
</body>
</html>
"""

