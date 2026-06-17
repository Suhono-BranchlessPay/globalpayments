"""Global Payments GP API client — access token + transaction enrichment (M2)."""

import hashlib
import logging
import time
from typing import Any

import requests

_logger = logging.getLogger(__name__)


class GPApiClient:
    def __init__(
        self,
        app_id: str,
        app_key: str,
        merchant_id: str,
        api_base: str,
    ):
        self.app_id = app_id
        self.app_key = app_key
        self.merchant_id = merchant_id
        self.api_base = api_base.rstrip("/")
        self._token: str | None = None
        self._token_expires_at: float = 0.0

    def _make_secret(self, nonce: str) -> str:
        return hashlib.sha512((nonce + self.app_key).encode("utf-8")).hexdigest()

    def get_access_token(self, force_refresh: bool = False) -> str:
        if (
            not force_refresh
            and self._token
            and time.time() < self._token_expires_at - 60
        ):
            return self._token

        if not self.app_id or not self.app_key:
            raise RuntimeError("GP_APP_ID and GP_APP_KEY are required")

        nonce = str(int(time.time() * 1000))
        payload = {
            "app_id": self.app_id,
            "nonce": nonce,
            "secret": self._make_secret(nonce),
            "grant_type": "client_credentials",
        }
        url = "%s/ucp/accesstoken" % self.api_base
        response = requests.post(
            url,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "X-GP-Version": "2021-03-22",
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        token = data.get("token") or data.get("access_token")
        if not token:
            raise RuntimeError("GP access token missing in response")
        self._token = str(token)
        ttl = int(data.get("seconds_to_expire") or 3600)
        self._token_expires_at = time.time() + ttl
        _logger.info("GP access token refreshed merchant=%s", self.merchant_id)
        return self._token

    def _auth_headers(self) -> dict[str, str]:
        return {
            "Authorization": "Bearer %s" % self.get_access_token(),
            "Content-Type": "application/json",
            "X-GP-Version": "2021-03-22",
        }

    def get_transaction(self, transaction_id: str) -> dict[str, Any]:
        """Fetch transaction details for enrichment when webhook payload is thin."""
        url = "%s/ucp/transactions/%s" % (self.api_base, transaction_id)
        response = requests.get(url, headers=self._auth_headers(), timeout=20)
        if response.status_code == 404:
            return {"id": transaction_id, "status": "NOT_FOUND"}
        response.raise_for_status()
        return response.json()

    def enrich_event(self, event_payload: dict[str, Any], resource_id: str) -> dict[str, Any]:
        """Merge webhook body with GP API transaction when credentials are configured."""
        merged = dict(event_payload)
        if not self.app_id or not self.app_key:
            return merged
        try:
            txn = self.get_transaction(resource_id)
            merged["gp_transaction"] = txn
        except Exception as exc:
            _logger.warning("GP enrich skipped for %s: %s", resource_id, exc)
        return merged
