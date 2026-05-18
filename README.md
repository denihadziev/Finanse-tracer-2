# Finance Tracker (Python FastAPI)

Перенос Go-проекта на современный Python стек.

## 📦 Стек
- **Backend**: FastAPI, SQLAlchemy 2.0 (async), Pydantic V2
- **DB**: PostgreSQL 16, asyncpg
- **Auth**: JWT (HS256), Bcrypt
- **Infra**: Docker, Docker Compose, Alembic
- **Tests**: pytest, httpx

## 🚀 Быстрый старт (Этап 1)
1. Скопируйте `.env.example` в `.env` и заполните значения.
2. Создайте виртуальное окружение: `python3.12 -m venv venv && source venv/bin/activate`
3. Установите зависимости: `pip install -r requirements.txt`
4. Запустите БД: `docker-compose up -d`
5. Запустите сервер: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
6. Откройте Swagger: `http://localhost:8000/docs`

## 📁 Архитектура
Следует принципам Clean Architecture + Repository/Service Pattern.
См. документацию в папке `docs/`.