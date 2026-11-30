"""
ERP field list for the v4 service, shared by every parser.

The v4 response carries every field in these two tuples, in the same order as the HTML parser
(apps/html_parser/mappings.py). Each parser keeps the keys and values it already produces and
only adds the missing ones: a field the parser filled keeps its value, a field it did not fill
is set to "". So every parser returns the same full shape.
"""

ERP_HEADER_FIELDS = (
    "AsopNo", "Region", "Podoctype", "CustPo", "PODate", "DlvDate", "SalesOrg", "SoldTo", "ShipTo",
    "ShipRegion", "BillRegion", "Docnum", "SalesOrgCc", "Payer", "DocDate", "Vbeln", "TotalEach",
    "TotalCase", "Text", "Status", "SoStatus", "SoldZip", "SoldToName", "SoldToCc", "SoldStreet",
    "SoldRegion", "SoldCity", "ShipZip", "ShipToRegion", "ShipToCountry", "ShipToCc", "ShipStreet",
    "ShippingCond", "ShipName", "Shipinst", "ShipCity", "ShipAddress", "SenderEmail", "SearchTerm",
    "SapAmount", "SalesZip", "SalesStreet", "SalesName", "SalesDocType", "SalesCity", "SalesAddress",
    "Regio", "PayTerm", "OrderReason", "OrderCode", "NewShipToAdd", "ItemCat", "InternalOrder",
    "IncoTerm2", "IncoTerm", "Freight", "ErrorFlag", "DlvLocation", "DlvBlock", "DistChan", "CustPoCc",
    "CustPhone", "CustEmail", "Currency", "CountryTemplate", "CostCentre", "ContactName",
    "ContactAddress", "Consignee", "CommentS", "CarrierInst", "Bsark", "Brand", "BillZip", "BillTo",
    "BillStreet", "BillName", "BillCity", "BillAddress", "Amount", "Agent", "AddField5", "AddField4",
    "AddField3", "AddField2", "AddField1",
)

ERP_ITEM_FIELDS = (
    "AsopNo", "OCRItemno", "Material", "MatDesc", "Quantity", "Uom", "DlvDate", "CustPo",
    "SalesOrg", "SoldTo", "PODate", "MaterialCC", "QuantityCC", "UnitPrice", "ExtPrice", "Plant",
    "ItmCat", "AddField1", "AddField2", "AddField3", "AddField4", "AddField5", "Size1", "Pallet",
    "ShipTo", "SapPriceInd", "SalesDocType", "TemplateInd", "POSTotalCost", "MatTextInd",
    "CustPOSuffix", "POItemNo", "IncoTerm", "IncoTerm2", "ShippingCond",
)


def _fill_blank(record, fields):
    """Set each field to "" when the record has no value for it. Existing values are kept."""
    for field in fields:
        if record.get(field) is None:
            record[field] = ""
    return record


def fill_missing_erp_fields(record):
    """
    Add every v4 header field and line item field the record does not have yet, as "".
    Keys and values the parser already set are left as they are.
    Returns the same record (changed in place).
    """
    _fill_blank(record, ERP_HEADER_FIELDS)
    for item in record.get("NavHeadToItem", []) or []:
        _fill_blank(item, ERP_ITEM_FIELDS)
    return record
