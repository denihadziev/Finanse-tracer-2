from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime

class UserCreate(BaseModel):
    """Схема для регистрации (входные данные)"""
    email: EmailStr
    password: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"email": "user@example.com", "password": "strongpassword123"}
        }
    )

class UserLogin(BaseModel):
    """Схема для логина"""
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    """Схема ответа (исключаем hashed_password из ответов!)"""
    id: int
    email: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)  # Позволяет конвертировать SQLAlchemy model -> dict

class Token(BaseModel):
    """Стандартная схема JWT ответа"""
    access_token: str
    token_type: str = "bearer"