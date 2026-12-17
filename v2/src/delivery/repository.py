import json
from dataclasses import asdict
from pathlib import Path

from delivery.models import OrderRecord


class OrderRepository:
    """Handles persistence of processed delivery orders."""

    def __init__(self, file_path: Path | None = None) -> None:
        self._file_path = file_path
        self._orders: list[OrderRecord] = []

    def save(self, record: OrderRecord) -> None:
        """Store order in memory and optionally append to JSONL file."""
        self._orders.append(record)
        if self._file_path is not None:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("a", encoding="utf-8") as file:
                file.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")

    def list_all(self) -> list[OrderRecord]:
        """Return a shallow copy of stored orders."""
        return list(self._orders)
