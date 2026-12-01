# Policy POL-FRD-02: Mandatory Synchronous Fraud Scoring

## Policy Statement
`POL-FRD-02` is a non-negotiable risk governance policy enforced across all payment flows touching `POST /v2/charges` and `LedgerV2`.

## Requirements
1. Every transaction with `amount_usd > 500` MUST be evaluated synchronously by `FraudEngine` **before** `LedgerV2` commits any ledger debit or credit entry.
2. Any configuration or architectural change that defers fraud scoring to an asynchronous background job for transactions over `$500` is strictly prohibited without Board Risk Committee exemption.
3. If `FraudEngine` exceeds `SYNC_FRAUD_TIMEOUT_MS` (`120ms`), `PaymentGateway` must fail closed rather than auto-approving unverified high-value charges.

## Policy Conflicts
`POL-FRD-02` directly **conflicts with** `ADR-014` (`ASYNC_FRAUD_MODE`), which proposed moving `FraudEngine` scoring off the synchronous path for Enterprise merchants to satisfy `POL-SLA-01`. Until Risk Committee approval or a split-threshold architecture (`amount_usd <= 500` async only) is ratified, `ASYNC_FRAUD_MODE` must remain disabled.
