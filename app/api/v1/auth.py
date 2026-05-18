from fastapi import APIRouter, Depends, status

from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.dependencies.auth import get_current_user, get_user_service
from app.services.user import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    service: UserService = Depends(get_user_service)
):
    """Регистрация нового пользователя."""
    return await service.register(user_in)

@router.post("/login", response_model=Token)
async def login(
    form_data: UserLogin,
    service: UserService = Depends(get_user_service)
):
    """Аутентификация и получение JWT токена."""
    access_token = await service.authenticate(form_data.email, form_data.password)
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def read_current_user(
    # 🔥 Возвращаем типизированный UserResponse
    current_user: UserResponse = Depends(get_current_user)
):
    """Получение данных текущего авторизованного пользователя."""
    return current_user