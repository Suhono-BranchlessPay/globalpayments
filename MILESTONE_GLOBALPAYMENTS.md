# Milestone — Global Payments × BranchlessPay (M1 + M2 + M3)

**Platform:** Global Payments · Xenial Genius POS · Heartland  
**Repo:** https://github.com/Suhono-BranchlessPay/globalpayments  
**Branch:** `dev`  
**Status:** ✅ M1+M2 complete · 🔄 M3 scaffold · M4 pending

---

## M1 — Webhook receiver

| Deliverable | Status |
|-------------|--------|
| `POST /webhook/globalpayments` (+ `/webhook/genius`) | ✅ |
| Genius Data Stream Bearer token auth | ✅ |
| Optional HMAC (`GP_WEBHOOK_SECRET`) | ✅ |
| Parse order/payment stream JSON | ✅ |
| Dev simulate script | ✅ |
| Docs | ✅ |

**Production target:** `https://branchlesspay.com/api/v1/webhook/globalpayments`

**Genius Portal:** Settings and Tools → **Data Stream Endpoints** → URL + auth token

---

## M2 — Normalize + BP anchor

| Deliverable | Status |
|-------------|--------|
| GP API access token (`/ucp/accesstoken`) | ✅ sandbox |
| Transaction enrichment (`/ucp/transactions/{id}`) | ✅ |
| Normalizer + BP poster | ✅ |
| Idempotency + failed queue | ✅ |
| Unit tests (7 pytest) | ✅ |
| Live E2E → BP anchor | ✅ |

**Live anchor:** https://branchlesspay.com/verify/81ddeff3-a994-4fa8-bd37-2f876565b985  
**Reference:** `TXN-LIVECHK` · `globalpayments_payment_captured` · $25 USD

**Env:** `GP_API_ENVIRONMENT=sandbox` (production token returns 403)

---

## M3 — Verify page mapping (scaffold)

| Deliverable | Status |
|-------------|--------|
| `display/src/gpVerifyMapping.ts` | ✅ |
| Tests + live fixtures | ✅ |
| `docs/M3_FIELD_MAPPING.md` | ✅ |
| `MILESTONE_M3_M4.md` | ✅ |

See [MILESTONE_M3_M4.md](./MILESTONE_M3_M4.md) for M4 integration checklist.

---

## Credentials (server — do not commit)

| Env var | Source |
|---------|--------|
| `GP_APP_ID` | Developer portal `APP_ID` |
| `GP_APP_KEY` | Developer portal `App_KEY` |
| `GP_MERCHANT_ID` | `MER_…` |
| `BP_LICENSE_KEY` | BranchlessPay platform |
| `GP_API_ENVIRONMENT` | `sandbox` (default) |

Sync locally: `python scripts/sync_env_from_downloads.py`

---

## Next steps

1. Configure **Genius Data Stream Endpoint** → production webhook URL
2. Set `GP_DATA_STREAM_TOKEN` to match portal auth token
3. BP platform: deploy route `POST /api/v1/webhook/globalpayments`
4. M4: wire `gpVerifyMapping.ts` into Audit Shield `bp_verify_display`
5. BP verify API: persist `metadata` on anchor display enrichment

Contact: suhono@branchlesspay.com
