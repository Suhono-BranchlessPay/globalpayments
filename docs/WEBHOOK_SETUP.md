# Global Payments / Genius POS — webhook setup

## Production (BranchlessPay platform)

```
POST https://branchlesspay.com/api/v1/webhook/globalpayments
Content-Type: application/json
Authorization: Bearer <GP_DATA_STREAM_TOKEN>
```

## Genius Portal (Xenial Data Stream)

1. Genius Portal → **Settings and Tools** → **Data Stream Endpoints**
2. Create endpoint → URL = production webhook above
3. Set **Authorization token** → copy to `GP_DATA_STREAM_TOKEN`
4. Enable: **Orders**, **Payments** (and optional EOD)

Docs: https://resources.xenial.com/product-documentation/en/genius-point-of-sale/enterprise-pos/enterprise-portal/settings-and-tools/data-stream-endpoints.html

## GP API credentials

| Variable | Description |
|----------|-------------|
| `GP_APP_ID` | Application ID from developer.globalpayments.com |
| `GP_APP_KEY` | Application key (never send in webhook; used for access token only) |
| `GP_MERCHANT_ID` | Merchant ID `MER_…` |
| `GP_API_ENVIRONMENT` | `production` or `sandbox` |

Access token: `POST {api_base}/ucp/accesstoken` (see `gp_api_client.py`)

## Local test

```powershell
powershell -File scripts\run_server.ps1
powershell -File scripts\simulate_webhook.ps1
```

Contact: suhono@branchlesspay.com
