# API Contract: POST /v2/refunds

## Endpoint Summary
`POST /v2/refunds` is exposed by `PaymentGateway` to issue full or partial refunds against a previously committed `POST /v2/charges` transaction.

## Authentication & Validation
- Requires a valid JWT verified by `AuthTokenService` (`POL-SEC-01`) and a unique `X-Idempotency-Key` stored in `IdempotencyStore`.
- Calls `LedgerV2` to verify original capture balance and create a compensating credit entry.

## Settlement Batch Lock Conflict
When a charge transaction is currently locked inside a `SettlementWorker` 6-hour batch settlement window, `LedgerV2` rejects immediate mutation with `ERR-409-SETTLEMENT-LOCK`. Instead of failing permanently, `PaymentGateway` enqueues the refund payload into `RiskReviewQueue` (via `EventBusKafka`) for post-settlement processing within 15 minutes after the batch completes.

## High-Value Refund Controls
Refunds exceeding `$2,000` automatically trigger manual approval in `RiskReviewQueue` regardless of settlement lock state, and emit an audit entry to `PostgresPrimary` retained under `POL-COMP-03`.
