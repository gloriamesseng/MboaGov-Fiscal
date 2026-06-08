from core.celery import celery_app
from core.logging import LoggingService
logger= LoggingService.get_logger(
    file_name="dgi_pipeline.log"
)
@celery_app.task(name="tasks.hello")
def hello():
    print("🔥Celery is working!")
    logger.info("🔥Celery is working!")
    return "OK"