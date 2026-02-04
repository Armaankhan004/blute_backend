from typing import Any
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.subscription import Subscription
from app.schemas.subscription import SubscribeResponse

router = APIRouter()

@router.post("/subscribe", response_model=SubscribeResponse)
async def subscribe(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Subscribe a user to the default flat 20 coins monthly plan.
    """
    # Check if user already has an active subscription
    # For now, let's allow re-subscribing but in a real app we'd check dates
    
    start_date = datetime.utcnow()
    end_date = start_date + timedelta(days=30)
    
    # Create subscription record
    new_subscription = Subscription(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
        status="ACTIVE"
    )
    db.add(new_subscription)
    
    # Increment user coins
    current_user.subscription_coins += 20
    db.add(current_user)
    
    await db.commit()
    await db.refresh(new_subscription)
    
    return {
        "message": "Subscription successful",
        "coins_added": 20,
        "subscription": new_subscription
    }
