import sys
import unittest
from pathlib import Path

BACKEND_PATH = Path(__file__).resolve().parents[1] / "code" / "backend"
sys.path.insert(0, str(BACKEND_PATH))
from core.erp_fields import ERP_HEADER_FIELDS, ERP_ITEM_FIELDS, fill_missing_erp_fields


class FillMissingErpFieldsTests(unittest.TestCase):
    def test_missing_fields_are_added_blank_and_existing_values_are_kept(self):
        record = {
            "CustPo": "PO-1",
            "Region": "EMEA",
            "ShipTo": "Main street",
            "CustomKey": "kept",
            "NavHeadToItem": [{"Material": "M1", "Quantity": "5", "UnitPrice": "10"}],
        }

        result = fill_missing_erp_fields(record)

        self.assertEqual(set(ERP_HEADER_FIELDS) | {"CustomKey", "NavHeadToItem"}, set(result))
        self.assertEqual("PO-1", result["CustPo"])
        self.assertEqual("EMEA", result["Region"])
        self.assertEqual("Main street", result["ShipTo"])
        self.assertEqual("kept", result["CustomKey"])
        self.assertEqual("", result["Docnum"])
        item = result["NavHeadToItem"][0]
        self.assertEqual(set(ERP_ITEM_FIELDS) | {"Material", "Quantity", "UnitPrice"}, set(item))
        self.assertEqual("M1", item["Material"])
        self.assertEqual("10", item["UnitPrice"])
        self.assertEqual("", item["ShipTo"])

    def test_none_counts_as_missing(self):
        record = {"Docnum": None, "NavHeadToItem": [{"Plant": None}]}

        fill_missing_erp_fields(record)

        self.assertEqual("", record["Docnum"])
        self.assertEqual("", record["NavHeadToItem"][0]["Plant"])

    def test_record_without_items_gets_header_fields_only(self):
        record = fill_missing_erp_fields({"CustPo": "PO-2"})

        self.assertEqual("PO-2", record["CustPo"])
        self.assertNotIn("NavHeadToItem", record)


if __name__ == "__main__":
    unittest.main()
