---
id: "enable_legacy_fallback_false"
name: "ENABLE_LEGACY_FALLBACK=false"
type: "CONFIG"
aliases: []
sources: ["incidents/15_incident_inc_2025_09.md"]
degree: 1
---

# ENABLE_LEGACY_FALLBACK=false

> **Entity Type:** `CONFIG` | **Connections:** 0 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
Permanently disabled legacy fallback configuration.

## Knowledge Graph Relationships

### Outgoing
- *(None)*

### Incoming
- [[ADR-015]] ([page](./adr_015.md)) **USES_CONFIG** -> `ENABLE_LEGACY_FALLBACK=false`: Permanently disabled ENABLE_LEGACY_FALLBACK=false and decommissioned LegacyLedger.

## Source Documents
- `incidents/15_incident_inc_2025_09.md`
