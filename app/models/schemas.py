from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional

class Job(BaseModel):
    id: str
    projectId: str
    printerId: str
    startAt: datetime
    endAt: datetime
    deadlineAt: Optional[datetime] = None

class Printer(BaseModel):
    id: str
    name: str
    jobs: List[Job] = []

class EmergencyItem(BaseModel):
    itemId: str
    durationMinutes: int

class EmergencyProject(BaseModel):
    id: str
    items: List[EmergencyItem]
    earliestStartAt: datetime
    deadlineAt: Optional[datetime] = None
    allowedPrinterIds: Optional[List[str]] = None
    canSplit: bool = True
