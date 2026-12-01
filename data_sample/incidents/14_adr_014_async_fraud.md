# ADR-014: Asynchronous Fraud Evaluation Mode (PROPOSED — BLOCKED)

## Status
**Status**: Blocked by Risk Compliance (`POL-FRD-02` conflict).

## Context
Enterprise merchants frequently breach the `POL-SLA-01` latency ceiling (`P99 < 250ms`) on `POST /v2/charges` during flash-sale traffic bursts near `RateLimiterMiddleware` limits (`1,000 req/s`). Profiling confirmed that synchronous calls to `FraudEngine` (`SYNC_FRAUD_TIMEOUT_MS=120ms`) account for 55% of tail latency.

## Proposal
Introduce feature flag `ASYNC_FRAUD_MODE` in `PaymentGateway`:
- `PaymentGateway` commits the charge directly to `LedgerV2` without waiting for `FraudEngine`.
- `LedgerV2` publishes `ledger.entry.committed` to `EventBusKafka`, and `FraudEngine` scores the transaction asynchronously, triggering an automated reversal via `POST /v2/refunds` if fraud is detected.

## Conflict & Consequences
- **Direct Conflict**: `ADR-014` **conflicts with** `POL-FRD-02`, which forbids committing transactions over `$500` to `LedgerV2` prior to synchronous `FraudEngine` approval.
- **Secondary Risk**: Asynchronous reversals via `POST /v2/refunds` could collide with `SettlementWorker` 6-hour batch locks (`ERR-409-SETTLEMENT-LOCK`).
- **Next Step**: Revise `ADR-014` to restrict `ASYNC_FRAUD_MODE` strictly to transactions `<= $500` while keeping `> $500` synchronous.
