"""
Центральный экспорт всех моделей и базовых классов для Alembic.

Alembic сканирует target_metadata = Base.metadata, поэтому:
1. Обязательно импортируем Base из base.py
2. Импортируем ВСЕ модели, чтобы они зарегистрировались в метаданных
3. Используем __all__ для явного экспорта (хорошая практика)
"""

# 🔥 Базовый класс DeclarativeBase — критичен для Alembic!
from app.models.base import Base, TimestampMixin

# 🔥 Все модели — чтобы Alembic увидел их таблицы при autogenerate
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction

# Явный экспорт для статических анализаторов и автодополнения
__all__ = [
    "Base",
    "TimestampMixin", 
    "User",
    "Category",
    "Transaction"
]