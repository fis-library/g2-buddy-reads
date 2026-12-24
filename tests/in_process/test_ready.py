from unittest import mock

from django.test import SimpleTestCase
from pymongo.errors import ServerSelectionTimeoutError

READY_URL = "/api/v1/buddy-reads/ready"
PING = "buddy_reads.health.connection"


class ReadyTests(SimpleTestCase):
    def test_returns_ok_when_database_responds(self):
        with mock.patch(PING) as connection:
            response = self.client.get(READY_URL)
        connection.database.command.assert_called_once_with("ping")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "database": "ok"})

    def test_returns_503_when_database_is_down(self):
        with mock.patch(PING) as connection:
            connection.database.command.side_effect = ServerSelectionTimeoutError("down")
            response = self.client.get(READY_URL)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable", "database": "error"})

    def test_post_not_allowed(self):
        response = self.client.post(READY_URL)
        self.assertEqual(response.status_code, 405)
