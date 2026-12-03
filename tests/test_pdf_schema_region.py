import sys
import unittest
from pathlib import Path
from unittest import mock

BACKEND_PATH = Path(__file__).resolve().parents[1] / "code" / "backend"
sys.path.insert(0, str(BACKEND_PATH))
from apps.pdf_parser import pdf_parse_handler as handler


class GetSchemaIdTests(unittest.TestCase):
    def setUp(self):
        self.cfg = mock.Mock(
            us_pdf_schema_id="US-ID",
            emea_pdf_schema_id="EMEA-ID",
            latam_pdf_schema_id="LATAM-ID",
        )
        patcher = mock.patch.object(handler, "config", self.cfg)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_existing_regions_unchanged(self):
        self.assertEqual("US-ID", handler.get_schema_id("US"))
        self.assertEqual("EMEA-ID", handler.get_schema_id("EMEA"))
        self.assertEqual("LATAM-ID", handler.get_schema_id("LATAM"))

    def test_apac_and_brazil_use_latam_schema_for_now(self):
        self.assertEqual("LATAM-ID", handler.get_schema_id("APAC"))
        self.assertEqual("LATAM-ID", handler.get_schema_id("BRAZIL"))

    def test_unknown_region_raises_clear_error(self):
        with self.assertRaises(ValueError):
            handler.get_schema_id("APAC ")


if __name__ == "__main__":
    unittest.main()
