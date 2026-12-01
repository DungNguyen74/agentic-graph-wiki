---
id: "pol_sec_01"
name: "POL-SEC-01"
type: "POLICY"
aliases: ["Short-Lived Token Authentication"]
sources: ["apis/06_api_charge.md", "apis/07_api_refund.md", "apis/08_api_merchant_webhooks.md", "architecture/02_payment_gateway.md", "architecture/04_auth_token_service.md", "policies/10_policy_security_auth.md"]
degree: 6
---

# POL-SEC-01

> **Entity Type:** `POLICY` | **Connections:** 3 outgoing, 3 incoming | **Back to:** [Wiki Index](../INDEX.md)

## Overview
**POL-SEC-01** is a security policy enforced by [[AuthTokenService]] that mandates short-lived asymmetric RS256 JWT bearer tokens with a maximum 15-minute lifetime for NovaPay API v2 endpoints, including [[POST /v2/charges]], [[POST /v2/refunds]], and [[POST /v2/webhooks/register]]. It prohibits legacy session credentials and stateful cookies via [[SessionCookieMiddleware]], triggering `ERR-401-LEGACY-AUTH-BLOCKED` when violated.

## Document Notes
- Security policy governing Authorization Bearer token validation.
- Security policy enforcing JWT verification for requests.
- Security policy requiring authentication by AuthTokenService.
- Security policy governing token validation compliance.
- Security policy enforced by AuthTokenService and violated by legacy session cookies.
- Mandates short-lived asymmetric RS256 JWT bearer tokens with a maximum 15-minute lifetime for NovaPay API v2 endpoints.

## Knowledge Graph Relationships

### Outgoing
- **ENFORCES** -> [[POST /v2/charges]] ([page](./post_v2_charges.md)): POL-SEC-01 mandates that all NovaPay API v2 endpoints authenticate callers strictly via asymmetric RS256 JWT bearer tokens.
- **ENFORCES** -> [[POST /v2/refunds]] ([page](./post_v2_refunds.md)): POL-SEC-01 mandates that all NovaPay API v2 endpoints authenticate callers strictly via asymmetric RS256 JWT bearer tokens.
- **ENFORCES** -> [[POST /v2/webhooks/register]] ([page](./post_v2_webhooks_register.md)): POL-SEC-01 mandates that all NovaPay API v2 endpoints authenticate callers strictly via asymmetric RS256 JWT bearer tokens.

### Incoming
- [[AuthTokenService]] ([page](./authtokenservice.md)) **ENFORCES** -> `POL-SEC-01`: Authorization: Bearer <jwt> validated by AuthTokenService under POL-SEC-01.; AuthTokenService validates short-lived JWT bearer tokens in compliance with POL-SEC-01.; AuthTokenService enforces POL-SEC-01 by issuing asymmetric RS256 JWT access tokens.; AuthTokenService enforces POL-SEC-01 and returns ERR-401-LEGACY-AUTH-BLOCKED whenever legacy session credentials are presented.
- [[SessionCookieMiddleware]] ([page](./sessioncookiemiddleware.md)) **AFFECTS** -> `POL-SEC-01`: SessionCookieMiddleware violated POL-SEC-01 due to stateful cookies stored in shared memory.
- [[SessionCookieMiddleware]] ([page](./sessioncookiemiddleware.md)) **CONFLICTS_WITH** -> `POL-SEC-01`: Stateful session cookies via SessionCookieMiddleware are explicitly forbidden on API v2 under POL-SEC-01.

## Source Documents
- `apis/06_api_charge.md`
- `apis/07_api_refund.md`
- `apis/08_api_merchant_webhooks.md`
- `architecture/02_payment_gateway.md`
- `architecture/04_auth_token_service.md`
- `policies/10_policy_security_auth.md`
