---
id: "err_503_idem_unavailable"
name: "ERR-503-IDEM-UNAVAILABLE"
type: "ERROR_INCIDENT"
aliases: []
sources: ["apis/06_api_charge.md", "architecture/03_ledger_v2_migration.md", "incidents/15_incident_inc_2025_09.md"]
degree: 2
---

# ERR-503-IDEM-UNAVAILABLE

> **Entity Type:** `ERROR_INCIDENT` | **Connections:** 1 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`ERR-503-IDEM-UNAVAILABLE` is an error code returned when the [[IdempotencyStore]] is unavailable, returns an indeterminate lock state, or when [[LedgerV2]] aborts a transaction due to an unreachable or evicted idempotency lock key. Per [[ADR-015]], the system fails-closed when the [[IdempotencyStore]] is unavailable, directly triggering this error.

## Document Notes
- Error returned when IdempotencyStore is unavailable.
- Error code returned when LedgerV2 aborts a transaction due to an unreachable or evicted idempotency lock key.
- Error code returned when IdempotencyStore is unavailable or returns an indeterminate lock state.

## Knowledge Graph Relationships

### Outgoing
- **CAUSED_BY** -> [[ADR-015]] ([page](./adr_015.md)): IdempotencyStore unavailable; fail-closed per ADR-015.

### Incoming
- [[IdempotencyStore]] ([page](./idempotencystore.md)) **AFFECTS** -> `ERR-503-IDEM-UNAVAILABLE`: IdempotencyStore unavailable triggers ERR-503-IDEM-UNAVAILABLE.

## Source Documents
- `apis/06_api_charge.md`
- `architecture/03_ledger_v2_migration.md`
- `incidents/15_incident_inc_2025_09.md`
