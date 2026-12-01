import sys
import unittest
from pathlib import Path
from unittest import mock

BACKEND_PATH = Path(__file__).resolve().parents[1] / "code" / "backend"
sys.path.insert(0, str(BACKEND_PATH))
from fastapi.testclient import TestClient
from apps.pdf_parser import server as pdf_server


class PdfParseBackgroundTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(pdf_server.create_app())
        self.path = f"/{pdf_server.env}/parse/pdf"

    def test_request_is_accepted_with_202_and_work_runs_in_background(self):
        with mock.patch.object(pdf_server, "pdf_parsing_flow", return_value={}) as flow:
            response = self.client.post(self.path, json={"file_id": "TEST-PDF-BG-1"})
        self.assertEqual(202, response.status_code)
        self.assertEqual("File accepted for processing", response.json()["message"])
        self.assertEqual({"file_id": "TEST-PDF-BG-1"}, response.json()["data"])
        flow.assert_called_once_with({"file_id": "TEST-PDF-BG-1"})

    def test_missing_file_id_is_rejected_and_no_work_starts(self):
        with mock.patch.object(pdf_server, "pdf_parsing_flow") as flow:
            response = self.client.post(self.path, json={"region": "LATAM"})
        self.assertEqual(400, response.status_code)
        flow.assert_not_called()

    def test_background_failure_is_logged_and_does_not_break_the_reply(self):
        with mock.patch.object(pdf_server, "pdf_parsing_flow", side_effect=RuntimeError("SAP down")):
            with self.assertLogs(level="ERROR"):
                response = self.client.post(self.path, json={"file_id": "TEST-PDF-BG-2"})
        self.assertEqual(202, response.status_code)


if __name__ == "__main__":
    unittest.main()
