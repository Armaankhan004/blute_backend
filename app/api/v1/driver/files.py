import os
import shutil
from typing import Any, List
from datetime import date
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.crud.delivery_submission import delivery_submission as delivery_submission_crud
from app.schemas.delivery_submission import DeliverySubmissionResponse
import uuid

router = APIRouter()

UPLOAD_DIR = "uploads/screenshots"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload-screenshots", response_model=DeliverySubmissionResponse)
async def upload_screenshots(
    partner: str = Form(...),
    date: str = Form(...),  # Expecting YYYY-MM-DD format
    delivery_count: int = Form(...),
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Upload delivery screenshots with partner information, date, and delivery count.
    Awards 1 Blute Coin per delivery.
    """
    # Save all uploaded files
    file_paths = []
    for file in files:
        file_ext = file.filename.split(".")[-1]
        file_name = f"{uuid.uuid4()}.{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, file_name)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_paths.append(file_path)
    
    # Parse date string
    from datetime import datetime
    submission_date = datetime.strptime(date, '%Y-%m-%d').date()
    
    # Create delivery submission record
    submission = await delivery_submission_crud.create_submission(
        db=db,
        user_id=current_user.id,
        partner=partner,
        submission_date=submission_date,
        delivery_count=delivery_count,
        screenshot_paths=file_paths,
    )
    
    # Award Blute Coins to user (1 per delivery)
    current_user.earned_coins += submission.coins_earned
    db.add(current_user)
    await db.commit()
    await db.refresh(submission)
    
    return submission
