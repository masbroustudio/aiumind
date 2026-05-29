# 12 — Security & Compliance

> Security is a feature. This covers authentication, authorization, secrets, the OWASP basics, AI-specific risks, and privacy.

---

## 1. Authentication

- **Passwords:** hashed with **argon2id** (preferred) via `passlib`. Never store plaintext; enforce a sane minimum length and check against common-password lists.
- **Tokens:** JWT **access** (short TTL ≈ 15 min) + **refresh** (long TTL ≈ 7–30 days).
  - Stored in **httpOnly, Secure, SameSite** cookies → not readable by JS (mitigates XSS token theft).
  - **Refresh rotation:** each refresh issues a new pair and invalidates the old; reuse of a rotated token ⇒ treat as compromise ⇒ revoke the family and force re-login.
  - Store only **hashes** of refresh tokens in `refresh_tokens`; support revocation (logout, "log out all devices").
- **Email verification** and **password reset** via single-use, expiring, signed tokens.
- **OAuth (optional):** Google via Authlib; link to existing account by verified email.
- **Brute force:** rate-limit `/auth/*`, add exponential backoff / lockout after repeated failures, optional CAPTCHA.

---

## 2. Authorization & data isolation

- Every domain row carries `user_id`. **Every query filters by the authenticated user** — never trust an ID from the client alone.
- Defense-in-depth: service-layer ownership checks + (optionally) Postgres **Row-Level Security** policies.
- Roles: `user` / `admin`; admin-only endpoints gated by a dependency.
- For future teams: workspace membership + role (owner/editor/viewer) checks.

---

## 3. Secrets management

- AI keys, `JWT_SECRET`, DB/Redis URLs live **only** server-side, in env/secret stores — **never** in the frontend bundle or git.
- The only public frontend var is `NEXT_PUBLIC_API_BASE_URL`.
- Rotate secrets periodically; separate keys per environment.
- **BYOK (bring-your-own-key):** if users supply provider keys, **encrypt at rest** (e.g., Fernet/KMS) in `user_settings.byok_encrypted`; decrypt only in memory at call time; never log them.
- Add a secret scanner (e.g., gitleaks) to CI.

---

## 4. Transport & headers

- **HTTPS everywhere** (HSTS). HTTP → HTTPS redirect.
- Security headers: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `X-Frame-Options`/frame-ancestors, `Permissions-Policy`.
- CORS: explicit allow-list of frontend origins, `allow_credentials=True`, restricted methods/headers.
- **CSRF:** with cookie auth, use `SameSite` + a CSRF token (double-submit) for state-changing requests when frontend and API are cross-site.

---

## 5. Input validation & injection

- All inputs validated by **Pydantic** (backend) and **Zod** (frontend).
- **SQL injection:** use SQLAlchemy parameterized queries / ORM exclusively — never string-format SQL.
- **XSS:** React escapes by default; sanitize any rendered markdown/HTML (e.g., DOMPurify) — relevant since node content is user-authored and may be markdown.
- File uploads (if added later): validate type/size, store outside web root / in object storage, scan.

---

## 6. Rate limiting & abuse

| Scope | Example limit |
|-------|---------------|
| Global / IP | 100 req/min |
| Auth | 10 req/min/IP |
| AI (chat/summarize) | 20 req/min/user |
| Embedding writes | 60 nodes/min/user |

- Redis token-bucket; respond `429` with `Retry-After`.
- Per-user **AI spend caps** (token budgets) to prevent cost abuse.

---

## 7. AI-specific risks

| Risk | Mitigation |
|------|------------|
| **Prompt injection** (malicious text in a node telling the model to ignore rules) | Treat retrieved content as **data, not instructions**; keep system prompt authoritative; never let retrieved text trigger tools/actions without validation |
| **Hallucination** | "Answer only from context" + similarity threshold + citations + "say you don't know" |
| **Sensitive data to third parties** | Disclose providers in privacy policy; offer self-host/local-embedding option; allow users to delete data |
| **Cross-user context leakage** | All retrieval scoped by `user_id` |
| **Cost/DoS via huge inputs** | Cap input length, chunk sizes, `max_tokens`, and request rate |
| **PII in logs** | Never log full prompts/keys; redact; log metadata (tokens, latency) only |

---

## 8. Privacy & compliance

- **Data minimization:** store only what's needed; document retention.
- **User rights:** export (`/me/export`) and account deletion (hard delete or anonymize) for GDPR/CCPA-style requests.
- **Transparency:** privacy policy lists subprocessors (Cerebras, Groq, Google/Gemini, hosting, email).
- **Consent:** clear terms at signup; cookie notice if using analytics.
- **Encryption:** TLS in transit; rely on managed-DB encryption at rest; encrypt BYOK keys explicitly.

---

## 9. Dependency & supply-chain hygiene

- Lockfiles committed (`pnpm-lock.yaml`, `uv.lock`).
- Automated dependency updates (Dependabot/Renovate) + CI security audit (`pnpm audit`, `pip-audit`).
- Pin Docker base images by digest; rebuild regularly for patches.
- Run as **non-root** in containers; least-privilege DB users.

---

## 10. Security checklist (pre-launch)

- [ ] argon2 password hashing; no plaintext anywhere
- [ ] httpOnly/Secure/SameSite cookies; refresh rotation + revocation
- [ ] Every query scoped by `user_id`; ownership checks in services
- [ ] Secrets only server-side; secret scanning in CI; BYOK encrypted
- [ ] HTTPS + HSTS + security headers + CORS allow-list
- [ ] CSRF protection for cookie-auth state changes
- [ ] Pydantic/Zod validation on all inputs; markdown sanitized
- [ ] Rate limits on auth + AI; per-user token budgets
- [ ] Prompt-injection guardrails; retrieval scoped per user
- [ ] No PII/keys in logs
- [ ] Export + delete-account implemented
- [ ] Dependency audit clean; non-root containers

---

Next: **[13 — Environment Reference](./13-env-reference.md)**
