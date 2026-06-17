import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import test from "node:test";

import {
  formatAmountForDisplay,
  formatCurrency,
  getStatusBadge,
  isAmountPendingEnrichment,
  isGpAnchor,
  isMetadataPendingEnrichment,
  mapBusinessSection,
  mapGpVerifyPage,
  mapTransactionSection,
} from "../src/gpVerifyMapping.ts";

const __dirname = dirname(fileURLToPath(import.meta.url));
const fixturesDir = join(__dirname, "..", "fixtures");

const samplePayment = {
  event_type: "globalpayments_payment_captured",
  reference_id: "TXN-1",
  amount: 42.5,
  currency: "USD",
  voucher_date: "2026-06-16",
  timestamp: "2026-06-16T10:00:00Z",
  tenant_id: "MER_abc",
  metadata: {
    erp: "globalpayments",
    erp_system: "Global Payments (Genius POS)",
    platform: "Genius POS",
    business_name: "Demo Cafe",
    merchant_id: "MER_abc",
    site_id: "SITE-1",
    document_type: "Global Payments Sale",
    status: "CAPTURED",
    gp_event: "payment.captured",
    amount_enriched: true,
  },
};

test("isGpAnchor detects Global Payments records", () => {
  assert.equal(isGpAnchor(samplePayment), true);
  assert.equal(isGpAnchor({ event_type: "xero_invoice_created" }), false);
});

test("business section maps M3 fields", () => {
  const rows = mapBusinessSection(samplePayment);
  assert.equal(rows[0].label, "Merchant");
  assert.equal(rows[0].value, "Demo Cafe");
  assert.equal(rows[1].value, "MER_abc");
  assert.equal(rows[2].value, "Global Payments (Genius POS)");
  assert.equal(rows[3].value, "Genius POS");
  assert.equal(rows[4].value, "SITE-1");
});

test("status badges for GP payment statuses", () => {
  assert.deepEqual(getStatusBadge("CAPTURED"), {
    label: "Captured",
    variant: "paid",
  });
  assert.deepEqual(getStatusBadge("DECLINED"), {
    label: "Declined",
    variant: "unknown",
  });
});

test("mapGpVerifyPage builds full verify output", () => {
  const page = mapGpVerifyPage(samplePayment);
  assert.equal(
    page.transactionRows.find((r) => r.label === "Amount")?.value,
    "$42.50",
  );
  assert.match(page.instructions, /Genius POS/);
  assert.match(page.instructions, /MER_abc/);
});

test("payment shows GP event row", () => {
  const rows = mapTransactionSection(samplePayment);
  assert.equal(
    rows.find((r) => r.label === "GP Event")?.value,
    "payment.captured",
  );
});

test("formatCurrency USD", () => {
  assert.equal(formatCurrency(25, "USD"), "$25.00");
});

test("live TXN-LIVECHK fixture — enriched payment captured", () => {
  const live = JSON.parse(
    readFileSync(join(fixturesDir, "live-gp-payment-captured.json"), "utf8"),
  );
  assert.equal(isGpAnchor(live), true);
  assert.equal(isAmountPendingEnrichment(live), false);
  assert.equal(isMetadataPendingEnrichment(live), false);
  const page = mapGpVerifyPage(live);
  assert.equal(
    page.transactionRows.find((r) => r.label === "Reference")?.value,
    "TXN-LIVECHK",
  );
  assert.equal(
    page.transactionRows.find((r) => r.label === "Amount")?.value,
    "$25.00",
  );
  assert.equal(page.businessRows[1].value, "MER_24b729ee1ce941c1bd27dfca8686ee6c");
  assert.match(page.instructions, /Global Payments Sale/);
});

test("live anchor minimal fixture — metadata pending enrichment", () => {
  const live = JSON.parse(
    readFileSync(join(fixturesDir, "live-anchor-minimal.json"), "utf8"),
  );
  assert.equal(isGpAnchor(live), true);
  assert.equal(isAmountPendingEnrichment(live), false);
  assert.equal(isMetadataPendingEnrichment(live), true);
  assert.equal(formatAmountForDisplay(live), "$25.00");
  const page = mapGpVerifyPage(live);
  assert.match(page.instructions, /metadata is pending enrichment/);
  assert.equal(page.businessRows[0].value, "-");
});
