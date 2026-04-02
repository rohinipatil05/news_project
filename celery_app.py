from celery import Celery

celery = Celery(
    "news_project",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)

celery.conf.beat_schedule = {
    "fetch-news-every-minute": {
        "task": "tasks.fetch_news",
        "schedule": 60.0,
    },
}
celery.conf.timezone = "UTC"
