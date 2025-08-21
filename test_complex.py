#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def seed_complex_data():
    print("Seeding complex printer data...")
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
                    "startAt": "2025-08-21T12:00:00Z",
                    "endAt": "2025-08-21T13:00:00Z",
                    "deadlineAt": "2025-08-21T14:30:00Z"
                }
            ]
        },
        {
            "id": "P2",
            "name": "Printer 2",
            "jobs": [
                {
                    "id": "J3",
                    "projectId": "C",
                    "printerId": "P2",
                    "startAt": "2025-08-21T08:00:00Z",
                    "endAt": "2025-08-21T09:30:00Z",
                    "deadlineAt": "2025-08-21T10:30:00Z"
                }
            ]
        }
    ]
    
    try:
        response = requests.post(f"{BASE_URL}/emergency/seed", json=data)
        print(f"Seed: {response.status_code} - {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Seed error: {e}")
        return False

def test_part1_fitting():
    print("\n=== Testing Part 1: Gap Fitting ===")
    
    # Test 1: Single item that fits in gap
    print("\nTest 1: Single item (45 min) in gap between J1 and J2")
    data = {
        "id": "EMG001",
        "items": [{"itemId": "ITEM1", "durationMinutes": 45}],
        "earliestStartAt": "2025-08-21T10:00:00Z",
        "canSplit": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/emergency/preview", json=data)
        print(f"Response: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Part 1 options: {len(result.get('part1', []))}")
            print(f"Part 2 options: {len(result.get('part2', []))}")
            if result.get('part1'):
                for i, option in enumerate(result['part1']):
                    print(f"  Option {i+1}: {option['assignments']}")
    except Exception as e:
        print(f"Preview error: {e}")

def test_part1_splitting():
    print("\n=== Testing Part 1: Item Splitting ===")
    
    # Test 2: Multiple items that need splitting
    print("\nTest 2: Two items (45 + 30 min) that need splitting")
    data = {
        "id": "EMG002",
        "items": [
            {"itemId": "ITEM1", "durationMinutes": 45},
            {"itemId": "ITEM2", "durationMinutes": 30}
        ],
        "earliestStartAt": "2025-08-21T10:00:00Z",
        "canSplit": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/emergency/preview", json=data)
        print(f"Response: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Part 1 options: {len(result.get('part1', []))}")
            if result.get('part1'):
                for i, option in enumerate(result['part1']):
                    print(f"  Option {i+1}: {option['assignments']}")
    except Exception as e:
        print(f"Preview error: {e}")

def test_part2_shifting():
    print("\n=== Testing Part 2: Job Shifting ===")
    
    # Test 3: Emergency that requires shifting (too large for gaps)
    print("\nTest 3: Large emergency (120 min) that requires shifting")
    data = {
        "id": "EMG003",
        "items": [{"itemId": "LARGE_ITEM", "durationMinutes": 120}],
        "earliestStartAt": "2025-08-21T10:00:00Z",
        "canSplit": False
    }
    
    try:
        response = requests.post(f"{BASE_URL}/emergency/preview", json=data)
        print(f"Response: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Part 1 options: {len(result.get('part1', []))}")
            print(f"Part 2 options: {len(result.get('part2', []))}")
            if result.get('part2'):
                for i, option in enumerate(result['part2']):
                    print(f"  Option {i+1}: Printer {option['printerId']}")
                    print(f"    Assignments: {option['assignments']}")
                    print(f"    Shifts: {len(option['shifts'])} jobs will be shifted")
    except Exception as e:
        print(f"Preview error: {e}")

if __name__ == "__main__":
    if seed_complex_data():
        test_part1_fitting()
        test_part1_splitting()
        test_part2_shifting()
    else:
        print("Failed to seed data, skipping tests")