---
id: "fraudengine"
name: "FraudEngine"
type: "MODULE"
aliases: []
sources: ["apis/06_api_charge.md", "apis/09_api_rate_limits.md", "architecture/01_system_overview.md", "architecture/02_payment_gateway.md", "incidents/14_adr_014_async_fraud.md", "policies/11_policy_fraud_scoring.md", "policies/12_policy_sla_latency.md"]
degree: 6
---

# FraudEngine

> **Entity Type:** `MODULE` | **Connections:** 3 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
FraudEngine is a real-time, synchronous risk evaluation service called by [[PaymentGateway]] and [[POST /v2/charges]] to assess transaction velocity, device fingerprints, and amount thresholds. As mandated by [[POL-FRD-02]], transactions exceeding specified amounts (such as `amount_usd > 500`) must complete this evaluation before [[LedgerV2]] commits ledger entries. Synchronous calls use a strict timeout configured by [[SYNC_FRAUD_TIMEOUT_MS]]=120ms, which contributes to elevated P99 tail latency for enterprise merchants operating near 1000 req/s.

## Document Notes
- Performs synchronous risk evaluation for transactions exceeding specified amounts.
- Engine experiencing elevated tail latency for enterprise merchants operating near 1000 req/s.
- Real-time risk scoring engine evaluating velocity, device fingerprints, and transaction amount thresholds.
- Engine called synchronously for fraud detection during charge requests.
- Engine responsible for evaluating transaction fraud risks.
- Fraud evaluation service that performs synchronous scoring on transactions.
- Fraud detection engine called synchronously during payment processing.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[POL-FRD-02]] ([page](./pol_frd_02.md)): Transactions must complete synchronous risk evaluation by FraudEngine as mandated by POL-FRD-02.; FraudEngine evaluates thresholds under POL-FRD-02.
- **DEPENDS_ON** -> [[LedgerV2]] ([page](./ledgerv2.md)): FraudEngine evaluates before LedgerV2 writes the debit record.
- **USES_CONFIG** -> [[SYNC_FRAUD_TIMEOUT_MS]] ([page](./sync_fraud_timeout_ms.md)): Synchronous calls to FraudEngine use SYNC_FRAUD_TIMEOUT_MS=120ms.; Synchronous calls from PaymentGateway to FraudEngine have timeout SYNC_FRAUD_TIMEOUT_MS=120ms.

### Incoming
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `FraudEngine`: PaymentGateway calls FraudEngine synchronously with a strict timeout.; Synchronous calls from PaymentGateway to FraudEngine combine to push P99 latency.
- [[POST /v2/charges]] ([page](./post_v2_charges.md)) **CALLS** -> `FraudEngine`: Synchronous calls to FraudEngine account for 55% of tail latency on POST /v2/charges.
- [[LedgerV2]] ([page](./ledgerv2.md)) **DEPENDS_ON** -> `FraudEngine`: Every transaction with amount_usd > 500 MUST be evaluated synchronously by FraudEngine before LedgerV2 commits any ledger debit or credit entry.

## Source Documents
- `apis/06_api_charge.md`
- `apis/09_api_rate_limits.md`
- `architecture/01_system_overview.md`
- `architecture/02_payment_gateway.md`
- `incidents/14_adr_014_async_fraud.md`
- `policies/11_policy_fraud_scoring.md`
- `policies/12_policy_sla_latency.md`
