---
id: "legacyledger"
name: "LegacyLedger"
type: "MODULE"
aliases: []
sources: ["architecture/01_system_overview.md", "architecture/03_ledger_v2_migration.md", "incidents/15_incident_inc_2025_09.md"]
degree: 4
---

# LegacyLedger

> **Entity Type:** `MODULE` | **Connections:** 1 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
LegacyLedger is a deprecated legacy ledger module that suffered from single-table lock contention and a lack of native idempotency constraints, causing duplicate postings during [[INC-2025-09]] when retries were routed from [[PaymentGateway]]. It has been officially decommissioned and replaced across all v2 payment workflows by [[LedgerV2]] per [[ADR-015]], which permanently disabled `ENABLE_LEGACY_FALLBACK=false`.

## Document Notes
- Deprecated legacy ledger replaced by LedgerV2.
- Legacy ledger module suffering from single-table lock contention and lack of native idempotency constraints.
- Legacy ledger service lacking unique idempotency constraints.

## Knowledge Graph Relationships

### Outgoing
- **CAUSED_BY** -> [[INC-2025-09]] ([page](./inc_2025_09.md)): LegacyLedger suffered from single-table lock contention and lacked native idempotency key constraints, which contributed to duplicate postings during INC-2025-09.

### Incoming
- [[LedgerV2]] ([page](./ledgerv2.md)) **REPLACES** -> `LegacyLedger`: LedgerV2 replaces the deprecated LegacyLedger.; LedgerV2 officially replaces LegacyLedger across all v2 payment workflows.
- [[PaymentGateway]] ([page](./paymentgateway.md)) **CALLS** -> `LegacyLedger`: PaymentGateway routed retries to LegacyLedger, which lacked unique idempotency constraints.
- [[ADR-015]] ([page](./adr_015.md)) **REPLACES** -> `LegacyLedger`: Permanently disabled ENABLE_LEGACY_FALLBACK=false and decommissioned LegacyLedger.

## Source Documents
- `architecture/01_system_overview.md`
- `architecture/03_ledger_v2_migration.md`
- `incidents/15_incident_inc_2025_09.md`
