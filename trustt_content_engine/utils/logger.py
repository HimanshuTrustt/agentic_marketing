from __future__ import annotations
import sys
from datetime import datetime


def log_phase(phase: str, topic: str, audience: str) -> None:
    timestamp = datetime.now().strftime('%H:%M:%S')
    print(f"[{timestamp}] ── {phase} | {topic[:50]} | {audience}", file=sys.stderr)
