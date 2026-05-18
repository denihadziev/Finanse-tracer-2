"""
Dependency Injection контейнер для FastAPI.

Здесь регистрируются все сервисы и репозитории, чтобы FastAPI
автоматически создавал и закрывал их для каждого запроса.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError

from app.dependencies.database import get_db
from app.repositories.user import UserRepository
from app.repositories.category import CategoryRepository
from app.repositories.transaction import TransactionRepository
from app.services.user import UserService
from app.services.category import CategoryService
from app.services.transaction import TransactionService
from app.utils.security import decode_access_token

# =============================================================================
# 🔐 AUTH DEPENDENCIES
# =============================================================================

# Стандартный механизм FastAPI для чтения Bearer токена из заголовка
# Автоматически ищет: Authorization: Bearer <token>
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    """
    DI: Создаёт репозиторий пользователей.
    
    FastAPI автоматически передаст сюда сессию БД из get_db().
    """
    return UserRepository(db=db)


def get_user_service(repo: UserRepository = Depends(get_user_repo)) -> UserService:
    """
    DI: Создаёт сервис пользователей.
    
    Цепочка: get_db() → get_user_repo() → get_user_service()
    """
    return UserService(user_repo=repo)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    service: UserService = Depends(get_user_service)
) -> dict:
    """
    DI: Извлекает и валидирует JWT токен, возвращает данные текущего пользователя.
    
    Используется в защищённых роутах как:
        current_user: dict = Depends(get_current_user)
    
    Raises:
        HTTPException 401: если токен невалиден, просрочен или пользователь не найден
    """
    try:
        # Декодируем токен и извлекаем user_id из payload.sub
        payload = decode_access_token(token)
        user_id: str = payload.get("sub")
        if user_id is None:
            raise JWTError("Invalid token payload: missing 'sub'")
            
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e
    
    # Получаем пользователя из БД
    return await service.get_current_user(int(user_id))


# =============================================================================
# 📁 CATEGORY DEPENDENCIES
# =============================================================================

def get_category_repo(db: AsyncSession = Depends(get_db)) -> CategoryRepository:
    """DI: Создаёт репозиторий категорий."""
    return CategoryRepository(db=db)


def get_category_service(
    repo: CategoryRepository = Depends(get_category_repo)
) -> CategoryService:
    """DI: Создаёт сервис категорий."""
    return CategoryService(category_repo=repo)


# =============================================================================
# 💰 TRANSACTION DEPENDENCIES
# =============================================================================

def get_transaction_repo(db: AsyncSession = Depends(get_db)) -> TransactionRepository:
    """DI: Создаёт репозиторий транзакций."""
    return TransactionRepository(db=db)


def get_transaction_service(
    transaction_repo: TransactionRepository = Depends(get_transaction_repo),
    category_repo: CategoryRepository = Depends(get_category_repo)
) -> TransactionService:
    """
    DI: Создаёт сервис транзакций.
    
    Требует оба репозитория, потому что при создании транзакции
    нужно проверить, что категория принадлежит пользователю.
    """
    return TransactionService(
        transaction_repo=transaction_repo,
        category_repo=category_repo
    )


# =============================================================================
# 🎯 COMBINED DEPENDENCIES (опционально, для удобства)
# =============================================================================

async def get_current_user_id(
    current_user: dict = Depends(get_current_user)
) -> int:
    """
    DI: Возвращает только ID текущего пользователя.
    
    Удобно, когда в роуте нужен только user_id, а не весь объект.
    """
    return current_user["id"]