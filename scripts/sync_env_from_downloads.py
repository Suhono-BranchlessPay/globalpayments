"""Sync .env from Globalpayments/.env.txt and shared BP license."""

from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
ENV_TXT = ROOT.parent / ".env.txt"
CLOVER_ENV = Path(r"C:\Users\Thinkbook\Downloads\Audit Shield\Clover\.env")

KEY_MAP = {
    "APP_ID": "GP_APP_ID",
    "App_KEY": "GP_APP_KEY",
    "Merchant": "GP_MERCHANT_ID",
    "App_Name": "GP_APP_NAME",
}


def parse_kv_file(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        out[key.strip()] = value.strip()
    return out


def main() -> None:
    merged: dict[str, str] = {}
    if ENV_FILE.exists():
        merged.update(parse_kv_file(ENV_FILE))
    merged.update(parse_kv_file(ENV_TXT))
    for src, dest in KEY_MAP.items():
        if src in merged and dest not in merged:
            merged[dest] = merged[src]
    if CLOVER_ENV.exists():
        clover = parse_kv_file(CLOVER_ENV)
        if clover.get("BP_LICENSE_KEY") and not merged.get("BP_LICENSE_KEY"):
            merged["BP_LICENSE_KEY"] = clover["BP_LICENSE_KEY"]
    merged.setdefault("GP_API_ENVIRONMENT", "sandbox")
    merged.setdefault("BP_API_URL", "https://branchlesspay.com/api/v1/anchor")
    merged.setdefault("HOST", "127.0.0.1")
    merged.setdefault("PORT", "8095")
    merged.setdefault("GP_SKIP_SIGNATURE_VERIFY", "1")

    lines = ["# Auto-synced — do not commit\n"]
    order = [
        "BP_LICENSE_KEY",
        "BP_API_URL",
        "GP_APP_ID",
        "GP_APP_KEY",
        "GP_MERCHANT_ID",
        "GP_APP_NAME",
        "GP_API_ENVIRONMENT",
        "GP_DATA_STREAM_TOKEN",
        "GP_WEBHOOK_SECRET",
        "HOST",
        "PORT",
        "GP_SKIP_SIGNATURE_VERIFY",
    ]
    for key in order:
        if key in merged:
            lines.append("%s=%s\n" % (key, merged[key]))
    ENV_FILE.write_text("".join(lines), encoding="utf-8")
    print("Wrote %s (%s keys)" % (ENV_FILE, len(order)))


if __name__ == "__main__":
    main()
