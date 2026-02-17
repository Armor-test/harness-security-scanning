"""Celery worker for background task processing."""
from celery import Celery
from .config import REDIS_URL, TASK_QUEUE
from .tasks import process_image, send_notification, generate_report

app = Celery('worker', broker=REDIS_URL, backend=REDIS_URL)

app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_default_queue=TASK_QUEUE,
)

app.autodiscover_tasks(['src.tasks'])

if __name__ == '__main__':
    app.start()
