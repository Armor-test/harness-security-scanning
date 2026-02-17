"""Background task definitions."""
import io
import yaml
import requests
from PIL import Image
from celery import shared_task


@shared_task(bind=True, max_retries=3)
def process_image(self, image_url, width, height):
    """Download and resize an image."""
    try:
        response = requests.get(image_url, timeout=30)
        response.raise_for_status()
        img = Image.open(io.BytesIO(response.content))
        img = img.resize((width, height))
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        return {'status': 'processed', 'size': len(buffer.getvalue())}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@shared_task
def send_notification(user_id, message):
    """Send a notification to a user via webhook."""
    payload = {'user_id': user_id, 'message': message}
    webhook_url = 'https://hooks.example.com/notify'
    response = requests.post(webhook_url, json=payload, timeout=10)
    return {'status': response.status_code}


@shared_task
def generate_report(config_path):
    """Generate a report from a YAML configuration."""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return {
        'report_name': config.get('name', 'unnamed'),
        'sections': len(config.get('sections', [])),
        'status': 'generated',
    }
