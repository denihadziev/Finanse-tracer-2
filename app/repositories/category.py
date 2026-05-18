from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.category import Category
from app.repositories.base import BaseRepository

class CategoryRepository(BaseRepository[Category]):
    def __init__(self, db: AsyncSession):
        super().__init__(Category, db)

    async def get_all_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> list[Category]:
        """Получить категории пользователя с пагинацией"""
        query = select(Category).where(
            Category.user_id == user_id
        ).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def count_by_user(self, user_id: int) -> int:
        """Посчитать количество категорий пользователя"""
        query = select(func.count(Category.id)).where(Category.user_id == user_id)
        result = await self.db.execute(query)
        return result.scalar_one()

    async def get_by_id_and_user(self, id: int, user_id: int) -> Category | None:
        """Получить категорию по ID, проверяя принадлежность пользователю"""
        result = await self.db.execute(
            select(Category).where(
                and_(Category.id == id, Category.user_id == user_id)
            )
        )
        return result.scalars().first()

    async def update_by_id_and_user(self, id: int, user_id: int, **kwargs) -> Category | None:
        """Обновить категорию, проверяя принадлежность"""
        category = await self.get_by_id_and_user(id, user_id)
        if not category:
            return None
        for key, value in kwargs.items():
            setattr(category, key, value)
        await self.db.commit()
        await self.db.refresh(category)
        return category