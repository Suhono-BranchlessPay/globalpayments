"""Map Global Payments / Genius POS events to BranchlessPay anchor payload."""

from datetime import datetime, timezone
from typing import Any

EVENT_TYPE_MAP = {
    "order.completed": "globalpayments_order_completed",
    "order.created": "globalpayments_order_created",
    "order.closed": "globalpayments_order_closed",
    "payment.captured": "globalpayments_payment_captured",
    "payment.completed": "globalpayments_payment_captured",
    "transaction.sale": "globalpayments_payment_captured",
    "transaction.captured": "globalpayments_payment_captured",
    "sale.completed": "globalpayments_payment_captured",
}

DOCUMENT_TYPE_MAP = {
    "order.completed": "POS Order",
    "order.created": "POS Order",
    "order.closed": "POS Order",
    "payment.captured": "Global Payments Sale",
    "payment.completed": "Global Payments Sale",
    "transaction.sale": "Global Payments Sale",
    "transaction.captured": "Global Payments Sale",
    "sale.completed": "Global Payments Sale",
}

ERP_DISPLAY_LABEL = "Global Payments (Genius POS)"


def map_event_type(stream_event: str) -> str:
    mapped = EVENT_TYPE_MAP.get(stream_event)
    if not mapped:
        raise ValueError("Unsupported GP event: %s" % stream_event)
    return mapped


def normalize_to_bp_payload(
    stream_event: str,
    document: dict[str, Any],
    *,
    merchant_id: str = "",
    site_id: str = "",
    webhook_timestamp: str = "",
) -> dict[str, Any]:
    event_type = map_event_type(stream_event)
    document_type = DOCUMENT_TYPE_MAP.get(stream_event, "POS Transaction")
    amount, currency = _extract_amount(document)
    reference_id = _extract_reference_id(document, stream_event)
    business = _extract_business_name(document, site_id)
    status = _extract_status(document)
    voucher_date = _extract_voucher_date(document, webhook_timestamp)
    timestamp = _extract_timestamp(document, webhook_timestamp)
    resolved_merchant = merchant_id or str(
        document.get("merchant_id") or document.get("merchantId") or ""
    )

    metadata: dict[str, Any] = {
        "erp": "globalpayments",
        "erp_system": ERP_DISPLAY_LABEL,
        "platform": "Genius POS",
        "parent_company": "Global Payments (Xenial / Heartland)",
        "company_name": business,
        "business_name": business,
        "merchant_id": resolved_merchant,
        "site_id": site_id or str(document.get("site_id") or document.get("siteId") or ""),
        "document_type": document_type,
        "status": status,
        "gp_event": stream_event,
        "voucher_date": voucher_date,
        "create_date": voucher_date,
    }

    gp_txn = document.get("gp_transaction")
    if isinstance(gp_txn, dict) and gp_txn.get("id"):
        metadata["gp_transaction_id"] = str(gp_txn.get("id"))

    payload: dict[str, Any] = {
        "event_type": event_type,
        "reference_id": reference_id,
        "amount": amount,
        "currency": currency,
        "voucher_date": voucher_date,
        "timestamp": timestamp,
        "metadata": metadata,
        "business_name": business,
        "erp_system": ERP_DISPLAY_LABEL,
    }
    if resolved_merchant:
        payload["tenant_id"] = resolved_merchant
    return payload


def _parse_amount(raw: Any) -> float:
    if raw is None:
        return 0.0
    text = str(raw).strip().replace(",", "")
    if not text:
        return 0.0
    return float(text)


def _extract_amount(document: dict[str, Any]) -> tuple[float, str]:
    order = document.get("order") or document.get("Order") or {}
    payment = document.get("payment") or document.get("Payment") or {}
    gp_txn = document.get("gp_transaction") or {}

    for source in (document, order, payment, gp_txn):
        if not isinstance(source, dict):
            continue
        amount = (
            source.get("amount")
            or source.get("total")
            or source.get("total_amount")
            or source.get("gross_sales")
            or source.get("net_sales")
        )
        currency = (
            source.get("currency")
            or source.get("currency_code")
            or source.get("currencyCode")
            or "USD"
        )
        if amount is not None:
            value = _parse_amount(amount)
            if value > 1000 and isinstance(amount, int):
                value = value / 100.0
            return value, str(currency).upper()

    return 0.0, "USD"


def _extract_reference_id(document: dict[str, Any], stream_event: str) -> str:
    order = document.get("order") or {}
    payment = document.get("payment") or {}
    payment_first = stream_event.startswith("payment.") or stream_event.startswith("transaction.")
    sources = (payment, order, document) if payment_first else (order, payment, document)
    for source in sources:
        if not isinstance(source, dict):
            continue
        for key in (
            "reference_id",
            "reference",
            "order_number",
            "orderNumber",
            "transaction_id",
            "transactionId",
            "id",
        ):
            if source.get(key):
                return str(source[key])
    return "GP-%s" % stream_event.replace(".", "-").upper()


def _extract_business_name(document: dict[str, Any], site_id: str) -> str:
    for key in ("merchant_name", "merchantName", "site_name", "siteName", "store_name"):
        if document.get(key):
            return str(document[key])
    if site_id:
        return "Genius Site %s" % site_id
    return "Global Payments Merchant"


def _extract_status(document: dict[str, Any]) -> str:
    for key in ("status", "order_status", "payment_status"):
        if document.get(key):
            return str(document[key]).upper()
    return "COMPLETED"


def _extract_voucher_date(document: dict[str, Any], fallback: str) -> str:
    for key in ("voucher_date", "business_date", "order_date", "created_at", "timestamp"):
        if document.get(key):
            return str(document[key])[:10]
    if fallback:
        return fallback[:10]
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _extract_timestamp(document: dict[str, Any], fallback: str) -> str:
    for key in ("timestamp", "created_at", "createdAt", "time"):
        if document.get(key):
            return str(document[key])
    if fallback:
        return fallback
    return datetime.now(timezone.utc).isoformat()
