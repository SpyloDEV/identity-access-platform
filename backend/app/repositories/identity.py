from typing import TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


class Repository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, model: type[T], object_id: str) -> T | None:
        return await self.session.get(model, object_id)

    async def add(self, instance: T) -> T:
        self.session.add(instance)
        await self.session.flush()
        return instance
