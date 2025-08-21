from __future__ import annotations
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from app.models.schemas import Job, Printer
from app.models.types import Gap, Assignment, ShiftImpact

PLANNING_HORIZON_DAYS = 1  # Reduce to 1 day for more realistic testing

class State:
    def __init__(self):
        self.printers: Dict[str, Printer] = {}

STATE = State()

def build_gaps(printer: Printer, now: datetime) -> List[Gap]:
    jobs = sorted(printer.jobs, key=lambda j: j.startAt)
    gaps: List[Gap] = []
    cursor = now
    for job in jobs:
        if job.startAt > cursor:
            gaps.append(Gap(printerId=printer.id, start=cursor, end=job.startAt))
        if job.endAt > cursor:
            cursor = job.endAt
    gaps.append(Gap(printerId=printer.id, start=cursor, end=cursor + timedelta(days=PLANNING_HORIZON_DAYS)))
    return gaps

def try_fit_all_together(gaps: List[Gap], total_minutes: int, earliest_start: datetime) -> Optional[List[Assignment]]:
    needed = timedelta(minutes=total_minutes)
    for g in gaps:
        start = max(g.start, earliest_start)
        if g.end - start >= needed:
            end = start + needed
            return [Assignment(itemId="ALL", chunkMinutes=total_minutes, printerId=g.printerId, start=start, end=end)]
    return None

def fit_with_splits(gaps: List[Gap], items: List[Tuple[str, int]], earliest_start: datetime) -> Optional[List[Assignment]]:
    ordered = []
    for g in gaps:
        start = max(g.start, earliest_start)
        if g.end > start:
            ordered.append(Gap(printerId=g.printerId, start=start, end=g.end))
    ordered.sort(key=lambda x: (x.start, -(x.end - x.start).total_seconds()))

    remaining = [{"id": iid, "left": mins, "total": mins} for iid, mins in items]
    result: List[Assignment] = []

    for gap in ordered:
        cursor = gap.start
        cap_left = int((gap.end - cursor).total_seconds() // 60)
        for r in remaining:
            if r["left"] <= 0 or cap_left <= 0:
                continue
            use = min(r["left"], cap_left)
            end = cursor + timedelta(minutes=use)
            result.append(Assignment(itemId=r["id"], chunkMinutes=use, printerId=gap.printerId, start=cursor, end=end, splitOf=(r["id"] if use < r["total"] else None)))
            cursor = end
            cap_left -= use
            r["left"] -= use
        if all(r["left"] <= 0 for r in remaining):
            break

    if not all(r["left"] <= 0 for r in remaining):
        return None
    return result

def try_insert_with_shifts(printer: Printer, insert_minutes: int, start_at: datetime) -> Optional[Tuple[List[Assignment], List[ShiftImpact]]]:
    carry = timedelta(minutes=insert_minutes)
    shifts: List[ShiftImpact] = []
    for job in sorted(printer.jobs, key=lambda j: j.startAt):
        if job.endAt <= start_at:
            continue
        new_start = job.startAt + carry
        new_end = job.endAt + carry
        deadline_ok = (job.deadlineAt is None) or (new_end <= job.deadlineAt)
        if not deadline_ok:
            return None
        shifts.append(ShiftImpact(jobId=job.id, oldStart=job.startAt, oldEnd=job.endAt, newStart=new_start, newEnd=new_end, deadlineOk=deadline_ok))
    assignment = Assignment(itemId="ALL", chunkMinutes=insert_minutes, printerId=printer.id, start=start_at, end=start_at + carry)
    return [assignment], shifts
