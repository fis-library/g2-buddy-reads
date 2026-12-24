from django.test import SimpleTestCase

HEALTH_URL = "/api/v1/buddy-reads/health"


class HealthTests(SimpleTestCase):
    def test_get_returns_ok(self):
        response = self.client.get(HEALTH_URL)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_post_not_allowed(self):
        response = self.client.post(HEALTH_URL)
        self.assertEqual(response.status_code, 405)
