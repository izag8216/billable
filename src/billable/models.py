from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Project:
    name: str
    rate: float
    currency: str = "JPY"
    color: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass(frozen=True)
class Session:
    id: Optional[int]
    project: str
    start_time: str
    end_time: Optional[str] = None
    duration_seconds: Optional[int] = None
    note: Optional[str] = None
    earnings: Optional[float] = None
    is_running: bool = False

    @property
    def start_dt(self) -> datetime:
        return datetime.fromisoformat(self.start_time)

    @property
    def end_dt(self) -> Optional[datetime]:
        return datetime.fromisoformat(self.end_time) if self.end_time else None

    @property
    def elapsed_seconds(self) -> int:
        if self.duration_seconds is not None:
            return self.duration_seconds
        if self.is_running:
            delta = datetime.now() - self.start_dt
            return int(delta.total_seconds())
        return 0
