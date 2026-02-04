import os
import shutil
from typing import Any, List
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.partner_id import PartnerID
from app.schemas.partner_id import PartnerIDResponse, PartnerIDCreate
import uuid

router = APIRouter()

UPLOAD_DIR = "uploads/partner_ids"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/", response_model=List[PartnerIDResponse])
async def list_partner_ids(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    List all partner IDs for the current user.
    """
    result = await db.execute(
        select(PartnerID).filter(PartnerID.user_id == current_user.id)
    )
    return result.scalars().all()

@router.post("/", response_model=PartnerIDResponse)
async def create_partner_id(
    platform: str = Form(...),
    partner_id_code: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Add a new partner ID with a photo of the ID card.
    """
    # Save the photo
    file_ext = file.filename.split(".")[-1]
    file_name = f"{uuid.uuid4()}.{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, file_name)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create the record
    partner_id = PartnerID(
        user_id=current_user.id,
        platform=platform,
        partner_id_code=partner_id_code,
        id_photo_url=file_path
    )
    
    db.add(partner_id)
    await db.commit()
    await db.refresh(partner_id)
    
    return partner_id

@router.delete("/{partner_id_id}")
async def delete_partner_id(
    partner_id_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Delete a partner ID record.
    """
    result = await db.execute(
        select(PartnerID).filter(
            PartnerID.id == partner_id_id,
            PartnerID.user_id == current_user.id
        )
    )
    partner_id = result.scalar_one_or_none()
    
    if not partner_id:
        raise HTTPException(status_code=404, detail="Partner ID not found")
    
    # Optionally delete the file too
    if partner_id.id_photo_url and os.path.exists(partner_id.id_photo_url):
        os.remove(partner_id.id_photo_url)
        
    await db.delete(partner_id)
    await db.commit()
    
    return {"status": "success"}
