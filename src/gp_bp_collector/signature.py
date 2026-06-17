"""Webhook auth — Genius Data Stream token + optional HMAC."""

import hashlib
import hmac
from typing import Mapping


def get_authorization_header(headers: Mapping[str, str]) -> str | None:
    for key, value in headers.items():
        if key.lower() == "authorization":
            return value
    return None


def get_signature_header(headers: Mapping[str, str]) -> str | None:
    for key, value in headers.items():
        lower = key.lower()
        if lower in ("x-gp-signature", "x-signature", "x-hub-signature-256"):
            return value
    return None


def verify_bearer_token(expected_token: str, auth_header: str | None) -> bool:
    if not expected_token or not auth_header:
        return False
    auth = auth_header.strip()
    if auth.lower().startswith("bearer "):
        token = auth[7:].strip()
    else:
        token = auth
    return hmac.compare_digest(token, expected_token.strip())


def verify_hmac_sha256(
    secret: str,
    raw_body: bytes,
    signature_header: str | None,
) -> bool:
    if not secret or not signature_header:
        return False
    sig = signature_header.strip()
    if sig.startswith("sha256="):
        sig = sig[7:]
    expected = hmac.new(
        secret.encode("utf-8"),
        raw_body,
        digestmod=hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected.lower(), sig.lower())


def verify_webhook(
    *,
    raw_body: bytes,
    headers: Mapping[str, str],
    data_stream_token: str,
    webhook_secret: str,
    skip: bool,
) -> bool:
    if skip:
        return True
    if data_stream_token and verify_bearer_token(
        data_stream_token, get_authorization_header(headers)
    ):
        return True
    if webhook_secret and verify_hmac_sha256(
        webhook_secret, raw_body, get_signature_header(headers)
    ):
        return True
    return False
