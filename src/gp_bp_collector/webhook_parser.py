"""Parse Genius Data Stream / GP webhook payloads."""

from dataclasses import dataclass
from typing import Any


ANCHOR_EVENTS = frozenset(
    {
        "order.completed",
        "order.created",
        "order.closed",
        "payment.captured",
        "payment.completed",
        "transaction.sale",
        "transaction.captured",
        "sale.completed",
    }
)


@dataclass(frozen=True)
class StreamEvent:
    event_type: str
    resource_id: str
    merchant_id: str
    site_id: str
    timestamp: str
    payload: dict[str, Any]


def _normalize_event_type(raw: str) -> str:
    return raw.strip().lower().replace("_", ".")


def _extract_resource_id(body: dict[str, Any]) -> str:
    for key in (
        "transaction_id",
        "transactionId",
        "order_id",
        "orderId",
        "id",
        "reference",
        "payment_id",
        "paymentId",
    ):
        if body.get(key):
            return str(body[key])
    order = body.get("order") or body.get("Order") or {}
    payment = body.get("payment") or body.get("Payment") or {}
    if isinstance(order, dict):
        for key in ("id", "order_id", "orderId", "number"):
            if order.get(key):
                return str(order[key])
    if isinstance(payment, dict):
        for key in ("id", "transaction_id", "transactionId"):
            if payment.get(key):
                return str(payment[key])
    return "unknown"


def parse_stream_event(body: dict[str, Any]) -> StreamEvent:
    event_raw = (
        body.get("event_type")
        or body.get("eventType")
        or body.get("event")
        or body.get("type")
        or body.get("notification_type")
        or ""
    )
    event_type = _normalize_event_type(str(event_raw))
    if not event_type:
        raise ValueError("missing event type")

    merchant_id = str(
        body.get("merchant_id")
        or body.get("merchantId")
        or body.get("merchant")
        or ""
    )
    site_id = str(body.get("site_id") or body.get("siteId") or body.get("site") or "")
    timestamp = str(
        body.get("timestamp")
        or body.get("created_at")
        or body.get("createdAt")
        or body.get("time")
        or ""
    )
    resource_id = _extract_resource_id(body)

    return StreamEvent(
        event_type=event_type,
        resource_id=resource_id,
        merchant_id=merchant_id,
        site_id=site_id,
        timestamp=timestamp,
        payload=body,
    )


def parse_webhook_body(body: dict[str, Any]) -> list[StreamEvent]:
    if isinstance(body.get("events"), list):
        return [parse_stream_event(item) for item in body["events"] if isinstance(item, dict)]
    return [parse_stream_event(body)]
