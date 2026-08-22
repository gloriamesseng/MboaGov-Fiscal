from celery import shared_task
from core.logging import LoggingService
from db.db import AsyncSessionLocal
from services.taxpayer.taxpayer_extraction import run_extraction
from services.taxpayer.taxpayer_etl import TaxpayerETLPipeline
import asyncio
from core.config import TAXPAYER_OUTPUT_DIR
logger= LoggingService.get_logger(
    file_name="dgi_pipeline.log"
)
print("test")
@shared_task(name="tasks.dgi_pipeline")
def run_dgi_pipeline():
    """
    Orchestrates full DGI pipeline:
    1. Extract Excel files
    2. Ingest into DB
    """

    logger.info("🚀 Starting DGI full pipeline")
    print("🚀 Starting DGI full pipeline")
    try:
        # STEP 1 - EXTRACTION
        # logger.info("STEP 1 - Extraction started")
        # run_extraction(start_year=2026)

        # STEP 2 - INGESTION
        logger.info("STEP 2 - Ingestion started")
        asyncio.run(_run_ingestion())

        logger.success("✅ DGI pipeline completed successfully")

    except Exception as e:
        logger.exception(f"❌ Pipeline failed: {e}")
        raise
    
async def _run_ingestion():
    """
    Async execution layer
    """

    async with AsyncSessionLocal() as session:
        pipeline = TaxpayerETLPipeline(
            session=session,
            directory=TAXPAYER_OUTPUT_DIR,
            batch_size=1000
        )

        await pipeline.run_ingestion_pipeline()