from fastapi import APIRouter, HTTPException
from typing import Dict, List, Optional
from datetime import datetime
from dateutil import parser as dateparser
from app.models.schemas import EmergencyProject, Printer, Job
from app.models.types import Assignment, ShiftImpact
from app.scheduler.engine import STATE, build_gaps, try_fit_all_together, fit_with_splits, try_insert_with_shifts

router = APIRouter()

@router.post("/seed")
def seed(printers: List[Printer]):
    STATE.printers = {p.id: p for p in printers}
    for p in STATE.printers.values():
        p.jobs.sort(key=lambda j: j.startAt)
    return {"printers": len(STATE.printers)}

@router.get("/schedule")
def schedule():
    return list(STATE.printers.values())

@router.post("/preview")
def preview(project: EmergencyProject):
    if project.allowedPrinterIds:
        printers = [STATE.printers[pid] for pid in project.allowedPrinterIds if pid in STATE.printers]
    else:
        printers = list(STATE.printers.values())
    if not printers:
        raise HTTPException(status_code=400, detail="No printers available")

    all_gaps = []
    now = project.earliestStartAt
    for p in printers:
        all_gaps.extend(build_gaps(p, now))

    total = sum(i.durationMinutes for i in project.items)

    together = try_fit_all_together(all_gaps, total, now)
    split: Optional[List[Assignment]] = None
    if not together and project.canSplit:
        split = fit_with_splits(all_gaps, [(i.itemId, i.durationMinutes) for i in project.items], now)

    part1 = []
    if together:
        part1.append({"assignments": together, "requiresShift": False})
    if split:
        part1.append({"assignments": split, "requiresShift": False})

    part2 = []
    if not part1:
        for p in printers:
            gaps = build_gaps(p, now)
            gaps.sort(key=lambda g: (g.end - g.start))  # shortest gap first
            for g in gaps:
                res = try_insert_with_shifts(p, total, max(g.start, now))
                if res:
                    assignments, shifts = res
                    part2.append({"printerId": p.id, "assignments": assignments, "shifts": shifts, "requiresShift": True})
                    break

    return {"part1": part1, "part2": part2}

@router.post("/confirm")
def confirm(plan: Dict):
    # Simplified: create jobs for assignments and apply shifts if any
    # Parse inputs (ISO datetimes) to dataclass-friendly types
    parsed_assignments: List[Assignment] = []
    for a in plan.get("assignments", []):
        start = a.get("start")
        end = a.get("end")
        if isinstance(start, str):
            start = dateparser.isoparse(start)
        if isinstance(end, str):
            end = dateparser.isoparse(end)
        parsed_assignments.append(
            Assignment(
                itemId=a.get("itemId"),
                chunkMinutes=int(a.get("chunkMinutes")),
                printerId=a.get("printerId"),
                start=start,
                end=end,
                splitOf=a.get("splitOf"),
            )
        )

    parsed_shifts: List[ShiftImpact] = []
    for s in plan.get("shifts", []):
        newStart = s.get("newStart")
        newEnd = s.get("newEnd")
        oldStart = s.get("oldStart")
        oldEnd = s.get("oldEnd")
        if isinstance(newStart, str):
            newStart = dateparser.isoparse(newStart)
        if isinstance(newEnd, str):
            newEnd = dateparser.isoparse(newEnd)
        if isinstance(oldStart, str):
            oldStart = dateparser.isoparse(oldStart)
        if isinstance(oldEnd, str):
            oldEnd = dateparser.isoparse(oldEnd)
        parsed_shifts.append(
            ShiftImpact(
                jobId=s.get("jobId"),
                oldStart=oldStart,
                oldEnd=oldEnd,
                newStart=newStart,
                newEnd=newEnd,
                deadlineOk=bool(s.get("deadlineOk", True)),
            )
        )

    # Apply shifts first
    jobs_by_id = {j.id: (p, j) for p in STATE.printers.values() for j in p.jobs}
    for s in parsed_shifts:
        p, j = jobs_by_id.get(s.jobId, (None, None))
        if not j:
            continue
        j.startAt = s.newStart
        j.endAt = s.newEnd

    # Add emergency assignments as jobs
    for a in parsed_assignments:
        printer = STATE.printers.get(a.printerId)
        if not printer:
            raise HTTPException(status_code=400, detail=f"Printer {a.printerId} not found")
        new_job = Job(id=f"EMG-{a.itemId}-{int(a.start.timestamp())}", projectId=plan.get("projectId", "EMG"), printerId=a.printerId, startAt=a.start, endAt=a.end)
        printer.jobs.append(new_job)
        printer.jobs.sort(key=lambda j: j.startAt)

    return {"scheduled": len(parsed_assignments), "shifted": len(parsed_shifts)}
