from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.crud.app_config import app_config as app_config_crud
from app.schemas.app_config import AppConfigResponse, AppConfigCreate, AppConfigUpdate
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("", response_model=List[AppConfigResponse])
async def get_all_configs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Get all app configurations."""
    configs = await app_config_crud.get_multi(db, skip=0, limit=100)
    return configs

@router.get("/{key}", response_model=AppConfigResponse)
async def get_config_by_key(
    key: str,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Get config by key (public endpoint for mobile apps)."""
    config = await app_config_crud.get_by_key(db, key=key)
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")
    return config

@router.post("", response_model=AppConfigResponse)
async def create_config(
    config_in: AppConfigCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Create new config (admin only)."""
    existing = await app_config_crud.get_by_key(db, key=config_in.key)
    if existing:
        raise HTTPException(status_code=400, detail="Config key already exists")
    config = await app_config_crud.create(db, obj_in=config_in)
    return config

@router.put("/{key}", response_model=AppConfigResponse)
async def update_config(
    key: str,
    config_in: AppConfigUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Update config value (admin only)."""
    config = await app_config_crud.get_by_key(db, key=key)
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")
    config = await app_config_crud.update(db, db_obj=config, obj_in=config_in)
    return config
