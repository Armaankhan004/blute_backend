import os
import shutil
from typing import Any
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.file import FileUpload
from app.schemas.core import ResponseModel
import uuid

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", response_model=ResponseModel)
async def upload_file(
    file_type: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    file_ext = file.filename.split(".")[-1]
    file_name = f"{uuid.uuid4()}.{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, file_name)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    db_file = FileUpload(
        user_id=current_user.id,
        file_type=file_type,
        file_path=file_path,
        content_type=file.content_type
    )
    db.add(db_file)
    await db.commit()
    
    return {"message": "File uploaded successfully", "data": {"file_id": db_file.id}}
