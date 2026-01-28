from typing import Generic, TypeVar, Optional
from pydantic import BaseModel

T = TypeVar('T')

class ResponseModel(BaseModel, Generic[T]):
    data: Optional[T] = None
    message: str = "Success"
    success: bool = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
