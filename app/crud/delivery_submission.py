from typing import List
from uuid import UUID
from datetime import date
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.delivery_submission import DeliverySubmission
from app.schemas.delivery_submission import DeliverySubmissionCreate

class CRUDDeliverySubmission(CRUDBase[DeliverySubmission, DeliverySubmissionCreate, DeliverySubmissionCreate]):
    async def create_submission(
        self, 
        db: AsyncSession, 
        user_id: UUID,
        partner: str,
        submission_date: date,
        delivery_count: int,
        screenshot_paths: List[str],
    ) -> DeliverySubmission:
        coins_earned = max(1, delivery_count)  # 1 coin per delivery, minimum 1
        submission = DeliverySubmission(
            user_id=user_id,
            partner=partner,
            date=submission_date,
            delivery_count=delivery_count,
            screenshot_paths=screenshot_paths,
            coins_earned=coins_earned
        )
        db.add(submission)
        await db.commit()
        await db.refresh(submission)
        return submission
    
    async def get_user_submissions(
        self, 
        db: AsyncSession, 
        user_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[DeliverySubmission]:
        query = select(DeliverySubmission).filter(
            DeliverySubmission.user_id == user_id
        ).offset(skip).limit(limit).order_by(DeliverySubmission.created_at.desc())
        result = await db.execute(query)
        return list(result.scalars().all())

delivery_submission = CRUDDeliverySubmission(DeliverySubmission)
