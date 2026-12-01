---
id: "pol_sla_01"
name: "POL-SLA-01"
type: "POLICY"
aliases: ["Enterprise Payment Latency SLA"]
sources: ["apis/06_api_charge.md", "apis/09_api_rate_limits.md", "architecture/02_payment_gateway.md", "incidents/14_adr_014_async_fraud.md", "policies/11_policy_fraud_scoring.md", "policies/12_policy_sla_latency.md"]
degree: 4
---

# POL-SLA-01

> **Entity Type:** `POLICY` | **Connections:** 1 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
**POL-SLA-01** is a service level agreement policy protected by [[ADR-014]] and targeted by [[ASYNC_FRAUD_MODE]] that defines contractual latency targets for Enterprise tier merchants invoking [[POST /v2/charges]] through [[PaymentGateway]]. It mandates a P99 end-to-end latency ceiling below 250ms.

## Document Notes
- Requires P99 end-to-end latency below 250ms for Enterprise tier merchants.
- Service level agreement policy protected by ADR-014.
- SLA policy targeted by ASYNC_FRAUD_MODE.
- Latency ceiling policy requiring P99 under 250ms.
- SLA policy that ADR-014 attempted to satisfy.
- Defines contractual latency targets for Enterprise tier merchants invoking POST /v2/charges through PaymentGateway.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[POST /v2/charges]] ([page](./post_v2_charges.md)): POL-SLA-01 defines contractual latency targets for Enterprise tier merchants invoking POST /v2/charges through PaymentGateway.

### Incoming
- [[ADR-014]] ([page](./adr_014.md)) **ENFORCES** -> `POL-SLA-01`: ADR-014 motivated ASYNC_FRAUD_MODE to protect POL-SLA-01.
- [[ASYNC_FRAUD_MODE]] ([page](./async_fraud_mode.md)) **ENFORCES** -> `POL-SLA-01`: ASYNC_FRAUD_MODE bypasses synchronous FraudEngine scoring for Enterprise merchants to meet POL-SLA-01.
- [[PaymentGateway]] ([page](./paymentgateway.md)) **AFFECTS** -> `POL-SLA-01`: Synchronous calls to FraudEngine combined with LedgerV2 writes push P99 latency, breaching POL-SLA-01.

## Source Documents
- `apis/06_api_charge.md`
- `apis/09_api_rate_limits.md`
- `architecture/02_payment_gateway.md`
- `incidents/14_adr_014_async_fraud.md`
- `policies/11_policy_fraud_scoring.md`
- `policies/12_policy_sla_latency.md`
