from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.core.config import settings

# Создаём асинхронный движок подключения к PostgreSQL
engine = create_async_engine(
    settings.get_database_url(),
    echo=settings.debug,          # Логирование SQL-запросов в dev
    pool_pre_ping=True,           # Автоматическая проверка "живых" соединений
    pool_size=10,                 # Размер пула соединений
    max_overflow=20               # Макс. дополнительных соединений при нагрузке
)

# Фабрика сессий. expire_on_commit=False критичен для async SQLAlchemy!
# Без него после session.commit() доступ к атрибутам вызовет ошибку
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)