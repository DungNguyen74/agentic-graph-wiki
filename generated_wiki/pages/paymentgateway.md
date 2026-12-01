---
id: "paymentgateway"
name: "PaymentGateway"
type: "MODULE"
aliases: []
sources: ["apis/06_api_charge.md", "apis/07_api_refund.md", "apis/09_api_rate_limits.md", "architecture/01_system_overview.md", "architecture/02_payment_gateway.md", "architecture/04_auth_token_service.md", "incidents/14_adr_014_async_fraud.md", "incidents/15_incident_inc_2025_09.md", "policies/11_policy_fraud_scoring.md", "policies/12_policy_sla_latency.md"]
degree: 18
---

# PaymentGateway

> **Entity Type:** `MODULE` | **Connections:** 15 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
[[PaymentGateway]] is an edge orchestration service that handles merchant payment API traffic via [[POST /v2/charges]] and [[POST /v2/refunds]], utilizing [[RateLimiterMiddleware]] and [[AuthTokenService]] for request authentication under POL-SEC-01. It processes charges by committing them directly to [[LedgerV2]] and making synchronous calls to [[FraudEngine]], requiring a unique `X-Idempotency-Key` checked against [[IdempotencyStore]]. Additionally, it routes refund payloads via [[EventBusKafka]] to the RiskReviewQueue while enforcing audit compliance under [[POL-COMP-03]].

## Document Notes
- Exposes the POST /v2/charges endpoint for customer payment processing.
- Exposes the refund API and manages refund payload routing.
- The main payment gateway service containing RateLimiterMiddleware and AuthTokenService.
- Public ingress orchestrator that exposes charge and refund endpoints.
- Edge orchestration service handling merchant payment API traffic.
- Gateway module that consumes the JWKS endpoint and depends on AuthTokenService for request authentication.
- Core gateway module processing charges and committing them to the ledger.
- Payment gateway service that triggered failover behavior during memory pressure.
- Gateway component that must fail closed if FraudEngine exceeds timeout limits.
- Gateway module handling incoming payment charges and making synchronous calls to FraudEngine.

## Knowledge Graph Relationships

### Outgoing
- **CALLS** -> [[AuthTokenService]] ([page](./authtokenservice.md)): Requires a valid JWT verified by AuthTokenService (POL-SEC-01).
- **DEPENDS_ON** -> [[AuthTokenService]] ([page](./authtokenservice.md)): PaymentGateway depends on AuthTokenService for request authentication.
- **DEPENDS_ON** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): Requires a unique X-Idempotency-Key stored in IdempotencyStore.; Updated LedgerV2 and PaymentGateway to fail closed whenever IdempotencyStore is unavailable.
- **CALLS** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): PaymentGateway checks IdempotencyStore using the X-Idempotency-Key header.
- **CALLS** -> [[LedgerV2]] ([page](./ledgerv2.md)): Calls LedgerV2 to verify original capture balance and create a compensating credit entry.; Once FraudEngine approves the transaction, PaymentGateway calls LedgerV2 to commit the double-entry debit/credit record.; PaymentGateway commits the charge directly to LedgerV2 without waiting for FraudEngine.
- **CALLS** -> [[EventBusKafka]] ([page](./eventbuskafka.md)): PaymentGateway enqueues the refund payload into RiskReviewQueue (via EventBusKafka).
- **ENFORCES** -> [[POL-COMP-03]] ([page](./pol_comp_03.md)): Emit an audit entry to PostgresPrimary retained under POL-COMP-03.
- **CALLS** -> [[POST /v2/charges]] ([page](./post_v2_charges.md)): PaymentGateway is the edge orchestration service handling all merchant payment API traffic, including POST /v2/charges.; Enterprise tier merchants invoking POST /v2/charges through PaymentGateway.
- **CALLS** -> [[POST /v2/refunds]] ([page](./post_v2_refunds.md)): PaymentGateway is the edge orchestration service handling all merchant payment API traffic, including POST /v2/refunds.
- **CALLS** -> [[FraudEngine]] ([page](./fraudengine.md)): PaymentGateway calls FraudEngine synchronously with a strict timeout.; Synchronous calls from PaymentGateway to FraudEngine combine to push P99 latency.
- **USES_CONFIG** -> [[SYNC_FRAUD_TIMEOUT_MS]] ([page](./sync_fraud_timeout_ms.md)): PaymentGateway calls FraudEngine synchronously with a strict timeout controlled by SYNC_FRAUD_TIMEOUT_MS.; If FraudEngine exceeds SYNC_FRAUD_TIMEOUT_MS (120ms), PaymentGateway must fail closed.
- **USES_CONFIG** -> [[ASYNC_FRAUD_MODE]] ([page](./async_fraud_mode.md)): Introduce feature flag ASYNC_FRAUD_MODE in PaymentGateway.
- **USES_CONFIG** -> [[ENABLE_LEGACY_FALLBACK]] ([page](./enable_legacy_fallback.md)): PaymentGateway triggered its legacy failover flag ENABLE_LEGACY_FALLBACK=true.
- **CALLS** -> [[LegacyLedger]] ([page](./legacyledger.md)): PaymentGateway routed retries to LegacyLedger, which lacked unique idempotency constraints.
- **AFFECTS** -> [[POL-SLA-01]] ([page](./pol_sla_01.md)): Synchronous calls to FraudEngine combined with LedgerV2 writes push P99 latency, breaching POL-SLA-01.

### Incoming
- [[POST /v2/charges]] ([page](./post_v2_charges.md)) **CALLS** -> `PaymentGateway`: POST /v2/charges is exposed by PaymentGateway to authorize and capture a customer payment.
- [[POST /v2/refunds]] ([page](./post_v2_refunds.md)) **CALLS** -> `PaymentGateway`: POST /v2/refunds is exposed by PaymentGateway to issue full or partial refunds.
- [[RateLimiterMiddleware]] ([page](./ratelimitermiddleware.md)) **DEPENDS_ON** -> `PaymentGateway`: RateLimiterMiddleware runs inside PaymentGateway directly after AuthTokenService.

## Source Documents
- `apis/06_api_charge.md`
- `apis/07_api_refund.md`
- `apis/09_api_rate_limits.md`
- `architecture/01_system_overview.md`
- `architecture/02_payment_gateway.md`
- `architecture/04_auth_token_service.md`
- `incidents/14_adr_014_async_fraud.md`
- `incidents/15_incident_inc_2025_09.md`
- `policies/11_policy_fraud_scoring.md`
- `policies/12_policy_sla_latency.md`
