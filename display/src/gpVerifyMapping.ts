/**
 * Global Payments / Genius POS verify-page field mapping for BranchlessPay VerifyPage.tsx.
 */

export type GpStatus =
  | "CAPTURED"
  | "COMPLETED"
  | "APPROVED"
  | "DECLINED"
  | "VOIDED"
  | "REFUNDED"
  | "PENDING"
  | string;

export type StatusBadgeVariant =
  | "unpaid"
  | "paid"
  | "overdue"
  | "draft"
  | "partial"
  | "saved"
  | "sent"
  | "unknown";

export interface GpAnchorMetadata {
  erp?: string;
  erp_system?: string;
  platform?: string;
  parent_company?: string | null;
  company_name?: string | null;
  business_name?: string | null;
  merchant_id?: string | null;
  site_id?: string | null;
  document_type?: string | null;
  status?: GpStatus | null;
  gp_event?: string | null;
  gp_transaction_id?: string | null;
  voucher_date?: string | null;
  create_date?: string | null;
  amount_enriched?: boolean | null;
  metadata_enriched?: boolean | null;
}

export interface GpAnchorRecord {
  event_type?: string;
  reference_id?: string;
  amount?: number;
  currency?: string;
  voucher_date?: string;
  timestamp?: string;
  tenant_id?: string;
  business_name?: string;
  erp_system?: string;
  amount_enriched?: boolean;
  metadata_enriched?: boolean;
  metadata?: GpAnchorMetadata;
}

export interface VerifyRow {
  label: string;
  value: string;
  hidden?: boolean;
}

export interface StatusBadge {
  label: string;
  variant: StatusBadgeVariant;
}

export interface PdfEvidenceFields {
  documentNumber: string;
  clientName: string;
  dueDate: string | null;
  documentType: string;
  amountFormatted: string;
  currency: string;
}

export interface GpVerifyPageData {
  businessRows: VerifyRow[];
  transactionRows: VerifyRow[];
  statusBadge: StatusBadge;
  instructions: string;
  pdfFields: PdfEvidenceFields;
}

export const ERP_DISPLAY_LABEL = "Global Payments (Genius POS)";
export const PLATFORM_LABEL = "Genius POS";

export const EVENT_TYPE_LABELS: Record<string, string> = {
  globalpayments_payment_captured: "Global Payments Sale",
  globalpayments_order_completed: "POS Order (Completed)",
  globalpayments_order_created: "POS Order (Created)",
  globalpayments_order_closed: "POS Order (Closed)",
};

export const STATUS_LABELS: Record<string, string> = {
  CAPTURED: "Captured",
  COMPLETED: "Completed",
  APPROVED: "Approved",
  DECLINED: "Declined",
  VOIDED: "Voided",
  REFUNDED: "Refunded",
  PENDING: "Pending",
};

export const STATUS_BADGE_VARIANTS: Record<string, StatusBadgeVariant> = {
  CAPTURED: "paid",
  COMPLETED: "paid",
  APPROVED: "paid",
  DECLINED: "unknown",
  VOIDED: "unknown",
  REFUNDED: "partial",
  PENDING: "draft",
};

const ORDER_EVENT_TYPES = new Set([
  "globalpayments_order_completed",
  "globalpayments_order_created",
  "globalpayments_order_closed",
]);

const SUPPORTED_CURRENCIES = new Set(["USD", "CAD", "AUD", "NZD", "GBP", "EUR"]);

export function isGpAnchor(anchor: GpAnchorRecord): boolean {
  const erp = anchor.metadata?.erp?.toLowerCase();
  const vendor = (anchor.metadata as { vendor?: string } | undefined)?.vendor?.toLowerCase();
  const eventType = anchor.event_type ?? "";
  return (
    erp === "globalpayments" ||
    vendor === "globalpayments" ||
    eventType.startsWith("globalpayments_")
  );
}

export function displayOrDash(value: string | null | undefined): string {
  if (value === null || value === undefined) {
    return "-";
  }
  const trimmed = String(value).trim();
  return trimmed === "" ? "-" : trimmed;
}

export function formatCurrency(amount: number, currency = "USD"): string {
  const code = (currency || "USD").toUpperCase();
  const safeAmount = Number.isFinite(amount) ? amount : 0;
  const fixed = safeAmount.toFixed(2);

  switch (code) {
    case "USD":
      return `$${fixed}`;
    case "CAD":
      return `CA$${fixed}`;
    case "AUD":
      return `A$${fixed}`;
    case "NZD":
      return `NZ$${fixed}`;
    case "GBP":
      return `£${fixed}`;
    case "EUR":
      return `€${fixed}`;
    default:
      return `${code} ${fixed}`;
  }
}

/** BP webhook anchors may show amount=0 until GP API enrichment runs. */
export function formatAmountForDisplay(anchor: GpAnchorRecord): string {
  const amount = anchor.amount ?? 0;
  const currency = anchor.currency ?? "USD";
  const formatted = formatCurrency(amount, currency);
  const enriched =
    anchor.amount_enriched ?? anchor.metadata?.amount_enriched ?? false;
  if (amount === 0 && !enriched) {
    return `${formatted} (pending enrichment)`;
  }
  return formatted;
}

export function isAmountPendingEnrichment(anchor: GpAnchorRecord): boolean {
  const enriched =
    anchor.amount_enriched ?? anchor.metadata?.amount_enriched ?? false;
  return (anchor.amount ?? 0) === 0 && !enriched;
}

export function isMetadataPendingEnrichment(anchor: GpAnchorRecord): boolean {
  const enriched =
    anchor.metadata_enriched ?? anchor.metadata?.metadata_enriched ?? false;
  const hasErp = Boolean(anchor.metadata?.erp);
  return !hasErp && !enriched;
}

export function formatDisplayDate(value: string | null | undefined): string {
  if (!value) {
    return "-";
  }
  const dateOnly = value.split("T")[0].split(" ")[0];
  const parsed = new Date(`${dateOnly}T00:00:00Z`);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return new Intl.DateTimeFormat("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    timeZone: "UTC",
  }).format(parsed);
}

export function getEventTypeLabel(eventType: string | undefined): string {
  if (!eventType) {
    return ERP_DISPLAY_LABEL;
  }
  return EVENT_TYPE_LABELS[eventType] ?? eventType;
}

export function isOrderEvent(anchor: GpAnchorRecord): boolean {
  return ORDER_EVENT_TYPES.has(anchor.event_type ?? "");
}

export function getStatusBadge(status: GpStatus | null | undefined): StatusBadge {
  const normalized = String(status ?? "UNKNOWN").toUpperCase();
  const label = STATUS_LABELS[normalized] ?? displayOrDash(status ?? undefined);
  const variant = STATUS_BADGE_VARIANTS[normalized] ?? "unknown";
  return { label, variant };
}

export function getBusinessName(anchor: GpAnchorRecord): string {
  const metadata = anchor.metadata ?? {};
  return displayOrDash(
    metadata.business_name ?? metadata.company_name ?? anchor.business_name,
  );
}

export function getMerchantId(anchor: GpAnchorRecord): string {
  const metadata = anchor.metadata ?? {};
  return displayOrDash(
    metadata.merchant_id ?? anchor.tenant_id,
  );
}

export function getSiteId(anchor: GpAnchorRecord): string {
  const metadata = anchor.metadata ?? {};
  return displayOrDash(metadata.site_id);
}

export function getReferenceId(anchor: GpAnchorRecord): string {
  const metadata = anchor.metadata ?? {};
  if (metadata.gp_transaction_id) {
    return displayOrDash(metadata.gp_transaction_id);
  }
  return displayOrDash(anchor.reference_id);
}

export function getTransactionDate(anchor: GpAnchorRecord): string {
  const metadata = anchor.metadata ?? {};
  const raw =
    anchor.voucher_date ??
    metadata.voucher_date ??
    metadata.create_date ??
    anchor.timestamp;
  return formatDisplayDate(raw);
}

export function shouldShowSiteId(anchor: GpAnchorRecord): boolean {
  const siteId = anchor.metadata?.site_id;
  return Boolean(siteId && String(siteId).trim() !== "");
}

export function shouldShowStatus(anchor: GpAnchorRecord): boolean {
  const status = anchor.metadata?.status;
  return Boolean(status && String(status).trim() !== "");
}

export function shouldShowGpEvent(anchor: GpAnchorRecord): boolean {
  const gpEvent = anchor.metadata?.gp_event;
  return Boolean(gpEvent && String(gpEvent).trim() !== "");
}

export function mapBusinessSection(anchor: GpAnchorRecord): VerifyRow[] {
  const rows: VerifyRow[] = [
    { label: "Merchant", value: getBusinessName(anchor) },
    { label: "Merchant ID", value: getMerchantId(anchor) },
    { label: "ERP System", value: ERP_DISPLAY_LABEL },
    { label: "Platform", value: PLATFORM_LABEL },
  ];

  if (shouldShowSiteId(anchor)) {
    rows.push({ label: "Site ID", value: getSiteId(anchor) });
  }

  return rows;
}

export function mapTransactionSection(anchor: GpAnchorRecord): VerifyRow[] {
  const metadata = anchor.metadata ?? {};
  const rows: VerifyRow[] = [
    { label: "Reference", value: getReferenceId(anchor) },
    {
      label: "Document Type",
      value: displayOrDash(
        getEventTypeLabel(anchor.event_type) ?? metadata.document_type ?? undefined,
      ),
    },
  ];

  if (shouldShowGpEvent(anchor)) {
    rows.push({
      label: "GP Event",
      value: displayOrDash(metadata.gp_event ?? undefined),
    });
  }

  rows.push({ label: "Date", value: getTransactionDate(anchor) });
  rows.push({
    label: "Amount",
    value: formatAmountForDisplay(anchor),
  });

  if (shouldShowStatus(anchor)) {
    const badge = getStatusBadge(metadata.status);
    rows.push({ label: "Status", value: badge.label });
  }

  return rows;
}

export function buildVerificationInstructions(anchor: GpAnchorRecord): string {
  const metadata = anchor.metadata ?? {};
  const documentType = metadata.document_type ?? "POS transaction";
  const timestamp = formatDisplayDate(anchor.timestamp ?? anchor.voucher_date);
  const merchantId = getMerchantId(anchor);
  const eventLabel = getEventTypeLabel(anchor.event_type);
  const platform = metadata.platform ?? PLATFORM_LABEL;

  let instructions =
    `This ${eventLabel} (${documentType}) from ${platform} was anchored to the Monad blockchain on ${timestamp}. ` +
    `Original record in Global Payments merchant ${merchantId}. Verify the content hash and transaction hash below.`;

  if (isAmountPendingEnrichment(anchor)) {
    instructions +=
      " Transaction amount is pending Global Payments API enrichment and may show as $0.00 until sync completes.";
  }

  if (isMetadataPendingEnrichment(anchor)) {
    instructions +=
      " Merchant and site metadata is pending enrichment from the GP collector.";
  }

  return instructions;
}

export function buildPdfEvidenceFields(anchor: GpAnchorRecord): PdfEvidenceFields {
  const metadata = anchor.metadata ?? {};
  const currency = (anchor.currency ?? "USD").toUpperCase();
  const safeCurrency = SUPPORTED_CURRENCIES.has(currency) ? currency : "USD";

  return {
    documentNumber: getReferenceId(anchor),
    clientName: getBusinessName(anchor),
    dueDate: null,
    documentType: displayOrDash(
      metadata.document_type ?? getEventTypeLabel(anchor.event_type),
    ),
    amountFormatted: formatAmountForDisplay(anchor),
    currency: safeCurrency,
  };
}

export function mapGpVerifyPage(anchor: GpAnchorRecord): GpVerifyPageData {
  return {
    businessRows: mapBusinessSection(anchor),
    transactionRows: mapTransactionSection(anchor),
    statusBadge: getStatusBadge(anchor.metadata?.status),
    instructions: buildVerificationInstructions(anchor),
    pdfFields: buildPdfEvidenceFields(anchor),
  };
}
