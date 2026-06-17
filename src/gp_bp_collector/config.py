"""Environment configuration — no hardcoded credentials."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

_PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
load_dotenv(os.path.join(_PROJECT_ROOT, ".env"), override=True)

SANDBOX_API_BASE = "https://apis.sandbox.globalpay.com"
PRODUCTION_API_BASE = "https://apis.globalpay.com"


@dataclass(frozen=True)
class Settings:
    bp_license_key: str
    bp_api_url: str
    gp_app_id: str
    gp_app_key: str
    gp_merchant_id: str
    gp_app_name: str
    gp_api_base: str
    gp_data_stream_token: str
    gp_webhook_secret: str
    host: str
    port: int
    skip_signature_verify: bool
    failed_queue_dir: str


def get_settings() -> Settings:
    root = _PROJECT_ROOT
    env = os.getenv("GP_API_ENVIRONMENT", "production").strip().lower()
    default_base = SANDBOX_API_BASE if env == "sandbox" else PRODUCTION_API_BASE
    api_base = os.getenv("GP_API_BASE", default_base).rstrip("/")

    return Settings(
        bp_license_key=os.getenv("BP_LICENSE_KEY", "").strip(),
        bp_api_url=os.getenv(
            "BP_API_URL", "https://branchlesspay.com/api/v1/anchor"
        ).rstrip("/"),
        gp_app_id=os.getenv("GP_APP_ID", os.getenv("APP_ID", "")).strip(),
        gp_app_key=os.getenv("GP_APP_KEY", os.getenv("App_KEY", "")).strip(),
        gp_merchant_id=os.getenv("GP_MERCHANT_ID", os.getenv("Merchant", "")).strip(),
        gp_app_name=os.getenv("GP_APP_NAME", os.getenv("App_Name", "")).strip(),
        gp_api_base=api_base,
        gp_data_stream_token=os.getenv("GP_DATA_STREAM_TOKEN", "").strip(),
        gp_webhook_secret=os.getenv("GP_WEBHOOK_SECRET", "").strip(),
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8095")),
        skip_signature_verify=os.getenv("GP_SKIP_SIGNATURE_VERIFY", "0").strip()
        in ("1", "true", "yes"),
        failed_queue_dir=os.getenv(
            "FAILED_QUEUE_DIR", os.path.join(root, "data", "failed_queue")
        ),
    )
