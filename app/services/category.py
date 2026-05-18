from fastapi import HTTPException, status

from app.models.category import Category
from app.repositories.category import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse, CategoryList

class CategoryService:
    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo

    async def create(self, category_in: CategoryCreate, user_id: int) -> CategoryResponse:
        """Создать категорию для пользователя"""
        category = await self.category_repo.create(
            name=category_in.name,
            is_expense=category_in.is_expense,
            user_id=user_id
        )
        return CategoryResponse.model_validate(category)

    async def get_all(self, user_id: int, page: int = 1, limit: int = 20) -> CategoryList:
        """Получить список категорий с пагинацией"""
        skip = (page - 1) * limit
        items = await self.category_repo.get_all_by_user(user_id, skip=skip, limit=limit)
        total = await self.category_repo.count_by_user(user_id)
        
        return CategoryList(
            items=[CategoryResponse.model_validate(c) for c in items],
            total=total,
            page=page,
            limit=limit
        )

    async def get_by_id(self, id: int, user_id: int) -> CategoryResponse:
        """Получить категорию по ID"""
        category = await self.category_repo.get_by_id_and_user(id, user_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        return CategoryResponse.model_validate(category)

    async def update(self, id: int, user_id: int, category_in: CategoryUpdate) -> CategoryResponse:
        """Обновить категорию"""
        update_data = category_in.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(status_code=400, detail="No data to update")
            
        category = await self.category_repo.update_by_id_and_user(id, user_id, **update_data)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        return CategoryResponse.model_validate(category)

    async def delete(self, id: int, user_id: int) -> bool:
        """Удалить категорию"""
        category = await self.category_repo.get_by_id_and_user(id, user_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        await self.category_repo.delete(category)
        return True