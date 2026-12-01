# Policy POL-SLA-01: Enterprise Payment Latency SLA

## Objective
`POL-SLA-01` defines contractual latency targets for Enterprise tier merchants invoking `POST /v2/charges` through `PaymentGateway`.

## Targets
- **P50 end-to-end latency**: `< 80ms`
- **P99 end-to-end latency**: `< 250ms`
- **Monthly availability**: `99.95%` excluding scheduled maintenance.

## Latency Bottleneck & Mitigation Proposals
During peak flash sales (> 800 req/s per Enterprise merchant), synchronous calls from `PaymentGateway` to `FraudEngine` (timeout `SYNC_FRAUD_TIMEOUT_MS=120ms`) combined with `LedgerV2` writes to `PostgresPrimary` push P99 latency to `310ms`, breaching `POL-SLA-01`.

To address this breach, the Platform Architecture team authored `ADR-014`, proposing `ASYNC_FRAUD_MODE` to decouple `FraudEngine` from the synchronous charge path. However, `ADR-014` triggered a compliance block because it conflicts with `POL-FRD-02`.
