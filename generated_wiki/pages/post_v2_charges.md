---
id: "post_v2_charges"
name: "POST /v2/charges"
type: "API"
aliases: ["/v2/charges"]
sources: ["apis/06_api_charge.md", "apis/07_api_refund.md", "apis/08_api_merchant_webhooks.md", "apis/09_api_rate_limits.md", "architecture/02_payment_gateway.md", "architecture/04_auth_token_service.md", "incidents/14_adr_014_async_fraud.md", "incidents/15_incident_inc_2025_09.md", "incidents/16_incident_inc_2026_02.md", "policies/10_policy_security_auth.md", "policies/11_policy_fraud_scoring.md", "policies/12_policy_sla_latency.md", "policies/13_policy_data_retention.md"]
degree: 9
---

# POST /v2/charges

> **Entity Type:** `API` | **Connections:** 4 outgoing, 5 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`POST /v2/charges` is an API v2 endpoint exposed by [[PaymentGateway]] to synchronously authorize and capture customer payments, utilizing request deduplication keys from [[IdempotencyStore]]. Governed by [[POL-SEC-01]] for RS256 JWT bearer token authentication and [[POL-FRD-02]] for synchronous fraud checks, this endpoint is invoked by Enterprise tier merchants and handles transactions subject to previous refund issuance.

## Document Notes
- Exposed by PaymentGateway to authorize and capture a customer payment in a single synchronous request.
- Previous transaction endpoint against which refunds are issued.
- Endpoint for creating charges that might be called back synchronously by merchant servers.
- Charge creation endpoint re-queried during INC-2026-02.
- API endpoint for processing merchant charges.
- API v2 route requiring request authentication via AuthTokenService.
- Endpoint for charging merchants which experiences latency during traffic bursts.
- API endpoint where duplicate charges occurred during the incident.
- Status check API endpoint synchronously invoked in a tight loop by the merchant's webhook receiver.
- API v2 endpoint for charges requiring RS256 JWT bearer token authentication.
- Payment endpoint subject to synchronous fraud checks under POL-FRD-02.
- Endpoint invoked by Enterprise tier merchants through PaymentGateway.
- Endpoint utilizing request deduplication keys from IdempotencyStore.

## Knowledge Graph Relationships

### Outgoing
- **CALLS** -> [[PaymentGateway]] ([page](./paymentgateway.md)): POST /v2/charges is exposed by PaymentGateway to authorize and capture a customer payment.
- **DEPENDS_ON** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): X-Idempotency-Key mandatory unique key stored in IdempotencyStore.; POST /v2/charges uses request deduplication keys stored in IdempotencyStore.
- **DEPENDS_ON** -> [[RateLimiterMiddleware]] ([page](./ratelimitermiddleware.md)): Enterprise merchants breach latency ceilings during flash-sale traffic bursts near RateLimiterMiddleware limits.
- **CALLS** -> [[FraudEngine]] ([page](./fraudengine.md)): Synchronous calls to FraudEngine account for 55% of tail latency on POST /v2/charges.

### Incoming
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `POST /v2/charges`: PaymentGateway is the edge orchestration service handling all merchant payment API traffic, including POST /v2/charges.; Enterprise tier merchants invoking POST /v2/charges through PaymentGateway.
- [[INC-2025-09]] ([page](./inc_2025_09.md)) **AFFECTS** -> `POST /v2/charges`: INC-2025-09 resulted in 412 duplicate customer charges across POST /v2/charges.
- [[POL-SEC-01]] ([page](./pol_sec_01.md)) **ENFORCES** -> `POST /v2/charges`: POL-SEC-01 mandates that all NovaPay API v2 endpoints authenticate callers strictly via asymmetric RS256 JWT bearer tokens.
- [[POL-FRD-02]] ([page](./pol_frd_02.md)) **ENFORCES** -> `POST /v2/charges`: POL-FRD-02 is a non-negotiable risk governance policy enforced across all payment flows touching POST /v2/charges and LedgerV2.
- [[POL-SLA-01]] ([page](./pol_sla_01.md)) **ENFORCES** -> `POST /v2/charges`: POL-SLA-01 defines contractual latency targets for Enterprise tier merchants invoking POST /v2/charges through PaymentGateway.

## Source Documents
- `apis/06_api_charge.md`
- `apis/07_api_refund.md`
- `apis/08_api_merchant_webhooks.md`
- `apis/09_api_rate_limits.md`
- `architecture/02_payment_gateway.md`
- `architecture/04_auth_token_service.md`
- `incidents/14_adr_014_async_fraud.md`
- `incidents/15_incident_inc_2025_09.md`
- `incidents/16_incident_inc_2026_02.md`
- `policies/10_policy_security_auth.md`
- `policies/11_policy_fraud_scoring.md`
- `policies/12_policy_sla_latency.md`
- `policies/13_policy_data_retention.md`
