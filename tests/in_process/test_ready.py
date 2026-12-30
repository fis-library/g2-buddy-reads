from unittest import mock

from pymongo.errors import ServerSelectionTimeoutError

READY_URL = "/api/v1/buddy-reads/ready"
PING = "buddy_reads.health.connection"


class TestReady:
    def test_returns_ok_when_database_responds(self, client):
        with mock.patch(PING) as connection:
            response = client.get(READY_URL)
        connection.database.command.assert_called_once_with("ping")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database": "ok"}

    def test_returns_503_when_database_is_down(self, client):
        with mock.patch(PING) as connection:
            connection.database.command.side_effect = ServerSelectionTimeoutError("down")
            response = client.get(READY_URL)
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable", "database": "error"}

    def test_post_not_allowed(self, client):
        response = client.post(READY_URL)
        assert response.status_code == 405
