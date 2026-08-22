import os
import hashlib
import pandas as pd
from datetime import datetime
from typing import Generator
from core.logging import LoggingService
from sqlalchemy.dialects.postgresql import insert
from models.taxpayer import TaxpayerSnapshot
from core.config import TAXPAYER_OUTPUT_DIR
from services.taxpayer.file_metadata import extract_snapshot_month
logger= LoggingService.get_logger(
    file_name="taxpayer_ETL.log"
)
BATCH_SIZE = 1000

class TaxpayerETLPipeline:

    def __init__(self, session, directory: str, batch_size: int = 1000):
        self.session = session
        self.directory = directory
        self.batch_size = batch_size
        
    def scan_files(self) -> Generator[str, None, None]:
        """Scan directory for Excel files"""
        try:
            if not os.path.exists(self.directory):
                logger.warning(f"Directory not found: {self.directory}")
                return
            for root, _, files in os.walk(self.directory):
                for file in files:
                    if file.endswith(".xlsx"):
                        yield os.path.join(root, file)
        except Exception as e:
            logger.exception(f"[ERROR]scan_files:: {str(e)}")
            raise
                    
    def checksum(self, path: str) -> str:
        h = hashlib.sha256()

        with open(path, "rb") as f:
            while chunk := f.read(8192):
                h.update(chunk)

        return h.hexdigest()
    
    def transform(self, df: pd.DataFrame, snapshot_month: datetime.date) -> pd.DataFrame:

        try:
            df.columns = [c.strip().upper() for c in df.columns]
            df = df.rename(columns={
                "RAISON_SOCIALE": "legal_name",
                "NIU": "niu",
                "CENTRE_DE_RATTACHEMENT": "tax_center",
                "ETATNIU": "status",
                "REGION_ADMINISTRATIVE": "region",
                "DEPARTEMENT": "department",
                "TELEPHONE": "phone",
            })

            df["snapshot_month"] = snapshot_month

            EXPECTED_COLUMNS = [
                "niu",
                "legal_name",
                "tax_center",
                "status",
                "region",
                "department",
                "phone",
                "snapshot_month",
            ]
            for col in EXPECTED_COLUMNS:
                if col == "status":
                    df[col] = "UNKNOWN"  
                else:
                    df[col] = None
            df["status"] = df["status"].fillna("UNKNOWN")
            df = df[EXPECTED_COLUMNS]
            df = df.dropna(subset=["niu"])
            logger.info(f"Transformation completed for {len(df)} records ...")
            return df
        except Exception as e:
            logger.exception(f"[ERROR]transform:: {str(e)}")
            raise
    
    async def upsert_batch(self, df: pd.DataFrame) -> None:
        
        try:

            if df.empty:
                return
            from sqlalchemy import text

            result = await self.session.execute(text("SELECT current_database(), inet_server_addr(), inet_server_port()"))
            logger.info(f"Result session info:: {result.all()}")
            records = df.to_dict(orient="records")
            stmt = insert(TaxpayerSnapshot).values(records)
            stmt = stmt.on_conflict_do_update(
                constraint="uq_taxpayer_snapshot",
                set_={
                    "legal_name": stmt.excluded.legal_name,
                    "tax_center": stmt.excluded.tax_center,
                    "status": stmt.excluded.status,
                    "region": stmt.excluded.region,
                    "department": stmt.excluded.department,
                    "phone": stmt.excluded.phone,
                },
            )
            logger.info("upsert done...")
            await self.session.execute(stmt)
        except Exception as e:
            logger.exception(f"[ERROR]upsert_batch:: {str(e)}")
            raise
            
    async def process_file(self, path: str) -> None:

        try:
            file_name = os.path.basename(path)
            logger.info(f"Processing file: {file_name}")

            snapshot_month = extract_snapshot_month(file_name)
            df = pd.read_excel(path, engine="openpyxl")
            df = self.transform(df, snapshot_month)
            for i in range(0, len(df), self.batch_size):
                batch = df.iloc[i:i + self.batch_size]
                await self.upsert_batch(batch)

            await self.session.commit()
            logger.success(f"Completed: {file_name}")
            # os.remove(path)

        except Exception as e:
            await self.session.rollback()
            logger.exception(f"Failed processing {path}: {e}")
        
    async def run_ingestion_pipeline(self) -> None:
        try:

            logger.info("Starting ingestion pipeline")
            for file_path in self.scan_files():
                await self.process_file(file_path)
            logger.success("ETL finished successfully")
            
        except Exception as e:
            logger.exception(f"[ERROR]run_ingestion_pipeline:: {str(e)}")
            raise
        