# BranchlessPay Audit Shield — Global Payments / Genius POS

Immutable audit trail for **Global Payments** (parent: Xenial, Heartland, Genius POS — 55B+ transactions/year).

| Item | Value |
|------|-------|
| Scope | **M1 + M2** webhook collector + GP API enrichment |
| Local webhook | `POST http://127.0.0.1:8095/webhook/globalpayments` |
| Production webhook | `POST https://branchlesspay.com/api/v1/webhook/globalpayments` (pending BP deploy) |
| BP anchor API | `POST https://branchlesspay.com/api/v1/anchor` |
| GitHub | https://github.com/Suhono-BranchlessPay/globalpayments |
| Branch | **`dev`** |

---

## What this does

1. **Genius Data Stream** (Xenial Portal) POSTs order/payment events to our webhook.
2. Collector verifies `Authorization: Bearer` token (or HMAC signature).
3. **M2:** Enriches via **GP API** (`app_id` + `app_key` → access token).
4. Normalizes to BranchlessPay anchor format (`erp: globalpayments`).
5. POSTs to BranchlessPay → verify at `https://branchlesspay.com/verify/[anchor_id]`.

---

## Event mapping (M1 + M2)

| Stream event | BP `event_type` |
|--------------|-----------------|
| `order.completed` | `globalpayments_order_completed` |
| `order.created` | `globalpayments_order_created` |
| `payment.captured` | `globalpayments_payment_captured` |
| `transaction.sale` | `globalpayments_payment_captured` |

---

## Quick start

```powershell
cd Globalpayments\repo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/sync_env_from_downloads.py
# Edit .env — GP_DATA_STREAM_TOKEN when Genius endpoint is configured

$env:PYTHONPATH = "src"
python -m gp_bp_collector.app
```

Health: http://127.0.0.1:8095/health

Simulate:

```powershell
powershell -File scripts\simulate_webhook.ps1
```

---

## Project layout

```
globalpayments/
├── src/gp_bp_collector/     # M1+M2 Flask pipeline
├── scripts/
├── tests/
├── docs/
└── MILESTONE_GLOBALPAYMENTS.md
```

Contact: suhono@branchlesspay.com
