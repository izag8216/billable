from __future__ import annotations

import csv
import io
import json
from datetime import datetime
from typing import Optional

from .models import Session


def sessions_to_csv(sessions: list[Session]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "project", "start_time", "end_time", "duration_seconds", "earnings", "note"])
    for s in sessions:
        writer.writerow([
            s.id,
            s.project,
            s.start_time,
            s.end_time or "",
            s.duration_seconds or 0,
            f"{s.earnings:.2f}" if s.earnings is not None else "0.00",
            s.note or "",
        ])
    return output.getvalue()


def sessions_to_json(sessions: list[Session]) -> str:
    data = []
    for s in sessions:
        data.append({
            "id": s.id,
            "project": s.project,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "duration_seconds": s.duration_seconds,
            "earnings": s.earnings,
            "note": s.note,
        })
    return json.dumps(data, indent=2, ensure_ascii=False)
