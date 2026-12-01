---
id: "err_401_legacy_auth_blocked"
name: "ERR-401-LEGACY-AUTH-BLOCKED"
type: "ERROR_INCIDENT"
aliases: []
sources: ["apis/06_api_charge.md", "architecture/04_auth_token_service.md", "policies/10_policy_security_auth.md"]
degree: 2
---

# ERR-401-LEGACY-AUTH-BLOCKED

> **Entity Type:** `ERROR_INCIDENT` | **Connections:** 0 outgoing, 2 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`ERR-401-LEGACY-AUTH-BLOCKED` is an HTTP 401 Unauthorized error returned when a caller presents legacy session credentials or attempts to use the deprecated [[SessionCookieMiddleware]] without a valid bearer token. This error is enforced by [[AuthTokenService]] in accordance with POL-SEC-01 whenever legacy session credentials are received.

## Document Notes
- Error returned when a caller attempts to use deprecated SessionCookieMiddleware.
- HTTP 401 Unauthorized error code returned when a legacy session cookie is received without a valid bearer token.
- Error code returned when legacy session credentials are presented.

## Knowledge Graph Relationships

### Outgoing
- *(None)*

### Incoming
- [[SessionCookieMiddleware]] ([page](./sessioncookiemiddleware.md)) **AFFECTS** -> `ERR-401-LEGACY-AUTH-BLOCKED`: Caller attempted to use deprecated SessionCookieMiddleware resulting in ERR-401-LEGACY-AUTH-BLOCKED.
- [[AuthTokenService]] ([page](./authtokenservice.md)) **CALLS** -> `ERR-401-LEGACY-AUTH-BLOCKED`: AuthTokenService enforces POL-SEC-01 and returns ERR-401-LEGACY-AUTH-BLOCKED whenever legacy session credentials are presented.

## Source Documents
- `apis/06_api_charge.md`
- `architecture/04_auth_token_service.md`
- `policies/10_policy_security_auth.md`
