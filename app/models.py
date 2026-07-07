import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
from fastapi_users_db_sqlalchemy.generics import GUID
from app.database import Base

class User(SQLAlchemyBaseUserTableUUID, Base):
    # Additional custom fields for our instagram clone
    username = Column(String, unique=True, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship to posts
    posts = relationship("Post", back_populates="user", cascade="all, delete-orphan", lazy="selectin")

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(GUID, primary_key=True, default=uuid.uuid4, index=True)
    caption = Column(String, nullable=True)
    url = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # 'image' or 'video'
    file_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship back to User
    user_id = Column(GUID, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    user = relationship("User", back_populates="posts", lazy="selectin")
