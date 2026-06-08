from contextlib import asynccontextmanager
from fastapi import FastAPI
import logging
import asyncio
from api.routes.mcp_router import router as api_router
from core.config import API_PREFIX, DEBUG, PROJECT_NAME, VERSION
from services.llm_handler import LlamaModelHandler

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    asyncio.create_task(LlamaModelHandler.ensure_model())
    yield


def get_application() -> FastAPI:
    app = FastAPI(
        title=PROJECT_NAME,
        debug=DEBUG,
        version=VERSION,
        lifespan=lifespan,
    )
    app.include_router(api_router, prefix=API_PREFIX)
    return app


app = get_application()