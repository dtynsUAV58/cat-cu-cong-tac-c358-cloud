from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .crud import ensure_default_admin
from .database import SessionLocal, create_all
from .routers import admin_routes, assignment_routes, auth_routes, history_routes, people_routes, stats_routes, user_routes


settings = get_settings()
app = FastAPI(
    title="Cắt cử công tác C358 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    create_all()
    db = SessionLocal()
    try:
        ensure_default_admin(db, settings.REQUIRED_LOGIN_USERNAME, settings.REQUIRED_LOGIN_PASSWORD, settings.REQUIRED_LOGIN_FULL_NAME)
        if settings.ADMIN_DEFAULT_USERNAME != settings.REQUIRED_LOGIN_USERNAME:
            ensure_default_admin(db, settings.ADMIN_DEFAULT_USERNAME, settings.ADMIN_DEFAULT_PASSWORD, settings.ADMIN_DEFAULT_FULL_NAME)
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "C358 backend is running"}


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(auth_routes.router, prefix="/api")
app.include_router(user_routes.router, prefix="/api")
app.include_router(people_routes.router, prefix="/api")
app.include_router(assignment_routes.router, prefix="/api")
app.include_router(history_routes.router, prefix="/api")
app.include_router(stats_routes.router, prefix="/api")
app.include_router(admin_routes.router, prefix="/api")
