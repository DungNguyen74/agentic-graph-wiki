---
id: "async_fraud_mode"
name: "ASYNC_FRAUD_MODE"
type: "CONFIG"
aliases: []
sources: ["apis/09_api_rate_limits.md", "architecture/02_payment_gateway.md", "incidents/14_adr_014_async_fraud.md"]
degree: 5
---

# ASYNC_FRAUD_MODE

> **Entity Type:** `CONFIG` | **Connections:** 3 outgoing, 2 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
Introduced via [[ADR-014]] and utilized by [[PaymentGateway]], the **ASYNC_FRAUD_MODE** configuration is a proposed feature flag designed to bypass synchronous FraudEngine scoring for Enterprise merchants to protect [[POL-SLA-01]]. However, production rollout is currently blocked due to a direct conflict with [[POL-FRD-02]].

## Document Notes
- Configuration mode introduced via ADR-014 to protect POL-SLA-01.
- Proposed feature flag bypassing synchronous FraudEngine scoring for Enterprise merchants.
- Feature flag to enable asynchronous fraud evaluation.

## Knowledge Graph Relationships

### Outgoing
- **USES_CONFIG** -> [[ADR-014]] ([page](./adr_014.md)): ASYNC_FRAUD_MODE is a proposed feature flag under ADR-014.
- **ENFORCES** -> [[POL-SLA-01]] ([page](./pol_sla_01.md)): ASYNC_FRAUD_MODE bypasses synchronous FraudEngine scoring for Enterprise merchants to meet POL-SLA-01.
- **CONFLICTS_WITH** -> [[POL-FRD-02]] ([page](./pol_frd_02.md)): ASYNC_FRAUD_MODE is currently blocked from production rollout due to its direct conflict with POL-FRD-02.

### Incoming
- [[ADR-014]] ([page](./adr_014.md)) **USES_CONFIG** -> `ASYNC_FRAUD_MODE`: ADR-014 introduced ASYNC_FRAUD_MODE to protect POL-SLA-01.
- [[PaymentGateway]] ([page](./paymentgateway.md)) **USES_CONFIG** -> `ASYNC_FRAUD_MODE`: Introduce feature flag ASYNC_FRAUD_MODE in PaymentGateway.

## Source Documents
- `apis/09_api_rate_limits.md`
- `architecture/02_payment_gateway.md`
- `incidents/14_adr_014_async_fraud.md`
