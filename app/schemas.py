import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from fastapi_users import schemas

# fastapi-users schemas
class UserRead(schemas.BaseUser[uuid.UUID]):
    username: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class UserCreate(schemas.BaseUserCreate):
    username: str

class UserUpdate(schemas.BaseUserUpdate):
    username: Optional[str] = None

# Post schemas
class PostBase(BaseModel):
    caption: Optional[str] = None
    url: str
    file_type: str
    file_name: str

class PostCreate(PostBase):
    pass

class PostResponse(PostBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    user: UserRead

    class Config:
        from_attributes = True
