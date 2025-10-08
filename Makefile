.PHONY: help install install-dev test lint format clean run docker-build docker-run docker-stop

help:
	@echo "Доступные команды:"
	@echo "  make install      - Установить зависимости"
	@echo "  make install-dev  - Установить dev зависимости"
	@echo "  make test         - Запустить тесты"
	@echo "  make lint         - Проверить код (ruff, flake8)"
	@echo "  make format       - Форматировать код"
	@echo "  make clean        - Очистить временные файлы"
	@echo "  make run          - Запустить бота локально"
	@echo "  make docker-build - Собрать Docker образ"
	@echo "  make docker-run   - Запустить в Docker Compose"
	@echo "  make docker-stop  - Остановить Docker Compose"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

test:
	pytest tests/ -v --cov=app --cov-report=term-missing

lint:
	ruff check app/ tests/
	flake8 app/ tests/ --max-line-length=100 --extend-ignore=E203,W503

format:
	black app/ tests/
	ruff check --fix app/ tests/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .coverage htmlcov/ dist/ build/

run:
	python -m app.main

docker-build:
	docker build -t gmail-telegram-forwarder:latest .

docker-run:
	docker compose up -d

docker-stop:
	docker compose down

docker-logs:
	docker compose logs -f

