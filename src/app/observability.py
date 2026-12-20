"""Структуроване логування подій сервісу."""

import json
import logging
import sys
from datetime import UTC, datetime


class JsonFormatter(logging.Formatter):
    """Форматування записів журналу у JSON."""

    def format(self, record: logging.LogRecord) -> str:
        data = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
            "request_id": getattr(record, "request_id", None),
        }

        for field in (
            "method",
            "path",
            "status",
            "duration_ms",
            "error",
            "item_id",
            "app_env",
            "app_name",
        ):
            if hasattr(record, field):
                data[field] = getattr(record, field)

        return json.dumps(data, ensure_ascii=False)


logger = logging.getLogger("helpdesk")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
