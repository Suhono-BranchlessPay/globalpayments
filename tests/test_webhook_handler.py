import json
import uuid
from unittest.mock import patch

import pytest

from gp_bp_collector.app import create_app
from gp_bp_collector.config import Settings


def _settings(**overrides):
    base = dict(
        bp_license_key="bp_test_dummy",
        bp_api_url="https://branchlesspay.com/api/v1/anchor",
        gp_app_id="app-id",
        gp_app_key="app-key",
        gp_merchant_id="MER_demo",
        gp_app_name="BP_Audit_Shield_Production",
        gp_api_base="https://apis.sandbox.globalpay.com",
        gp_data_stream_token="stream-token",
        gp_webhook_secret="",
        host="127.0.0.1",
        port=8095,
        skip_signature_verify=True,
        failed_queue_dir="data/failed_queue",
    )
    base.update(overrides)
    return Settings(**base)


SAMPLE_PAYMENT = {
    "event_type": "payment.captured",
    "merchant_id": "MER_demo",
    "site_id": "SITE-001",
    "timestamp": "2026-06-16T12:00:00Z",
    "payment": {
        "id": "TXN-2500",
        "amount": 25.0,
        "currency": "USD",
        "status": "CAPTURED",
    },
    "order": {"order_number": "ORD-001", "total": 25.0},
}


@patch("gp_bp_collector.app.AnchorIdempotencyStore.get", return_value=None)
@patch("gp_bp_collector.app.GPApiClient.enrich_event")
@patch("gp_bp_collector.app.BPPoster.post_anchor")
def test_payment_webhook_anchors(mock_post, mock_enrich, _mock_idem):
    sample = dict(SAMPLE_PAYMENT)
    sample["payment"] = dict(SAMPLE_PAYMENT["payment"])
    sample["payment"]["id"] = "TXN-%s" % uuid.uuid4().hex[:8]
    mock_enrich.return_value = sample
    mock_post.return_value = {
        "ok": True,
        "anchor_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "status": "queued",
    }
    app = create_app(_settings())
    client = app.test_client()
    response = client.post(
        "/webhook/globalpayments",
        data=json.dumps(sample),
        content_type="application/json",
    )
    assert response.status_code == 202
    data = response.get_json()
    assert data["ok"] is True
    assert data["results"][0]["verify_url"].startswith("https://branchlesspay.com/verify/")
    mock_post.assert_called_once()
    payload = mock_post.call_args[0][0]
    assert payload["event_type"] == "globalpayments_payment_captured"
    assert payload["amount"] == 25.0
    assert payload["currency"] == "USD"


def test_health():
    app = create_app(_settings())
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["service"] == "globalpayments-bp-collector"
