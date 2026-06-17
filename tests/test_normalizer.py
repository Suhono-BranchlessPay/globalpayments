from gp_bp_collector.normalizer import map_event_type, normalize_to_bp_payload


def test_map_payment_event():
    assert map_event_type("payment.captured") == "globalpayments_payment_captured"


def test_normalize_payment_payload():
    doc = {
        "payment": {"id": "TXN-1", "amount": 25.0, "currency": "USD", "status": "CAPTURED"},
        "order": {"order_number": "ORD-99"},
    }
    payload = normalize_to_bp_payload(
        "payment.captured",
        doc,
        merchant_id="MER_abc",
        site_id="SITE-1",
        webhook_timestamp="2026-06-16T10:00:00Z",
    )
    assert payload["event_type"] == "globalpayments_payment_captured"
    assert payload["amount"] == 25.0
    assert payload["reference_id"] == "TXN-1"
    assert payload["metadata"]["erp"] == "globalpayments"
    assert payload["metadata"]["platform"] == "Genius POS"
