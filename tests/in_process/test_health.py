HEALTH_URL = "/api/v1/buddy-reads/health"


class TestHealth:
    def test_get_returns_ok(self, client):
        response = client.get(HEALTH_URL)
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_post_not_allowed(self, client):
        response = client.post(HEALTH_URL)
        assert response.status_code == 405
