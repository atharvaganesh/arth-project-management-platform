
import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.routers import auth, projects, tasks, dashboard


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)

logger = logging.getLogger("arth")


# ==================================================
# PROJECT PATH CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

STATIC_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="ARTH Project Management Platform",
    version="1.0.0",
    description=(
        "JWT-secured project and task management "
        "with centralized PBAC."
    ),
    docs_url=None,
)


# ==================================================
# STATIC FILE CONFIGURATION
# ==================================================

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


# ==================================================
# CORS MIDDLEWARE
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# CUSTOM SWAGGER UI WITH ARTH FAVICON
# ==================================================

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html(request: Request):

    root_path = request.scope.get("root_path", "").rstrip("/")

    openapi_url = root_path + app.openapi_url

    oauth2_redirect_url = app.swagger_ui_oauth2_redirect_url

    if oauth2_redirect_url:
        oauth2_redirect_url = root_path + oauth2_redirect_url

    return get_swagger_ui_html(
        openapi_url=openapi_url,
        title="ARTH Project Management Platform - API Docs",
        oauth2_redirect_url=oauth2_redirect_url,
        swagger_favicon_url=f"{root_path}/static/favicon.png",
    )


# ==================================================
# API ROUTERS
# ==================================================

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)


# ==================================================
# REQUEST VALIDATION EXCEPTION HANDLER
# ==================================================

@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Request validation failed",
            "details": exc.errors()
        }
    )


# ==================================================
# DATABASE EXCEPTION HANDLER
# ==================================================

@app.exception_handler(SQLAlchemyError)
async def database_error_handler(
    request: Request,
    exc: SQLAlchemyError
):
    logger.exception("Database operation failed")

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "A database error occurred"
        }
    )


# ==================================================
# GLOBAL EXCEPTION HANDLER
# ==================================================

@app.exception_handler(Exception)
async def unexpected_error_handler(
    request: Request,
    exc: Exception
):
    logger.exception("Unexpected application error")

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "An unexpected server error occurred"
        }
    )


# ==================================================
# HEALTH CHECK API
# ==================================================

@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "ok",
        "application": "ARTH Project Management Platform",
        "version": "1.0.0"
    }
