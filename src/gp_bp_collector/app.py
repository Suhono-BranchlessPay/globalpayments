"""Flask webhook receiver — Global Payments / Genius POS M1 + M2."""

import json
import logging
from typing import Any

from flask import Flask, Request, jsonify, request

from .bp_poster import BPPoster
from .config import get_settings
from .gp_api_client import GPApiClient
from .idempotency import AnchorIdempotencyStore
from .normalizer import normalize_to_bp_payload
from .queue_store import FailedQueue
from .signature import verify_webhook
from .webhook_parser import ANCHOR_EVENTS, parse_webhook_body

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
_logger = logging.getLogger(__name__)


def create_app(settings=None) -> Flask:
    settings = settings or get_settings()
    app = Flask(__name__)
    app.config["SETTINGS"] = settings

    @app.get("/health")
    def health():
        return jsonify(
            {
                "ok": True,
                "service": "globalpayments-bp-collector",
                "merchant_id": settings.gp_merchant_id or None,
            }
        ), 200

    @app.get("/webhook/globalpayments")
    @app.post("/webhook/globalpayments")
    @app.get("/webhook/genius")
    @app.post("/webhook/genius")
    def globalpayments_webhook():
        if request.method == "GET":
            return jsonify({"ok": True, "verification": "ping"}), 200
        return _handle_webhook(request, settings)

    return app


def _handle_webhook(req: Request, settings) -> tuple[Any, int]:
    raw_body = req.get_data(cache=True)

    if not verify_webhook(
        raw_body=raw_body,
        headers=req.headers,
        data_stream_token=settings.gp_data_stream_token,
        webhook_secret=settings.gp_webhook_secret,
        skip=settings.skip_signature_verify,
    ):
        _logger.warning("Invalid GP webhook auth")
        return jsonify({"ok": False, "error": "unauthorized"}), 401

    try:
        body = json.loads(raw_body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return jsonify({"ok": False, "error": "invalid json"}), 400

    try:
        events = parse_webhook_body(body)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

    results = []
    for event in events:
        result, status = _process_event(event, settings)
        results.append(result)
        if status >= 400 and len(events) == 1:
            return jsonify(result), status

    return jsonify({"ok": True, "results": results}), 202


def _process_event(event, settings) -> tuple[dict[str, Any], int]:
    _logger.info(
        "Webhook event=%s resource_id=%s merchant=%s site=%s",
        event.event_type,
        event.resource_id,
        event.merchant_id,
        event.site_id,
    )

    if event.event_type not in ANCHOR_EVENTS:
        return {"ok": True, "ignored": event.event_type}, 200

    merchant_id = event.merchant_id or settings.gp_merchant_id
    idempotency = AnchorIdempotencyStore()
    idem_key = AnchorIdempotencyStore.make_key(
        merchant_id or "gp",
        event.event_type,
        event.resource_id,
    )
    cached = idempotency.get(idem_key)
    if cached:
        return cached, 202

    client = GPApiClient(
        app_id=settings.gp_app_id,
        app_key=settings.gp_app_key,
        merchant_id=merchant_id,
        api_base=settings.gp_api_base,
    )
    document = client.enrich_event(event.payload, event.resource_id)

    try:
        bp_payload = normalize_to_bp_payload(
            event.event_type,
            document,
            merchant_id=merchant_id,
            site_id=event.site_id,
            webhook_timestamp=event.timestamp,
        )
    except (TypeError, ValueError) as exc:
        _logger.exception("Normalize failed: %s", exc)
        return {"ok": False, "error": "normalize failed", "detail": str(exc)}, 422

    poster = BPPoster(
        license_key=settings.bp_license_key,
        api_url=settings.bp_api_url,
        queue=FailedQueue(settings.failed_queue_dir),
    )

    try:
        result = poster.post_anchor(bp_payload)
    except Exception as exc:
        _logger.exception("BP post failed: %s", exc)
        return {"ok": False, "error": str(exc)}, 502

    if not result.get("ok"):
        return result, 502

    anchor_id = result.get("anchor_id")
    response = {
        "ok": True,
        "event_type": event.event_type,
        "reference_id": bp_payload["reference_id"],
        "anchor_id": anchor_id,
        "verify_url": "https://branchlesspay.com/verify/%s" % anchor_id if anchor_id else None,
        "status": result.get("status"),
        "idempotent": False,
    }
    idempotency.save(idem_key, {**response, "idempotent": True})
    _logger.info("Pipeline complete verify_url=%s", response.get("verify_url"))
    return response, 202


if __name__ == "__main__":
    cfg = get_settings()
    create_app(cfg).run(host=cfg.host, port=cfg.port, debug=False)
