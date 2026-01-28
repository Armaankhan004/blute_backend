from pydantic import BaseModel
from typing import Optional

class BankBase(BaseModel):
    account_number: str
    bank_name: str
    branch_name: str
    ifsc_code: str
    upi_id: Optional[str] = None

class BankCreate(BankBase):
    pass

class BankResponse(BankBase):
    is_verified: bool

    class Config:
        from_attributes = True
