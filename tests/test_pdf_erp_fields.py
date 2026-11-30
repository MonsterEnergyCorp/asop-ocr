import sys
import unittest
from pathlib import Path
from unittest import mock

BACKEND_PATH = Path(__file__).resolve().parents[1] / "code" / "backend"
sys.path.insert(0, str(BACKEND_PATH))
from apps.pdf_parser import pdf_parse_handler as pdf
from core.erp_fields import ERP_HEADER_FIELDS, ERP_ITEM_FIELDS


class PdfErpFieldsTests(unittest.TestCase):
    """The SAP Document AI calls are replaced, so this checks the wiring: the successful PDF record gets every v4 field."""

    def _run_flow(self, filtered, document_ready=True):
        hana = {"file_path": "x.pdf", "region": "US", "file_name": "x.pdf", "created_at": "2026-11-30", "sender_email": "s@example.com", "file_type": "application/pdf"}
        with mock.patch.object(pdf, "connect_to_db", return_value=None), \
             mock.patch.object(pdf, "get_auth_token", return_value="t"), \
             mock.patch.object(pdf, "get_clients", return_value="c"), \
             mock.patch.object(pdf, "erp_data_fetch", return_value=hana), \
             mock.patch.object(pdf, "get_schema_id", return_value="s"), \
             mock.patch.object(pdf, "read_file_from_object_store", return_value=b"%PDF"), \
             mock.patch.object(pdf, "upload_document", return_value="job"), \
             mock.patch.object(pdf, "document_status", return_value=document_ready), \
             mock.patch.object(pdf, "parsed_results", return_value=({}, {})), \
             mock.patch.object(pdf, "output_formatter", return_value={}), \
             mock.patch.object(pdf, "output_filtering", return_value=filtered), \
             mock.patch.object(pdf, "update_processed_values", side_effect=lambda payload, *a: payload), \
             mock.patch.object(pdf, "hana_storage_push"), \
             mock.patch.object(pdf, "close_connection"), \
             mock.patch.object(pdf, "push_to_erp"):
            return pdf.pdf_parsing_flow({"file_id": "f1"})

    def test_successful_pdf_record_has_every_v4_field_and_keeps_its_values(self):
        filtered = {"CustPo": "PO-9", "PODate": "2026-06-30", "NavHeadToItem": [{"Material": "M1", "Quantity": "5"}]}

        result = self._run_flow(filtered)

        self.assertTrue(set(ERP_HEADER_FIELDS) | {"NavHeadToItem", "NavHeadtoMeta"} <= set(result))
        self.assertEqual("0000000000", result["AsopNo"])
        self.assertEqual("PO-9", result["CustPo"])
        self.assertEqual("2026-06-30", result["PODate"])
        self.assertEqual("", result["Docnum"])
        item = result["NavHeadToItem"][0]
        self.assertTrue(set(ERP_ITEM_FIELDS) <= set(item))
        self.assertEqual("M1", item["Material"])
        self.assertEqual("", item["UnitPrice"])

    def test_timeout_record_is_unchanged_status_52(self):
        result = self._run_flow({}, document_ready=False)

        self.assertEqual("52", result["Status"])
        self.assertNotIn("NavHeadToItem", result)
        self.assertNotIn("Docnum", result)


if __name__ == "__main__":
    unittest.main()
