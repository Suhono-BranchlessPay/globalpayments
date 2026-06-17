# Milestone — Global Payments M3 + M4 (Verify Page)

**Platform:** Global Payments · Xenial Genius POS  
**Repo:** https://github.com/Suhono-BranchlessPay/globalpayments  
**Branch:** `dev`  
**Status:** 🔄 M3 scaffold — M4 integration pending

---

## Live anchor (E2E)

| Field | Value |
|-------|-------|
| Anchor ID | `81ddeff3-a994-4fa8-bd37-2f876565b985` |
| Verify URL | https://branchlesspay.com/verify/81ddeff3-a994-4fa8-bd37-2f876565b985 |
| Event | `globalpayments_payment_captured` |
| Reference | `TXN-LIVECHK` |
| Amount | $25.00 USD |

---

## M3 — Field mapping

| Deliverable | Status |
|-------------|--------|
| `display/src/gpVerifyMapping.ts` | ✅ |
| `display/tests/gpVerifyMapping.test.mjs` | ✅ |
| Live fixture `TXN-LIVECHK` | ✅ |
| `docs/M3_FIELD_MAPPING.md` | ✅ |
| CI display tests | ✅ |

---

## M4 — Verify page integration

| Deliverable | Status |
|-------------|--------|
| Wire into Audit Shield `bp_verify_display` | ⏳ |
| BP platform metadata enrichment on verify API | ⏳ |
| PDF evidence fields | ✅ (mapper ready) |
| Production verify UI smoke test | ⏳ |

---

## Run tests

```bash
cd display && npm test
```

Contact: suhono@branchlesspay.com
