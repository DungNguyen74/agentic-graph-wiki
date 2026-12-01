---
id: "jwt_ttl_minutes_15"
name: "JWT_TTL_MINUTES=15"
type: "CONFIG"
aliases: []
sources: ["architecture/04_auth_token_service.md", "policies/10_policy_security_auth.md"]
degree: 1
---

# JWT_TTL_MINUTES=15

> **Entity Type:** `CONFIG` | **Connections:** 0 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`JWT_TTL_MINUTES=15` is a configuration flag that sets the strict maximum lifetime and expiration of JWT access tokens to 15 minutes. This parameter is utilized by [[AuthTokenService]] to enforce strict token expiration and issue tokens accordingly.

## Document Notes
- Configuration flag setting the strict 15-minute expiration for JWT access tokens.
- Configuration parameter setting the maximum lifetime of JWT tokens to 15 minutes.

## Knowledge Graph Relationships

### Outgoing
- *(None)*

### Incoming
- [[AuthTokenService]] ([page](./authtokenservice.md)) **USES_CONFIG** -> `JWT_TTL_MINUTES=15`: AuthTokenService enforces strict 15-minute expiration via JWT_TTL_MINUTES=15.; AuthTokenService issues JWT tokens with a maximum lifetime of 15 minutes (JWT_TTL_MINUTES=15).

## Source Documents
- `architecture/04_auth_token_service.md`
- `policies/10_policy_security_auth.md`
