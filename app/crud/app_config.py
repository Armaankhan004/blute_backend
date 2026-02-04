from typing import Optional, List
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.app_config import AppConfig
from app.schemas.app_config import AppConfigCreate, AppConfigUpdate

class CRUDAppConfig(CRUDBase[AppConfig, AppConfigCreate, AppConfigUpdate]):
    async def get_by_key(self, db: AsyncSession, *, key: str) -> Optional[AppConfig]:
        """Get config by key."""
        result = await db.execute(
            select(AppConfig).filter(AppConfig.key == key, AppConfig.is_active == True)
        )
        return result.scalars().first()
    
    async def get_value(self, db: AsyncSession, *, key: str, default: str = None) -> Optional[str]:
        """Get config value by key, return default if not found."""
        config = await self.get_by_key(db, key=key)
        return config.value if config else default
    
    async def get_int_value(self, db: AsyncSession, *, key: str, default: int = 0) -> int:
        """Get config value as integer."""
        value = await self.get_value(db, key=key)
        try:
            return int(value) if value else default
        except ValueError:
            return default
    
    async def get_bool_value(self, db: AsyncSession, *, key: str, default: bool = False) -> bool:
        """Get config value as boolean."""
        value = await self.get_value(db, key=key)
        if value is None:
            return default
        return value.lower() in ('true', '1', 'yes')
    
    async def get_float_value(self, db: AsyncSession, *, key: str, default: float = 0.0) -> float:
        """Get config value as float."""
        value = await self.get_value(db, key=key)
        try:
            return float(value) if value else default
        except ValueError:
            return default
    
    async def set_value(self, db: AsyncSession, *, key: str, value: str, description: str = None) -> AppConfig:
        """Set or update config value."""
        config = await self.get_by_key(db, key=key)
        if config:
            config.value = value
            if description:
                config.description = description
            await db.commit()
            await db.refresh(config)
        else:
            config = AppConfig(key=key, value=value, description=description)
            db.add(config)
            await db.commit()
            await db.refresh(config)
        return config

app_config = CRUDAppConfig(AppConfig)
