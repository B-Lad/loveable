#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_part2_final():
    print("=== Testing Part 2: Final Forced Job Shifting ===")
    
    # Create a scenario where the entire day is filled with no gaps
    print("\nSeeding data with completely filled schedule (no gaps)...")
    data = [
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
                },
                {
                    "id": "J2",
                    "projectId": "B",
                    "printerId": "P1",
                    "startAt": "2025-08-21T10:00:00Z",  # No gap
                    "endAt": "2025-08-21T11:00:00Z",
                    "deadlineAt": "2025-08-21T12:00:00Z"
                },
                {
                    "id": "J3",
                    "projectId": "C",
                    "printerId": "P1",
                    "startAt": "2025-08-21T11:00:00Z",  # No gap
                    "endAt": "2025-08-21T12:00:00Z",
                    "deadlineAt": "2025-08-21T13:00:00Z"
                },
                {
                    "id": "J4",
                    "projectId": "D",
                    "printerId": "P1",
                    "startAt": "2025-08-21T12:00:00Z",  # No gap
                    "endAt": "2025-08-21T13:00:00Z",
                    "deadlineAt": "2025-08-21T14:00:00Z"
                },
                {
                    "id": "J5",
                    "projectId": "E",
                    "printerId": "P1",
                    "startAt": "2025-08-21T13:00:00Z",  # No gap
                    "endAt": "2025-08-21T14:00:00Z",
                    "deadlineAt": "2025-08-21T15:00:00Z"
                },
                {
                    "id": "J6",
                    "projectId": "F",
                    "printerId": "P1",
                    "startAt": "2025-08-21T14:00:00Z",  # No gap
                    "endAt": "2025-08-21T15:00:00Z",
                    "deadlineAt": "2025-08-21T16:00:00Z"
                },
                {
                    "id": "J7",
                    "projectId": "G",
                    "printerId": "P1",
                    "startAt": "2025-08-21T15:00:00Z",  # No gap
                    "endAt": "2025-08-21T16:00:00Z",
                    "deadlineAt": "2025-08-21T17:00:00Z"
                },
                {
                    "id": "J8",
                    "projectId": "H",
                    "printerId": "P1",
                    "startAt": "2025-08-21T16:00:00Z",  # No gap
                    "endAt": "2025-08-21T17:00:00Z",
                    "deadlineAt": "2025-08-21T18:00:00Z"
                },
                {
                    "id": "J9",
                    "projectId": "I",
                    "printerId": "P1",
                    "startAt": "2025-08-21T17:00:00Z",  # No gap
                    "endAt": "2025-08-21T18:00:00Z",
                    "deadlineAt": "2025-08-21T19:00:00Z"
                },
                {
                    "id": "J10",
                    "projectId": "J",
                    "printerId": "P1",
                    "startAt": "2025-08-21T18:00:00Z",  # No gap
                    "endAt": "2025-08-21T19:00:00Z",
                    "deadlineAt": "2025-08-21T20:00:00Z"
                }
            ]
        }
    ]
    
    try:
        response = requests.post(f"{BASE_URL}/emergency/seed", json=data)
        print(f"Seed: {response.status_code} - {response.text}")
        
        if response.status_code == 200:
            # Test emergency that must use Part 2
            print("\nTesting emergency (60 min) that requires shifting...")
            emergency_data = {
                "id": "EMG_FINAL",
                "items": [{"itemId": "FINAL_ITEM", "durationMinutes": 60}],
                "earliestStartAt": "2025-08-21T10:30:00Z",
                "canSplit": False
            }
            
            response = requests.post(f"{BASE_URL}/emergency/preview", json=emergency_data)
            print(f"Preview Response: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Part 1 options: {len(result.get('part1', []))}")
                print(f"Part 2 options: {len(result.get('part2', []))}")
                
                if result.get('part2'):
                    for i, option in enumerate(result['part2']):
                        print(f"\nPart 2 Option {i+1}:")
                        print(f"  Printer: {option['printerId']}")
                        print(f"  Assignments: {option['assignments']}")
                        print(f"  Jobs to shift: {len(option['shifts'])}")
                        for shift in option['shifts']:
                            print(f"    {shift['jobId']}: {shift['oldStart']} -> {shift['newStart']}")
                else:
                    print("No Part 2 options found - this indicates a bug")
                    print("Full response:", json.dumps(result, indent=2))
                    
    except Exception as e:
        print(f"Test error: {e}")

if __name__ == "__main__":
    test_part2_final()