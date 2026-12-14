"""Alert kegagalan: selalu ke log/file, opsional ke Discord/Slack webhook."""
import json
import logging
import os
from datetime import datetime

import requests

from src import config

log = logging.getLogger(__name__)


def send_alert(message):
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(config.DATA_DIR / "alerts.log", "a") as f:
        f.write(json.dumps({"at": datetime.now().isoformat(), "message": message}) + "\n")
    log.error(message)
    url = os.getenv("ALERT_WEBHOOK_URL")
    if url:
        try:
            # Discord memakai "content", Slack memakai "text"
            key = "content" if "discord" in url else "text"
            requests.post(url, json={key: message}, timeout=10).raise_for_status()
        except requests.RequestException as e:
            log.warning("Webhook gagal: %s", type(e).__name__)


def on_failure(context):
    ti = context["task_instance"]
    send_alert(f"GAGAL dag={ti.dag_id} task={ti.task_id} run={context['run_id']} "
               f"error={context.get('exception')}")
