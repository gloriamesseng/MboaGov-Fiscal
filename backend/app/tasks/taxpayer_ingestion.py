import asyncio
from celery import shared_task
from db.db import AsyncSessionLocal
from services.taxpayer.taxpayer_etl import TaxpayerETLPipeline
from core.config import TAXPAYER_OUTPUT_DIR
from core.logging import LoggingService
logger= LoggingService.get_logger(
    file_name="taxpayer_ingestion.log"
)

@shared_task
def run_taxpayer_etl():
    async def runner():
        async with AsyncSessionLocal() as session:
            pipeline = TaxpayerETLPipeline(session)
            await pipeline.run(TAXPAYER_OUTPUT_DIR)

    asyncio.run(runner())