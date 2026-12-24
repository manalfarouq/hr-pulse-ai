import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .core.config import settings
from .database.database import check_connection, init_db
from .routes.routes_auth import router as auth_router
from .routes.routes_jobs import router as jobs_router
from .routes.routes_predict import router as predict_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("hrpulse")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="HR-Pulse API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.CORS_ORIGINS.split(",")],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Une ligne par requête : ni contenu, ni paramètres, ni jeton."""
    start = time.perf_counter()
    response = await call_next(request)
    logger.info(
        "method=%s path=%s status=%s duration_ms=%.0f",
        request.method, request.url.path, response.status_code, (time.perf_counter() - start) * 1000,
    )
    return response


@app.get("/health", tags=["Health"])
def health():
    if check_connection():
        return {"api": "ok", "database": "connected"}
    return JSONResponse({"api": "ok", "database": "unreachable"}, status_code=503)


app.include_router(jobs_router)
app.include_router(predict_router)
app.include_router(auth_router)
