from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserResponse
from app.utils.security import hash_password, verify_password, create_access_token

class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register(self, user_in: UserCreate) -> UserResponse:
        """Регистрирует нового пользователя. Хэширует пароль."""
        # Проверяем, не занят ли email (дополнительная защита к DB constraint)
        existing = await self.user_repo.get_by_email(user_in.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        try:
            user = await self.user_repo.create(
                email=user_in.email,
                hashed_password=hash_password(user_in.password)
            )
            return UserResponse.model_validate(user)
        except IntegrityError:
            raise HTTPException(status_code=400, detail="Email already exists in DB")

    async def authenticate(self, email: str, password: str) -> str:
        """Проверяет учётные данные и возвращает JWT токен."""
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return create_access_token(subject=user.id)

    async def get_current_user(self, user_id: int) -> UserResponse:
        """Получает пользователя по ID. Используется в защищённых роутах."""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse.model_validate(user)