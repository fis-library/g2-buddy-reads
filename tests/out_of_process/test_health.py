import os

import requests

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")

class TestHealth:
    def test_health_returns_ok(self):
        response = requests.get(f"{BASE_URL}/api/v1/buddy-reads/health", timeout = 5)
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}