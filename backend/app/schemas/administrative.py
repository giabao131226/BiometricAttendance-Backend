from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class AdministrativeBase(BaseModel):
    class_code: str = Field(..., min_length=1, max_length=20)
    class_name: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = None
    lecturer_id: Optional[int] = None
    major_id: int
    status: Literal["active", "inactive"] = "active"


class AdministrativeCreate(AdministrativeBase):
    pass


class AdministrativeUpdate(BaseModel):
    class_code: Optional[str] = Field(default=None, min_length=1, max_length=20)
    class_name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    description: Optional[str] = None
    lecturer_id: Optional[int] = None
    major_id: Optional[int] = None
    status: Optional[Literal["active", "inactive"]] = None


class AdministrativeResponse(AdministrativeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted: bool = False
    deleted_at: Optional[datetime] = None