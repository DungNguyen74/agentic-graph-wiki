# Policy POL-COMP-03: Data Retention & Idempotency TTL

## Compliance Mandate
`POL-COMP-03` governs regulatory retention periods for financial records and operational caches across NovaPay Core Platform.

## Retention Rules
- **PostgresPrimary (Ledger & Audit Logs)**: All committed `LedgerV2` journal entries, high-value refund approvals from `RiskReviewQueue`, and security audit trails must be retained immutably for **7 years**.
- **IdempotencyStore (Redis)**: Request deduplication keys (`X-Idempotency-Key`) used by `POST /v2/charges` and `POST /v2/refunds` have a fixed TTL of **24 hours**. Under `ADR-015`, `IdempotencyStore` must use `noeviction` memory policy so active keys are never prematurely dropped before 24 hours.
- **Webhook Dead-Letter Archive**: Failed deliveries from `WebhookDispatcher` are retained in `PostgresPrimary` for **30 days**.
