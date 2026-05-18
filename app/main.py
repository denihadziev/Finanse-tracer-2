import contextlib
from collections.abc import AsyncGenerator
from pathlib import Path

from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import settings
from app.core.database import engine

# 🔥 Путь к фронтенду
FRONTEND_DIR = Path(__file__).parent / "frontend"

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    print(f"🚀 Запуск {settings.app_name} в окружении {settings.app_env}")
    yield
    print("🛑 Остановка. Закрытие соединений БД...")
    await engine.dispose()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    debug=settings.debug
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "environment": settings.app_env}

# =============================================================================
# 🔥 СТАТИКА: Правильный порядок монтирования (специфичные → общие)
# =============================================================================

# 1. Сначала монтируем JS и CSS отдельно (чтобы они не перехватывались общим /static)
app.mount("/static/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="static_js")
app.mount("/static/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="static_css")

# 2. Затем общий /static для картинок, иконок и т.д. (если будут)
# app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="static_assets")

# =============================================================================
# 🔥 FRONTEND: SPA-роутинг
# =============================================================================

@app.get("/")
async def serve_index():
    """Отдаёт index.html для главной страницы"""
    return FileResponse(str(FRONTEND_DIR / "index.html"))

@app.get("/{full_path:path}")
async def serve_spa_fallback(request: Request, full_path: str):
    """
    SPA fallback: если путь не является API, документацией или статикой,
    отдаём index.html, чтобы роутинг обрабатывался на фронтенде.
    """
    # Исключаем системные пути
    excluded = ["api/", "docs", "redoc", "openapi.json", "static/"]
    if any(full_path.startswith(prefix) for prefix in excluded):
        raise HTTPException(status_code=404, detail="Not found")
    
    return FileResponse(str(FRONTEND_DIR / "index.html"))