```markdown
# 💰 Finance Tracker

Современное асинхронное веб-приложение для учёта личных финансов. Бэкенд на FastAPI + PostgreSQL, фронтенд на чистом JavaScript с интерактивными графиками, полная изоляция данных и встроенная аналитика.

## 🚀 Ключевые возможности

- 🔐 **JWT-аутентификация** — регистрация, вход, безопасное хранение токенов в `localStorage`
- 📂 **Управление категориями** — создание доходов/расходов, динамическая подгрузка в формы
- 💳 **Учёт транзакций** — CRUD, пагинация, фильтрация по дате, сумме и категории
- 📊 **Месячная аналитика** — автоматический расчёт доходов, расходов, баланса и лидера трат
- 📈 **Визуализация** — линейные графики трендов и круговые диаграммы (Chart.js)
- 🔒 **Data Isolation** — строгая привязка данных к `user_id` на уровне репозиториев
- 🌐 **SPA-интерфейс** — адаптивный UI на Vanilla JS + CSS Grid/Flexbox без тяжелых фреймворков
- ⚡ **Async-стек** — асинхронные запросы к БД, оптимизированные SQLAlchemy 2.0 запросы, отсутствие N+1

## 🛠 Технологический стек

| Компонент | Технологии |
|-----------|------------|
| **Backend** | Python 3.12+, FastAPI, SQLAlchemy 2.0 (async), Alembic, Pydantic V2 |
| **Auth & Security** | `python-jose` (JWT), `passlib` (Argon2), OAuth2 |
| **Database** | PostgreSQL 16, `asyncpg` |
| **Frontend** | Vanilla JS (ES6+), Chart.js, CSS3, Fetch API |
| **DevOps** | Docker, Docker Compose, Uvicorn, Nginx (для prod) |

## 📁 Структура проекта

```text
app/
├── api/v1/              # Роутеры: auth.py, categories.py, transactions.py
├── core/                # Конфигурация (settings), инициализация БД
├── dependencies/        # FastAPI DI: сессии, репозитории, get_current_user
├── models/              # SQLAlchemy модели (User, Category, Transaction)
├── repositories/        # Доступ к данным: base.py, user.py, category.py, transaction.py
├── schemas/             # Pydantic DTO для валидации запросов/ответов
├── services/            # Бизнес-логика и агрегация данных
├── utils/               # Утилиты: хеширование паролей, генерация/верификация JWT
└── frontend/            # Статический SPA: index.html, css/, js/
migrations/              # Alembic миграции БД
docker/                  # Dockerfile, entrypoint.sh, nginx.conf
.env.example             # Шаблон переменных окружения
docker-compose.yml       # Сборка и запуск сервисов
```

## ⚙️ Быстрый старт

### 1. Клонирование и подготовка
```bash
git clone <repository-url>
cd finance-tracker
cp .env.example .env
```

### 2. Настройка окружения
Откройте `.env` и заполните обязательные параметры:
```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=finance_tracker
SECRET_KEY=your_long_random_secret_key
```

### 3. Запуск через Docker
```bash
docker-compose up -d
```
Приложение автоматически:
- Поднимет PostgreSQL
- Применит миграции Alembic
- Запустит FastAPI + Uvicorn
- Отдаст фронтенд по `http://localhost:8000`

### 4. Локальная разработка (без Docker)
```bash
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🐳 Docker & Деплой

| Команда | Описание |
|---------|----------|
| `docker-compose up -d` | Запуск всех сервисов в фоне |
| `docker-compose down -v` | Остановка + удаление volumes (сброс БД) |
| `docker-compose logs -f api` | Просмотр логов бэкенда |
| `docker exec -it finance_db psql -U postgres -d finance_tracker` | Прямое подключение к БД |

Проект готов к продакшену: multi-stage сборка, healthcheck для API, автоматические миграции при старте, `.dockerignore` для минимизации образа.

## 📚 API Документация

После запуска доступны интерактивные документы:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

Все защищённые эндпоинты требуют заголовок:
```
Authorization: Bearer <your_jwt_token>
```

## 🧪 Тестирование фронтенда

1. Откройте `http://localhost:8000`
2. Зарегистрируйтесь или войдите в существующий аккаунт
3. Создайте категорию → добавьте транзакцию → откройте вкладку "Аналитика"
4. Данные автоматически обновляются, графики строятся на лету, сессия сохраняется между перезагрузками страницы.

## 📝 Лицензия
MIT. Свободное использование, модификация и распространение.
```