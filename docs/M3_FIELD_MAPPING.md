# M3 — Global Payments verify page field mapping

**Live anchor:** [verify/81ddeff3-a994-4fa8-bd37-2f876565b985](https://branchlesspay.com/verify/81ddeff3-a994-4fa8-bd37-2f876565b985)

**Mapper:** `display/src/gpVerifyMapping.ts` (pattern: `Xero/display/src/xeroVerifyMapping.ts`)

## Business section

| UI label | Source field |
|----------|--------------|
| Merchant | `metadata.business_name` → `metadata.company_name` → `business_name` |
| Merchant ID | `metadata.merchant_id` → `tenant_id` |
| ERP System | constant `Global Payments (Genius POS)` |
| Platform | constant `Genius POS` |
| Site ID | `metadata.site_id` (when present) |

## Transaction section

| UI label | Source field |
|----------|--------------|
| Reference | `metadata.gp_transaction_id` → `reference_id` |
| Document Type | `EVENT_TYPE_LABELS[event_type]` → `metadata.document_type` |
| GP Event | `metadata.gp_event` (when present) |
| Date | `voucher_date` → `metadata.voucher_date` → `metadata.create_date` → `timestamp` |
| Amount | `amount` + `currency` (pending enrichment when amount=0 and not enriched) |
| Status | `metadata.status` (when present) |

## Event types

| BP `event_type` | Label |
|-----------------|-------|
| `globalpayments_payment_captured` | Global Payments Sale |
| `globalpayments_order_completed` | POS Order (Completed) |
| `globalpayments_order_created` | POS Order (Created) |
| `globalpayments_order_closed` | POS Order (Closed) |

## Normalizer metadata (M2 → M3)

Produced by `src/gp_bp_collector/normalizer.py`:

- `metadata.erp` = `"globalpayments"`
- `metadata.erp_system` = `"Global Payments (Genius POS)"`
- `metadata.platform` = `"Genius POS"`
- `metadata.merchant_id`, `metadata.site_id`, `metadata.gp_event`
- `metadata.document_type`, `metadata.status`

## Fixtures

| File | Purpose |
|------|---------|
| `display/fixtures/live-gp-payment-captured.json` | Enriched E2E anchor `TXN-LIVECHK` |
| `display/fixtures/live-anchor-minimal.json` | BP verify API display (metadata empty) |

## M4 integration (next)

Wire into Audit Shield `src/bp_verify_display/`:

1. Copy or import `gpVerifyMapping.ts`
2. Register in `ErpVerifySections.tsx` / `erpDisplay.ts`
3. Deploy verify page renderer on branchlesspay.com
