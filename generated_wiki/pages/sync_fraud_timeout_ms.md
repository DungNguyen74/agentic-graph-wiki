---
id: "sync_fraud_timeout_ms"
name: "SYNC_FRAUD_TIMEOUT_MS"
type: "CONFIG"
aliases: ["120ms"]
sources: ["architecture/02_payment_gateway.md", "incidents/14_adr_014_async_fraud.md", "policies/11_policy_fraud_scoring.md", "policies/12_policy_sla_latency.md"]
degree: 2
---

# SYNC_FRAUD_TIMEOUT_MS

> **Entity Type:** `CONFIG` | **Connections:** 0 outgoing, 2 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`SYNC_FRAUD_TIMEOUT_MS` is a configuration flag that sets a strict 120ms timeout for synchronous calls made by [[PaymentGateway]] to [[FraudEngine]]. If [[FraudEngine]] exceeds this timeout, [[PaymentGateway]] must fail closed.

## Document Notes
- Configuration flag controlling the strict timeout for FraudEngine calls.
- Configuration setting a 120ms timeout for synchronous fraud checks.
- Timeout configuration set to 120ms for synchronous fraud checks.
- Timeout configuration set to 120ms for synchronous calls to FraudEngine.

## Knowledge Graph Relationships

### Outgoing
- *(None)*

### Incoming
- [[PaymentGateway]] ([page](./paymentgateway.md)) **USES_CONFIG** -> `SYNC_FRAUD_TIMEOUT_MS`: PaymentGateway calls FraudEngine synchronously with a strict timeout controlled by SYNC_FRAUD_TIMEOUT_MS.; If FraudEngine exceeds SYNC_FRAUD_TIMEOUT_MS (120ms), PaymentGateway must fail closed.
- [[FraudEngine]] ([page](./fraudengine.md)) **USES_CONFIG** -> `SYNC_FRAUD_TIMEOUT_MS`: Synchronous calls to FraudEngine use SYNC_FRAUD_TIMEOUT_MS=120ms.; Synchronous calls from PaymentGateway to FraudEngine have timeout SYNC_FRAUD_TIMEOUT_MS=120ms.

## Source Documents
- `architecture/02_payment_gateway.md`
- `incidents/14_adr_014_async_fraud.md`
- `policies/11_policy_fraud_scoring.md`
- `policies/12_policy_sla_latency.md`
