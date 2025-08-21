from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

@dataclass
class Interval:
    start: datetime
    end: datetime

@dataclass
class Gap(Interval):
    printerId: str

@dataclass
class Assignment:
    itemId: str
    chunkMinutes: int
    printerId: str
    start: datetime
    end: datetime
    splitOf: Optional[str] = None

@dataclass
class ShiftImpact:
    jobId: str
    oldStart: datetime
    oldEnd: datetime
    newStart: datetime
    newEnd: datetime
    deadlineOk: bool
