"""Метрики HTTP-запитів сервісу."""

from collections import Counter
from math import ceil
from threading import Lock


class RequestMetrics:
    """Збирає статистику запитів у пам'яті процесу."""

    def __init__(self) -> None:
        self._lock = Lock()
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: Counter[int] = Counter()
        self.durations: list[float] = []

    def record(self, status: int, duration_ms: float) -> None:
        """Реєструє результат HTTP-запиту."""

        with self._lock:
            self.requests_total += 1
            self.status_codes[status] += 1
            self.durations.append(duration_ms)

            if status >= 500:
                self.errors_total += 1

    def snapshot(self) -> dict:
        """Повертає поточні значення метрик."""

        with self._lock:
            requests_total = self.requests_total
            errors_total = self.errors_total
            status_codes = {str(code): count for code, count in self.status_codes.items()}
            durations = self.durations.copy()

        p95 = 0.0

        if durations:
            durations.sort()
            index = ceil(len(durations) * 0.95) - 1
            p95 = durations[index]

        return {
            "requests_total": requests_total,
            "errors_total": errors_total,
            "status_codes": status_codes,
            "duration_ms_p95": round(p95, 3),
        }


metrics = RequestMetrics()
