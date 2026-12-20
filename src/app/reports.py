"""Звіти за записами та експорт у CSV."""

import csv
import io
from collections import Counter
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = Path("exports")


def _as_row(item: Item) -> list[str]:
    return [
        str(item.id),
        item.title,
        item.status.value,
        item.created_at.isoformat(),
    ]


def build_csv(items: list[Item]) -> str:
    """Формує CSV із заголовками та записами."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)

    writer.writerow(FIELDS)

    for item in items:
        writer.writerow(_as_row(item))

    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    """Повертає кількість записів за статусами."""
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: Literal["items.csv"] = "items.csv") -> Response:
    """Експортує записи у CSV та зберігає локальну копію."""
    content = build_csv(storage.list_all())

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    export_path = EXPORT_DIR / filename

    export_path.write_text(content, encoding="utf-8", newline="")

    return Response(content=content, media_type="text/csv")
