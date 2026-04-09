from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.services.qdrant_service import vector_db
from app.core.database import connect_db, disconnect_db
from app.core.config import settings
from app.routers import auth, syllabus, practice
from app.routers import concept_chat, current_affairs, planner, progress


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Ignition sequence started...")
    
    # ... any existing database startup code you might have ...

    # Initialize Qdrant Vector DB Collections
    await vector_db.initialize_collections()
    print("✅ Qdrant Vector DB is fully operational.")
    
    yield  # <-- The server runs here!
    
    # ... any existing shutdown code you might have ...


app = FastAPI(
    title="Trijyothi AI API",
    description="UPSC CSE Preparation Platform — Illuminate the Path",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8081",
        "https://trijyothi.ai",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,
                prefix="/api/auth",
                tags=["Authentication"])
app.include_router(syllabus.router,
                prefix="/api/syllabus",
                tags=["Syllabus"])
app.include_router(practice.router,
                prefix="/api/practice",
                tags=["Practice"])
app.include_router(concept_chat.router,
                prefix="/api/concept-chat",
                tags=["Concept Chat"])
app.include_router(current_affairs.router,
                prefix="/api/current-affairs",
                tags=["Current Affairs"])
app.include_router(planner.router,
                prefix="/api/planner",
                tags=["Strategy Planner"])
app.include_router(progress.router,
                prefix="/api/progress",
                tags=["Progress"])

app.include_router(syllabus.router)


@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status"  : "healthy",
        "app"     : settings.APP_NAME,
        "version" : "2.0.0",
        "env"     : settings.APP_ENV,
    }


@app.get("/", tags=["System"])
async def root():
    return {"message": "Trijyothi AI API is running 🔥"}