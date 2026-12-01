---
id: "post_v2_refunds"
name: "POST /v2/refunds"
type: "API"
aliases: []
sources: ["apis/07_api_refund.md", "apis/08_api_merchant_webhooks.md", "architecture/02_payment_gateway.md", "architecture/03_ledger_v2_migration.md", "architecture/04_auth_token_service.md", "incidents/14_adr_014_async_fraud.md", "policies/10_policy_security_auth.md", "policies/13_policy_data_retention.md"]
degree: 7
---

# POST /v2/refunds

> **Entity Type:** `API` | **Connections:** 4 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`POST /v2/refunds` is an API v2 endpoint exposed by [[PaymentGateway]] to process full or partial merchant refunds and automated fraud reversals, requiring RS256 JWT bearer token authentication and request deduplication via [[IdempotencyStore]]. During [[SettlementWorker]] 6-hour batch locks, refunds cannot mutate entries directly and must route through [[RiskReviewQueue]], which can cause [[ERR-409-SETTLEMENT-LOCK]] upon collision.

## Document Notes
- Issues full or partial refunds against a previously committed charge transaction.
- Endpoint for processing refunds that might be called back synchronously by merchant servers.
- API endpoint for processing merchant refunds.
- Refund endpoint that must route refunds through RiskReviewQueue during settlement batch locks.
- API v2 route requiring request authentication via AuthTokenService.
- Endpoint used to trigger automated transaction reversals when fraud is detected.
- API v2 endpoint for refunds requiring RS256 JWT bearer token authentication.
- Endpoint utilizing request deduplication keys from IdempotencyStore.

## Knowledge Graph Relationships

### Outgoing
- **CALLS** -> [[PaymentGateway]] ([page](./paymentgateway.md)): POST /v2/refunds is exposed by PaymentGateway to issue full or partial refunds.
- **DEPENDS_ON** -> [[RiskReviewQueue]] ([page](./riskreviewqueue.md)): While a transaction is under a SettlementWorker batch lock, POST /v2/refunds cannot mutate the entry directly and must route the refund through RiskReviewQueue.
- **AFFECTS** -> [[SettlementWorker]] ([page](./settlementworker.md)): Asynchronous reversals via POST /v2/refunds could collide with SettlementWorker 6-hour batch locks.
- **DEPENDS_ON** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): POST /v2/refunds uses request deduplication keys stored in IdempotencyStore.

### Incoming
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `POST /v2/refunds`: PaymentGateway is the edge orchestration service handling all merchant payment API traffic, including POST /v2/refunds.
- [[ERR-409-SETTLEMENT-LOCK]] ([page](./err_409_settlement_lock.md)) **CAUSED_BY** -> `POST /v2/refunds`: Asynchronous reversals via POST /v2/refunds could collide with SettlementWorker 6-hour batch locks (ERR-409-SETTLEMENT-LOCK).
- [[POL-SEC-01]] ([page](./pol_sec_01.md)) **ENFORCES** -> `POST /v2/refunds`: POL-SEC-01 mandates that all NovaPay API v2 endpoints authenticate callers strictly via asymmetric RS256 JWT bearer tokens.

## Source Documents
- `apis/07_api_refund.md`
- `apis/08_api_merchant_webhooks.md`
- `architecture/02_payment_gateway.md`
- `architecture/03_ledger_v2_migration.md`
- `architecture/04_auth_token_service.md`
- `incidents/14_adr_014_async_fraud.md`
- `policies/10_policy_security_auth.md`
- `policies/13_policy_data_retention.md`
