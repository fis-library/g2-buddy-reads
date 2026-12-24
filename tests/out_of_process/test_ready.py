import json
import os
import urllib.request

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


def test_ready_returns_ok_with_database():
    with urllib.request.urlopen(f"{BASE_URL}/api/v1/buddy-reads/ready", timeout=5) as response:
        assert response.status == 200
        assert json.load(response) == {"status": "ok", "database": "ok"}
