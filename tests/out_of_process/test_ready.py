import os

import requests

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


class TestReady:
    def test_ready_returns_ok_with_database(self):
        response = requests.get(f"{BASE_URL}/api/v1/buddy-reads/ready", timeout=5)
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database": "ok"}