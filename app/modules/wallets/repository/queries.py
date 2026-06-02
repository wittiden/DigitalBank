from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.models import WalletModel


class WalletQueriesRepository:
    """Репозиторий для управления select запросами для кошельков в бд"""

    def __init__(self, async_session: AsyncSession) -> None:
        self._async_session = async_session

    async def select_wallet_by_id(self, wallet_id: UUID) -> 'WalletModel | None':
        return await self._async_session.get(WalletModel, wallet_id)

    async def select_wallets_by_user_id(self, user_id: UUID) -> list['WalletModel']:
        objs = await self._async_session.execute(select(WalletModel).where(WalletModel.user_id == user_id))
        return list(objs.scalars().all())

    async def select_wallets(self, offset: int = 0, limit: int = 100) -> list['WalletModel']:
        objs = await self._async_session.execute(select(WalletModel).offset(offset).limit(limit))
        return list(objs.scalars().all())

    async def select_wallet_by_address(self, address: str) -> 'WalletModel | None':
        return (await self._async_session.execute(select(WalletModel).where(WalletModel.address == address))).scalar_one_or_none()

    async def select_wallets_count_by_user_id(self, user_id: UUID) -> int | None:
        obj = await self._async_session.execute(select(func.count(WalletModel.wallet_id)).where(WalletModel.user_id == user_id))
        return obj.scalar()
