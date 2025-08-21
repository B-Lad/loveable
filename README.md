# Emergency Scheduler API

A FastAPI-based scheduling system that handles emergency print jobs by finding optimal printer availability and managing job scheduling conflicts.

## Features

- **Part 1**: Fit emergency projects in available gaps without moving existing jobs
- **Part 2**: Insert emergency projects by shifting future jobs (respecting deadlines)
- **Multi-item support**: Handle projects with multiple items that can be split across printers
- **Preview & Confirm**: Get scheduling options before committing changes

## API Endpoints

### Health Check
```bash
GET /admin/health
```

### Seed Data
```bash
POST /emergency/seed
```
Seed the system with printers and existing jobs.

**Request Body:**
```json
{
  "printers": [
    {
      "id": "P1",
      "name": "Printer 1",
      "jobs": [
        {
          "id": "J1",
          "projectId": "A",
          "printerId": "P1",
          "startAt": "2025-08-21T09:00:00Z",
          "endAt": "2025-08-21T10:00:00Z",
          "deadlineAt": "2025-08-21T11:00:00Z"
        }
      ]
    }
  ]
}
```

### View Schedule
```bash
GET /emergency/schedule
```
Returns current printer schedules.

### Preview Emergency Project
```bash
POST /emergency/preview
```
Get scheduling options for an emergency project.

**Request Body:**
```json
{
  "id": "EMG001",
  "items": [
    {"itemId": "ITEM1", "durationMinutes": 45},
    {"itemId": "ITEM2", "durationMinutes": 30}
  ],
  "earliestStartAt": "2025-08-21T10:30:00Z",
  "deadlineAt": "2025-08-21T16:00:00Z",
  "canSplit": true,
  "allowedPrinterIds": ["P1", "P2"]
}
```

**Response:**
```json
{
  "part1": [
    {
      "assignments": [
        {
          "itemId": "ITEM1",
          "chunkMinutes": 45,
          "printerId": "P1",
          "start": "2025-08-21T10:00:00Z",
          "end": "2025-08-21T10:45:00Z"
        },
        {
          "itemId": "ITEM2",
          "chunkMinutes": 30,
          "printerId": "P1",
          "start": "2025-08-21T10:45:00Z",
          "end": "2025-08-21T11:15:00Z"
        }
      ],
      "requiresShift": false
    }
  ],
  "part2": [
    {
      "printerId": "P2",
      "assignments": [...],
      "shifts": [...],
      "requiresShift": true
    }
  ]
}
```

### Confirm Plan
```bash
POST /emergency/confirm
```
Commit the selected scheduling plan.

**Request Body:**
```json
{
  "projectId": "EMG001",
  "assignments": [...],
  "shifts": [...]
}
```

## Scheduling Logic

### Part 1: Gap Fitting (No Shifts)
1. Build available gaps for each printer from earliest start time
2. Try to fit all items together in a single gap
3. If not possible and splitting is allowed, distribute items across gaps
4. Prioritize by earliest completion time

### Part 2: Job Shifting
1. Find shortest gaps between existing jobs
2. Try to insert emergency project at gap start
3. Shift all subsequent jobs forward by emergency duration
4. Validate that no shifted job exceeds its deadline
5. If deadline violation occurs, try next shortest gap

## Data Models

### Job
- `id`: Unique identifier
- `projectId`: Associated project
- `printerId`: Target printer
- `startAt`: Start time (ISO datetime)
- `endAt`: End time (ISO datetime)
- `deadlineAt`: Optional deadline (ISO datetime)

### Printer
- `id`: Unique identifier
- `name`: Display name
- `jobs`: List of scheduled jobs

### EmergencyProject
- `id`: Project identifier
- `items`: List of items with durations
- `earliestStartAt`: Earliest allowed start time
- `deadlineAt`: Optional project deadline
- `canSplit`: Whether items can be split across printers
- `allowedPrinterIds`: Restricted printer list (optional)

## Example Usage

### 1. Seed the system
```bash
curl -X POST http://localhost:8000/emergency/seed \
  -H "Content-Type: application/json" \
  -d @seed_data.json
```

### 2. Preview emergency project
```bash
curl -X POST http://localhost:8000/emergency/preview \
  -H "Content-Type: application/json" \
  -d @emergency_project.json
```

### 3. Confirm selected plan
```bash
curl -X POST http://localhost:8000/emergency/confirm \
  -H "Content-Type: application/json" \
  -d @selected_plan.json
```

## Running the Server

```bash
# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Architecture

- **FastAPI**: Modern Python web framework
- **Pydantic**: Data validation and serialization
- **In-memory State**: Simple state management (can be extended to database)
- **Modular Design**: Separated concerns for models, scheduling engine, and API routes

## Future Enhancements

- Database persistence (PostgreSQL/Redis)
- Authentication and authorization
- Job priority levels
- Printer maintenance windows
- Setup/changeover time considerations
- Parallel job execution optimization
- Real-time status updates