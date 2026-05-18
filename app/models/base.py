from datetime import datetime, timezone
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    """
    Базовый класс для всех моделей.
    SQLAlchemy 2.0 требует DeclarativeBase для маппинга.
    """
    pass

class TimestampMixin:
    """
    Миксин для автоматического добавления полей времени.
    server_default=func.now() -> время ставится на стороне БД (надёжнее, чем Python).
    onupdate=func.now() -> обновляется при любом изменении строки.
    """
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )