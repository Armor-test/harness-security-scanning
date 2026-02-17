"""Worker service configuration."""
import os

REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
TASK_QUEUE = os.environ.get('TASK_QUEUE', 'default')
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
