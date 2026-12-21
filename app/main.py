
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.database.init_db import init_db

from app.api.routes.users import router as users_router
from app.api.routes.auth import router as auth_router
from app.api.routes.projects import router as projects_router
from app.api.routes.tasks import router as tasks_router
from app.api.routes.ai_tasks import router as ai_tasks_router

from app.api.routes import (
    ai_planning,
    productivity,
    task_recommendations,
    ai_agent,
    task_estimation,
    task_prediction,
    task_risk,
    standup,
    project_assistant,
    project_conversation
)


settings = get_settings()
init_db()


app = FastAPI(
    title=settings.APP_NAME,
    description="An AI-powered task planning and management assistant for developers",
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "status": "running",
        "environment": settings.ENVIRONMENT
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


app.include_router(users_router)
app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(tasks_router)
app.include_router(ai_tasks_router)

app.include_router(ai_planning.router)
app.include_router(productivity.router)
app.include_router(task_recommendations.router)
app.include_router(ai_agent.router)
app.include_router(task_estimation.router)
app.include_router(task_prediction.router)
app.include_router(task_risk.router)
app.include_router(standup.router)
app.include_router(project_assistant.router)
app.include_router(project_conversation.router)
