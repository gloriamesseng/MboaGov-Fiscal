from celery import Celery

celery_app = Celery(
    "mcp_server",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/1",
    include=["tasks.dgi_pipeline", "tasks.taxpayer_ingestion"],
)
# celery_app.autodiscover_tasks(["tasks", "core"])
celery_app.conf.timezone = "UTC"

# celery_app.conf.beat_schedule = {
#     "run-dgi-etl-every-2-weeks": {
#         "task": "tasks.taxpayer_ingestion.run_taxpayer_etl",
#         # "schedule": 60 * 60 * 24 * 14,  
#         "schedule": 60.0,  
#     }
# }

# celery_app.conf.beat_schedule = {
#     "run-hello-every-minute": {
#         "task": "tasks.hello",
#         "schedule": 60.0,  # 👈 toutes les 60 secondes
#     },
# }

celery_app.conf.beat_schedule = {
    "run-dgi-etl-every-2-weeks": {
        "task": "tasks.dgi_pipeline",
        # "schedule": 60 * 60 * 24 * 14,  
        "schedule": 3600.0,  
    }
}
