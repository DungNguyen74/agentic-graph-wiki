---
id: "ledgerv2"
name: "LedgerV2"
type: "MODULE"
aliases: []
sources: ["apis/06_api_charge.md", "apis/07_api_refund.md", "architecture/01_system_overview.md", "architecture/02_payment_gateway.md", "architecture/03_ledger_v2_migration.md", "incidents/14_adr_014_async_fraud.md", "incidents/15_incident_inc_2025_09.md", "policies/11_policy_fraud_scoring.md", "policies/12_policy_sla_latency.md"]
degree: 11
---

# LedgerV2

> **Entity Type:** `MODULE` | **Connections:** 7 outgoing, 4 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
LedgerV2 is an immutable double-entry ledger module backed by [[PostgresPrimary]] and guarded by [[IdempotencyStore]] that officially replaces [[LegacyLedger]] across v2 payment workflows. It commits debit and credit records after required risk evaluations from [[FraudEngine]] complete, rejecting immediate mutations with [[ERR-409-SETTLEMENT-LOCK]] if a transaction is locked inside a [[SettlementWorker]] batch settlement window.

## Document Notes
- Writes debit records after required risk evaluations complete.
- Verifies original capture balance and handles transaction mutations.
- Double-entry immutable ledger backed by PostgresPrimary and guarded by IdempotencyStore.
- Module called to commit double-entry debit/credit records.
- Official replacement for LegacyLedger across v2 payment workflows that persists immutable journal entries.
- Ledger data store used to record committed transactions.
- V2 ledger service involved in transaction processing.
- Ledger component that commits debits and credits after fraud evaluation.
- Ledger module responsible for writes to PostgresPrimary.

## Knowledge Graph Relationships

### Outgoing
- **CAUSED_BY** -> [[ERR-409-SETTLEMENT-LOCK]] ([page](./err_409_settlement_lock.md)): LedgerV2 rejects immediate mutation with ERR-409-SETTLEMENT-LOCK.
- **REPLACES** -> [[LegacyLedger]] ([page](./legacyledger.md)): LedgerV2 replaces the deprecated LegacyLedger.; LedgerV2 officially replaces LegacyLedger across all v2 payment workflows.
- **DEPENDS_ON** -> [[PostgresPrimary]] ([page](./postgresprimary.md)): LedgerV2 is backed by PostgresPrimary.; LedgerV2 persists immutable journal entries into PostgresPrimary using serializable write batches.; LedgerV2 writes to PostgresPrimary push P99 latency.
- **DEPENDS_ON** -> [[IdempotencyStore]] ([page](./idempotencystore.md)): LedgerV2 is guarded by IdempotencyStore.; Before writing a new journal entry, LedgerV2 verifies the request hash in IdempotencyStore.; Updated LedgerV2 and PaymentGateway to fail closed whenever IdempotencyStore is unavailable.
- **ENFORCES** -> [[ADR-015]] ([page](./adr_015.md)): Under ADR-015 (Fail-Closed Ledger Lock), if IdempotencyStore is unreachable or evicts an active lock key, LedgerV2 immediately aborts the transaction.
- **CALLS** -> [[EventBusKafka]] ([page](./eventbuskafka.md)): LedgerV2 emits ledger.entry.committed events to EventBusKafka.; LedgerV2 publishes ledger.entry.committed to EventBusKafka.
- **DEPENDS_ON** -> [[FraudEngine]] ([page](./fraudengine.md)): Every transaction with amount_usd > 500 MUST be evaluated synchronously by FraudEngine before LedgerV2 commits any ledger debit or credit entry.

### Incoming
- [[FraudEngine]] ([page](./fraudengine.md)) **DEPENDS_ON** -> `LedgerV2`: FraudEngine evaluates before LedgerV2 writes the debit record.
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `LedgerV2`: Calls LedgerV2 to verify original capture balance and create a compensating credit entry.; Once FraudEngine approves the transaction, PaymentGateway calls LedgerV2 to commit the double-entry debit/credit record.; PaymentGateway commits the charge directly to LedgerV2 without waiting for FraudEngine.
- [[SettlementWorker]] ([page](./settlementworker.md)) **AFFECTS** -> `LedgerV2`: When a charge transaction is currently locked inside a SettlementWorker 6-hour batch settlement window, LedgerV2 rejects immediate mutation.
- [[POL-FRD-02]] ([page](./pol_frd_02.md)) **ENFORCES** -> `LedgerV2`: POL-FRD-02 is a non-negotiable risk governance policy enforced across all payment flows touching POST /v2/charges and LedgerV2.

## Source Documents
- `apis/06_api_charge.md`
- `apis/07_api_refund.md`
- `architecture/01_system_overview.md`
- `architecture/02_payment_gateway.md`
- `architecture/03_ledger_v2_migration.md`
- `incidents/14_adr_014_async_fraud.md`
- `incidents/15_incident_inc_2025_09.md`
- `policies/11_policy_fraud_scoring.md`
- `policies/12_policy_sla_latency.md`
