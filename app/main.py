from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import users, posts

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Automatically execute database migrations / table creation at startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title="Instagram Clone API",
    description="Backend API for Instagram Clone using FastAPI, FastAPI Users, and SQLite Async connections",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for local frontend execution
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Test/Hello-world endpoint as requested
@app.get("/hello-world")
async def hello_world():
    return {"message": "Hello World"}

# Mountrouters
app.include_router(users.router)
app.include_router(posts.router)
