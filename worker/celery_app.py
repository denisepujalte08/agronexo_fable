from celery import Celery
import config

app = Celery("agronexo", broker=config.CELERY_BROKER_URL)
app.conf.task_acks_late = True
app.conf.worker_prefetch_multiplier = 1
app.conf.task_default_retry_delay = 30
app.autodiscover_tasks(["tasks"])

import tasks  # noqa: E402,F401 — registra las tareas
