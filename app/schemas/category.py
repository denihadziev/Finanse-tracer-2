from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional

class CategoryCreate(BaseModel):
    """Схема создания категории"""
    name: str = Field(..., min_length=1, max_length=100, description="Название категории")
    is_expense: bool = Field(default=True, description="True = расход, False = доход")

    model_config = ConfigDict(
        json_schema_extra={"example": {"name": "Продукты", "is_expense": True}}
    )

class CategoryUpdate(BaseModel):
    """Схема обновления категории (все поля опциональны)"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    is_expense: Optional[bool] = None

class CategoryResponse(BaseModel):
    """Ответ с данными категории"""
    id: int
    name: str
    is_expense: bool
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CategoryList(BaseModel):
    """Пагинированный список категорий"""
    items: list[CategoryResponse]
    total: int
    page: int
    limit: int