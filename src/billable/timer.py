from __future__ import annotations

from datetime import datetime
from typing import Optional

from .config import load_config
from .models import Session
from .store import Store


class Timer:
    def __init__(self, store: Optional[Store] = None) -> None:
        self._store = store or Store()

    def start(self, project: str, rate: Optional[float] = None, currency: Optional[str] = None) -> Session:
        config = load_config()
        proj = self._store.get_project(project)
        effective_rate = rate or (proj.rate if proj else config["defaults"]["rate"])
        effective_currency = currency or (proj.currency if proj else config["defaults"]["currency"])

        if not proj:
            self._store.create_project(project, effective_rate, effective_currency)

        return self._store.start_session(project, effective_rate, effective_currency)

    def stop(self, note: Optional[str] = None) -> Optional[Session]:
        return self._store.stop_running(note=note)

    def switch(self, project: str, rate: Optional[float] = None, currency: Optional[str] = None) -> tuple[Optional[Session], Session]:
        stopped = self.stop()
        started = self.start(project, rate, currency)
        return stopped, started

    def status(self) -> Optional[Session]:
        return self._store.get_running()

    def close(self) -> None:
        self._store.close()
