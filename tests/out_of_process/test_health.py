import json
import os
import urllib.request

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


def test_health_returns_ok():
    with urllib.request.urlopen(f"{BASE_URL}/api/v1/buddy-reads/health", timeout=5) as response:
        assert response.status == 200
        assert json.load(response) == {"status": "ok"}
