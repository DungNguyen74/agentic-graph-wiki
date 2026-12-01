# LedgerV2 Migration & Storage Design

## Replacement of LegacyLedger
`LedgerV2` officially replaces `LegacyLedger` across all v2 payment workflows. `LegacyLedger` suffered from single-table lock contention and lacked native idempotency key constraints, which contributed to duplicate postings during `INC-2025-09`.

## Storage & Consistency
- `LedgerV2` persists immutable journal entries into `PostgresPrimary` using serializable write batches.
- Before writing a new journal entry, `LedgerV2` verifies the request hash in `IdempotencyStore` (Redis).
- Under `ADR-015` (Fail-Closed Ledger Lock), if `IdempotencyStore` is unreachable or evicts an active lock key, `LedgerV2` immediately aborts the transaction with `ERR-503-IDEM-UNAVAILABLE` rather than falling back to `LegacyLedger`.

## Downstream Interactions
- `LedgerV2` emits `ledger.entry.committed` events to `EventBusKafka`.
- `SettlementWorker` consumes committed entries during its 6-hour batch lock window. While a transaction is under a `SettlementWorker` batch lock, `POST /v2/refunds` cannot mutate the entry directly and must route the refund through `RiskReviewQueue`.
