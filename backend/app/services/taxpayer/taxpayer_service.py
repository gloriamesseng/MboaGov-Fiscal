from datetime import datetime, timedelta
from models.taxpayer import TaxpayerSnapshot
from core.logging import LoggingService
logger= LoggingService.get_logger(
    file_name="taxpayer_service.log"
)

CACHE_TTL = timedelta(days=7)


class TaxpayerService:

    @staticmethod
    async def verify_taxpayer(db, niu: str):

        record = db.query(TaxpayerSnapshot).filter_by(niu=niu).first()

        if record and record.last_updated_at:
            if datetime.utcnow() - record.last_updated_at < CACHE_TTL:
                return record

        # external_data = await DGIScraper.fetch_taxpayer_info(niu)

        # if not record:
        #     record = TaxpayerSnapshot(**external_data)
        #     db.add(record)
        # else:
        #     for key, value in external_data.items():
        #         setattr(record, key, value)

        # record.last_updated_at = datetime.utcnow()
        db.commit()

        return record