---
id: "sessioncookiemiddleware"
name: "SessionCookieMiddleware"
type: "MODULE"
aliases: []
sources: ["apis/06_api_charge.md", "architecture/04_auth_token_service.md", "policies/10_policy_security_auth.md"]
degree: 4
---

# SessionCookieMiddleware

> **Entity Type:** `MODULE` | **Connections:** 3 outgoing, 1 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
`SessionCookieMiddleware` is a deprecated legacy middleware relying on stateful cookies stored in shared memory that violates [[POL-SEC-01]] and is explicitly forbidden on API v2, resulting in [[ERR-401-LEGACY-AUTH-BLOCKED]]. It has been superseded by [[AuthTokenService]] for all API v2 integrations.

## Document Notes
- Deprecated middleware blocked by ERR-401-LEGACY-AUTH-BLOCKED.
- Legacy middleware relying on long-lived stateful cookies stored in shared memory.
- Stateful session cookie middleware that is explicitly forbidden on API v2.

## Knowledge Graph Relationships

### Outgoing
- **AFFECTS** -> [[ERR-401-LEGACY-AUTH-BLOCKED]] ([page](./err_401_legacy_auth_blocked.md)): Caller attempted to use deprecated SessionCookieMiddleware resulting in ERR-401-LEGACY-AUTH-BLOCKED.
- **AFFECTS** -> [[POL-SEC-01]] ([page](./pol_sec_01.md)): SessionCookieMiddleware violated POL-SEC-01 due to stateful cookies stored in shared memory.
- **CONFLICTS_WITH** -> [[POL-SEC-01]] ([page](./pol_sec_01.md)): Stateful session cookies via SessionCookieMiddleware are explicitly forbidden on API v2 under POL-SEC-01.

### Incoming
- [[AuthTokenService]] ([page](./authtokenservice.md)) **REPLACES** -> `SessionCookieMiddleware`: AuthTokenService replaces the legacy SessionCookieMiddleware for all API v2 integrations.

## Source Documents
- `apis/06_api_charge.md`
- `architecture/04_auth_token_service.md`
- `policies/10_policy_security_auth.md`
