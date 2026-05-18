from fastapi import APIRouter, Depends, Query, status

from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse, CategoryList
from app.dependencies.auth import get_current_user, get_category_service
from app.services.category import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_in: CategoryCreate,
    current_user: CategoryResponse = Depends(get_current_user),  # 🔥 Типизировано
    service: CategoryService = Depends(get_category_service)
):
    """Создать новую категорию"""
    # 🔥 Исправлено: используем .id вместо ["id"]
    return await service.create(category_in, user_id=current_user.id)

@router.get("", response_model=CategoryList)
async def list_categories(
    current_user: CategoryResponse = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """Получить список категорий с пагинацией"""
    # 🔥 Исправлено: используем .id вместо ["id"]
    return await service.get_all(user_id=current_user.id, page=page, limit=limit)

@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: int,
    current_user: CategoryResponse = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service)
):
    """Получить категорию по ID"""
    # 🔥 Исправлено: используем .id вместо ["id"]
    return await service.get_by_id(id=category_id, user_id=current_user.id)

@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category_in: CategoryUpdate,
    current_user: CategoryResponse = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service)
):
    """Обновить категорию"""
    # 🔥 Исправлено: используем .id вместо ["id"]
    return await service.update(id=category_id, user_id=current_user.id, category_in=category_in)

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    current_user: CategoryResponse = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service)
):
    """Удалить категорию"""
    # 🔥 Исправлено: используем .id вместо ["id"]
    await service.delete(id=category_id, user_id=current_user.id)
    return None