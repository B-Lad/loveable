#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_health():
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/admin/health")
        print(f"Health: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Health error: {e}")

def test_seed():
    print("\nTesting seed endpoint...")
    data = [
        {
            "id": "P1",
            "name": "Printer 1",
            "jobs": []
        }
    ]
    try:
        response = requests.post(f"{BASE_URL}/emergency/seed", json=data)
        print(f"Seed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Seed error: {e}")

def test_schedule():
    print("\nTesting schedule endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/emergency/schedule")
        print(f"Schedule: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Schedule error: {e}")

def test_preview():
    print("\nTesting preview endpoint...")
    data = {
        "id": "EMG001",
        "items": [{"itemId": "ITEM1", "durationMinutes": 45}],
        "earliestStartAt": "2025-08-21T10:30:00Z",
        "canSplit": True
    }
    try:
        response = requests.post(f"{BASE_URL}/emergency/preview", json=data)
        print(f"Preview: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Preview error: {e}")

if __name__ == "__main__":
    test_health()
    test_seed()
    test_schedule()
    test_preview()