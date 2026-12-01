import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.config import get_cors_origins
from app.database import Base, engine
from app.routers import sessions

logger = logging.getLogger("uvicorn.error")


class UnhandledErrorMiddleware(BaseHTTPMiddleware):
    """Return JSON for unhandled errors so the UI can show a readable message."""

    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except Exception:
            logger.exception("Unhandled API error")
            return JSONResponse(
                status_code=500,
                content={"detail": "Server error. Check the function logs for details."},
            )


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="PrepAI API", version="1.0.0", lifespan=lifespan)

# Same-origin in production (Vercel serves the UI and /api together); CORS is only
# needed when the UI is served from somewhere else, e.g. a local build on another port.
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(UnhandledErrorMiddleware)

app.include_router(sessions.router)


@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "ok"}
