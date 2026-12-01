---
id: "pol_frd_02"
name: "POL-FRD-02"
type: "POLICY"
aliases: ["Policy POL-FRD-02", "Mandatory Synchronous Fraud Scoring"]
sources: ["apis/06_api_charge.md", "architecture/01_system_overview.md", "architecture/02_payment_gateway.md", "incidents/14_adr_014_async_fraud.md", "policies/11_policy_fraud_scoring.md", "policies/12_policy_sla_latency.md"]
degree: 6
---

# POL-FRD-02

> **Entity Type:** `POLICY` | **Connections:** 3 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
POL-FRD-02 is a mandatory risk governance policy enforced by [[FraudEngine]] across all payment flows touching [[POST /v2/charges]] and [[LedgerV2]] that forbids committing transactions over $500 prior to synchronous fraud approval. This compliance policy directly conflicts with [[ADR-014]] and [[ASYNC_FRAUD_MODE]], blocking the latter's production rollout.

## Document Notes
- Mandates synchronous risk evaluation by FraudEngine before LedgerV2 writes debit records for high amounts.
- Fraud evaluation policy enforced by FraudEngine.
- Fraud policy that directly conflicts with ASYNC_FRAUD_MODE.
- Policy forbidding committing transactions over $500 prior to synchronous fraud approval.
- Mandatory risk governance policy requiring synchronous fraud scoring for transactions exceeding $500.
- Fraud compliance policy that conflicts with ADR-014.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[POST /v2/charges]] ([page](./post_v2_charges.md)): POL-FRD-02 is a non-negotiable risk governance policy enforced across all payment flows touching POST /v2/charges and LedgerV2.
- **ENFORCES** -> [[LedgerV2]] ([page](./ledgerv2.md)): POL-FRD-02 is a non-negotiable risk governance policy enforced across all payment flows touching POST /v2/charges and LedgerV2.
- **CONFLICTS_WITH** -> [[ADR-014]] ([page](./adr_014.md)): POL-FRD-02 directly conflicts with ADR-014 (ASYNC_FRAUD_MODE).

### Incoming
- [[FraudEngine]] ([page](./fraudengine.md)) **ENFORCES** -> `POL-FRD-02`: Transactions must complete synchronous risk evaluation by FraudEngine as mandated by POL-FRD-02.; FraudEngine evaluates thresholds under POL-FRD-02.
- [[ASYNC_FRAUD_MODE]] ([page](./async_fraud_mode.md)) **CONFLICTS_WITH** -> `POL-FRD-02`: ASYNC_FRAUD_MODE is currently blocked from production rollout due to its direct conflict with POL-FRD-02.
- [[ADR-014]] ([page](./adr_014.md)) **CONFLICTS_WITH** -> `POL-FRD-02`: ADR-014 conflicts with POL-FRD-02, which forbids committing transactions over $500 to LedgerV2 prior to synchronous FraudEngine approval.; ADR-014 triggered a compliance block because it conflicts with POL-FRD-02.

## Source Documents
- `apis/06_api_charge.md`
- `architecture/01_system_overview.md`
- `architecture/02_payment_gateway.md`
- `incidents/14_adr_014_async_fraud.md`
- `policies/11_policy_fraud_scoring.md`
- `policies/12_policy_sla_latency.md`
