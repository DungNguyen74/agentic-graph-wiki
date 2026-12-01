---
id: "postgresprimary"
name: "PostgresPrimary"
type: "DATA_STORE"
aliases: ["Ledger & Audit Logs"]
sources: ["apis/07_api_refund.md", "architecture/01_system_overview.md", "architecture/03_ledger_v2_migration.md", "architecture/05_webhook_dispatcher.md", "policies/12_policy_sla_latency.md", "policies/13_policy_data_retention.md"]
degree: 3
---

# PostgresPrimary

> **Entity Type:** `DATA_STORE` | **Connections:** 0 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`PostgresPrimary` is a primary ACID relational database used by [[LedgerV2]] for serializable write batches, storing double-entry ledger rows, immutable journal entries, and audit entries for high-value refunds. It also archives dead-lettered webhooks from [[WebhookDispatcher]] for 30 days, with all financial records governed by regulatory retention policies under [[POL-COMP-03]].

## Document Notes
- Primary database retaining audit entries for high-value refunds.
- Primary ACID relational database storing double-entry ledger rows and compliance audit trails.
- Primary database used by LedgerV2 to persist immutable journal entries.
- Primary database used for archiving dead-lettered webhooks for 30 days.
- Primary database used for LedgerV2 writes.
- Stores LedgerV2 journal entries, audit logs, and webhook dead-letter archives.

## Knowledge Graph Relationships

### Outgoing
- *(None)*

### Incoming
- [[LedgerV2]] ([page](./ledgerv2.md)) **DEPENDS_ON** -> `PostgresPrimary`: LedgerV2 is backed by PostgresPrimary.; LedgerV2 persists immutable journal entries into PostgresPrimary using serializable write batches.; LedgerV2 writes to PostgresPrimary push P99 latency.
- [[WebhookDispatcher]] ([page](./webhookdispatcher.md)) **DEPENDS_ON** -> `PostgresPrimary`: Dead-lettered webhooks are archived in PostgresPrimary for 30 days for manual replay.; Failed deliveries from WebhookDispatcher are retained in PostgresPrimary.
- [[POL-COMP-03]] ([page](./pol_comp_03.md)) **ENFORCES** -> `PostgresPrimary`: POL-COMP-03 governs regulatory retention periods for financial records in PostgresPrimary.

## Source Documents
- `apis/07_api_refund.md`
- `architecture/01_system_overview.md`
- `architecture/03_ledger_v2_migration.md`
- `architecture/05_webhook_dispatcher.md`
- `policies/12_policy_sla_latency.md`
- `policies/13_policy_data_retention.md`
