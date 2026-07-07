from fastapi import APIRouter
from app.auth import fastapi_users_app, auth_backend
from app.schemas import UserRead, UserCreate, UserUpdate

router = APIRouter()

# Endpoint: POST /auth/jwt/login
router.include_router(
    fastapi_users_app.get_auth_router(auth_backend),
    prefix="/auth/jwt",
    tags=["auth"]
)

# Endpoint: POST /auth/register
router.include_router(
    fastapi_users_app.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["auth"]
)

# Endpoint: GET /users/me, PATCH /users/me
router.include_router(
    fastapi_users_app.get_users_router(UserRead, UserUpdate),
    prefix="/users",
    tags=["users"]
)
