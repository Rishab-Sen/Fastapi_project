import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.database import get_async_session
from app.auth import current_active_user
from app.models import User, Post
from app.schemas import PostResponse
from app.utils.imagekit import imagekit_helper

router = APIRouter()

@router.get("/posts", response_model=List[PostResponse])
async def get_posts(
    limit: Optional[int] = 10,
    offset: Optional[int] = 0,
    user_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_async_session)
):
    """
    Get all posts with optional pagination limit/offset and user_id filtering.
    """
    query = select(Post).options(selectinload(Post.user)).order_by(Post.created_at.desc())
    if user_id:
        query = query.filter(Post.user_id == user_id)
    
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    posts = result.scalars().all()
    return posts

@router.get("/post/{id}", response_model=PostResponse)
async def get_post(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session)
):
    """
    Retrieve details of a single post by path ID parameter.
    """
    query = select(Post).options(selectinload(Post.user)).filter(Post.id == id)
    result = await db.execute(query)
    post = result.scalars().first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    return post

@router.post("/post", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    caption: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user)
):
    """
    Upload an image or video to ImageKit.io and save post metadata.
    Only authenticated users are allowed to upload.
    """
    file_bytes = await file.read()
    file_name = file.filename or f"upload_{uuid.uuid4()}"
    
    # Determine if uploading video or image
    content_type = file.content_type or ""
    if content_type.startswith("video/") or file_name.split(".")[-1].lower() in ["mp4", "mov", "avi", "webm"]:
        file_type = "video"
    else:
        file_type = "image"
        
    # Perform upload to ImageKit.io
    url, actual_file_name = await imagekit_helper.upload_file(file_bytes, file_name)
    
    # Register post entry in local database
    post = Post(
        caption=caption,
        url=url,
        file_type=file_type,
        file_name=actual_file_name,
        user_id=user.id
    )
    
    db.add(post)
    await db.commit()
    
    # Fetch newly created post with user relation loaded to prevent ResponseValidationError
    refreshed_query = select(Post).options(selectinload(Post.user)).filter(Post.id == post.id)
    refreshed_result = await db.execute(refreshed_query)
    return refreshed_result.scalar_one()

@router.delete("/post/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user)
):
    """
    Delete a post by ID.
    Enforces authorization: Only the owner of the post is permitted to delete it.
    """
    query = select(Post).filter(Post.id == id)
    result = await db.execute(query)
    post = result.scalars().first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
        
    # Safety Check: Enforce user auth match or abort with FORBIDDEN
    if post.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete this post"
        )
        
    await db.delete(post)
    await db.commit()
    return
