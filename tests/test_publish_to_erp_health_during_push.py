import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

BACKEND_PATH = Path(__file__).resolve().parents[1] / "code" / "backend"
sys.path.insert(0, str(BACKEND_PATH))
from fastapi.testclient import TestClient
from apps.publish_to_erp import server as erp_server


class HealthCheckWhileErpPushTests(unittest.TestCase):
    def test_health_check_answers_while_an_erp_push_is_running(self):
        # A slow SAP call (seconds in real use). The health check must still answer quickly,
        # or the kubelet liveness probe fails and kills the pod mid-push.
        def slow_push(data):
            time.sleep(3)
            return "Success"

        payload = {"file_id": "TEST-ERP-HEALTH-1"}
        with TestClient(erp_server.create_app()) as client:
            with mock.patch.object(erp_server, "publish_to_erp", side_effect=slow_push):
                push = threading.Thread(target=lambda: client.post(f"/{erp_server.env}/ocr/erp-push", json=payload))
                push.start()
                time.sleep(0.5)
                started = time.monotonic()
                response = client.get("/")
                elapsed = time.monotonic() - started
                push.join()

        self.assertEqual(200, response.status_code)
        self.assertLess(elapsed, 1.0, f"health check took {elapsed:.2f}s while an ERP push was running")


if __name__ == "__main__":
    unittest.main()
