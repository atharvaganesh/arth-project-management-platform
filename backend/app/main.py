import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.routers import auth, projects, tasks, dashboard

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("arth")
app = FastAPI(title="ARTH Project Management Platform", version="1.0.0", description="JWT-secured project and task management with centralized PBAC.")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router); app.include_router(projects.router); app.include_router(tasks.router); app.include_router(dashboard.router)

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"success": False, "message": "Request validation failed", "details": exc.errors()})

@app.exception_handler(SQLAlchemyError)
async def database_error_handler(request: Request, exc: SQLAlchemyError):
    logger.exception("Database operation failed")
    return JSONResponse(status_code=500, content={"success": False, "message": "A database error occurred"})

@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    logger.exception("Unexpected application error")
    return JSONResponse(status_code=500, content={"success": False, "message": "An unexpected server error occurred"})

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
