
from fastapi import FastAPI
from app.api.transactions import router as transactions_router
from app.api.auth import router as auth_router
from app.core.config import settings
from app.api.categories import router as categories_router
from app.api.csv_import import router as csv_import_router
from app.api.analytics import router as analytics_router
from app.api.budgets import router as budgets_router
from app.api.savings_goals import router as savings_goals_router
from app.api.ml import router as ml_router
from app.api.copilot import router as copilot_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI-Powered Personal Finance "
        "Analytics and Intelligence Platform"
    ),
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(transactions_router, prefix="/api/v1")
app.include_router(categories_router, prefix="/api/v1")
app.include_router(csv_import_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(budgets_router, prefix="/api/v1")
app.include_router(savings_goals_router, prefix="/api/v1")
app.include_router(ml_router, prefix="/api/v1")
app.include_router(copilot_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "application": "FinSensei",
        "description": "Personal Finance Intelligence Platform",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "FinSensei Backend"
    }
