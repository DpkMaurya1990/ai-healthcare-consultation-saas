# ROADMAP — Consultation_Notes_App (DeepAKAI)
 
_Last updated: 2026-12-06 (dev Space ready; no Clerk vars on Space)_
_Legend: ✅ done · 🔄 in progress · ⏳ next · ❓ verify · 🔒 locked order_
 
Phase order is **locked**. New ideas go to `BACKLOG.md`.
 
---
 
## NOW — Step 0: finish Clerk → Supabase auth migration 🔄
Deepak's decision. Branch: `feature/supabase-auth-migration` (off `dev`). Local commits `9b4dd56`, `c33bb75`, `2f58b87`, `5a21b82`, `f9d0b2e`, `73ba804`, `5362111`, `0bdc465` (NOT pushed yet).
Done and verified in Docker (2026-12-06):
- [x] Dockerfile: `NEXT_PUBLIC_SUPABASE_URL` + `NEXT_PUBLIC_SUPABASE_ANON_KEY` build-args
- [x] Google login works end to end (Supabase project must be Active; free projects pause after ~7 days idle)
- [x] Backend verifies Supabase **ES256** tokens via JWKS (`PyJWT[crypto]==2.13.0`); HS256 only as fallback; audience check on; failure class logged (no token/claims)
- [x] Groq dev model changed to `openai/gpt-oss-120b` (Groq retired `llama-3.3-70b-versatile` on 16 Aug 2026); override with `GROQ_MODEL`
- [x] Doctor summary + next steps + patient email all shown; Gmail / WhatsApp / Copy use only the patient email (checked by hand)
- [x] Tests moved from `clerk_guard` to `supabase_guard`; all 5 modules pass. Test discovery by `discover` still not set up (run by module name)
- [x] Committed locally as `9b4dd56`
- [x] **Step 22:** `validate_runtime_config` now requires `SUPABASE_URL` (or `NEXT_PUBLIC_SUPABASE_URL`) in production; `SUPABASE_JWT_SECRET` optional (warning: HS256 fallback disabled). Shared helper `resolve_supabase_url()` also used by `_build_jwks_client`. New `backend/tests/test_runtime_config.py` (6 tests; 53 total pass). Docker verified: production without secret starts + login + consultation OK; without URL stops with a clear error. Commit `c33bb75`
- [x] Docs commit `2f58b87`: repo `ROADMAP.md` / `BACKLOG.md` / `CLAUDE.md` refreshed from the Project copies; `Consultation_Notes_App_progress.md` deleted (intentional)
- [x] Removed `console.log("Auth token present")` and `console.log("DATA:", ev.data)` (printed patient data per SSE chunk) from `product.tsx`. Docker verified: 3 sections shown, no auth/patient data in browser console. Commit `5a21b82`
- [x] Removed Clerk ARG/ENV from Dockerfile and the no-op `proxy.ts` middleware (never ran under static export). Docker verified: login + 3 sections. Commit `f9d0b2e`
- [x] `npm uninstall @clerk/nextjs` (5 Clerk + 10 Clerk-only transitive packages gone; no other version changed). Docker verified: login + 3 sections. Commit `73ba804`
- [x] Old Clerk-era build `backend/static/` (44 files) untracked; `backend/static/` added to `.gitignore` and `.dockerignore`, so the image now has only the fresh `out/` build. `main.py` guards with `static_path.exists()` (no crash if missing; UI 404, API still works). Docker verified: login + 3 sections. Commit `5362111`
- [x] `README.md` updated from Clerk to Supabase (no Clerk left; placeholders only). Commit `0bdc465`
- [x] Space visibility checked: both Spaces were public; dev Space had `Consultation_Notes_App_progress.md`, `.github/`, `scripts/` exposed. **Dev Space `dpkmaurya2025/ai-healthcare-consultation-saas-dev` set to Private** (verified). Prod Space `...-prod` still public (see B-040 before any `main` deploy)
- [x] Dev Space Variables set (`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `SUPABASE_URL`, `APP_ENV=production`, `AI_PROVIDER=groq`, `ALLOWED_ORIGINS=https://dpkmaurya2025-ai-healthcare-consultation-saas-dev.hf.space`) + Secret `GROQ_API_KEY`; `NEXT_PUBLIC_API_URL` left unset (empty); no `LOCAL_DEV_BYPASS_AUTH`; no old Clerk Variables/Secrets present
- [x] Dev Space URL already in Supabase Auth Redirect URLs
Still open:
- [ ] **NEXT:** Refresh repo `ROADMAP.md` / `BACKLOG.md` / `CLAUDE.md` from the Project copies (docs commit), then push the branch and open a PR to `dev`
- [ ] After merge: check dev Space build logs, login and one consultation on the Space
- [ ] Re-check whether `npm run dev` works now that `proxy.ts` is gone (B-002)
- [ ] Before any `main` deploy: fix B-040 (prod Space is public; exclude internal docs/tests/.github from rsync), set prod Space Variables/Secrets the same way (`AI_PROVIDER=openai`, Secret `OPENAI_API_KEY`), add the prod URL to Supabase Redirect URLs
 
---
 
## Done earlier ✅
- Phase 1: single-container deploy, static catch-all route, build-args, empty `NEXT_PUBLIC_API_URL`, HF auto-deploy, Vercel deleted
- Patient Email/WhatsApp send feature (merged to `dev`)
- Commit `43c2863` on `dev`: request-ID hardening, `PIIRedactor` (name + regex), `rate_limiter.py`, input length validation, prompt-injection guard (log-only), tests
 
---
 
## Phase 2 — Security & compliance 🔄 (order locked 🔒)
 
### 2.1 PII redaction 🔄
Shipped: `PIIRedactor` class (`mask_patient_name`, `restore_patient_name`, `prepare_for_llm`, `restore_in_chunks`); wired in `main.py` before the LLM call; restore after.
Open:
- [ ] **Partial-name matching** — "Ravi" alone (full name "Ravi Kumar") currently reaches the LLM raw. Fix: match first/last name separately with word boundaries
- [ ] **Real streaming** — `main.py` collects all chunks, then restores; the tail buffer in `pii_redaction.py` has no effect and the doctor waits blind. Stream with the buffer instead
- [ ] ReDoS review of phone regex `(?:\+?\d[\s.-]?){7,15}\d`
- [ ] `prepare_email_payload` rewrites medical wording (e.g. "in 5 days" → "in a few days"): review, likely remove
- [ ] Remove hardcoded "Dr. Sharma Clinic" fallback sender
- [ ] Tests for all of the above + Docker end-to-end check
 
### 2.2 Rate limiting 🔄 (v1 shipped: 12/min user, 20/min IP, 500/day user, in-memory)
- [ ] Fix gaps (see BACKLOG B-016): shared HF proxy IP, unbounded dicts, shared "anonymous" bucket, daily counter counts rejected requests
 
### 2.3 Input validation + prompt-injection 🔄 (notes length 1–10000, name trimming, `<UNTRUSTED_NOTES>` delimiter shipped)
- [ ] `date_of_visit` validation
- [ ] Decide whether injection guard should block (currently log-only)
 
### 2.4 Audit logging (metadata only) ⏳
- [ ] request_id, user_id, org_id, timestamp, action — never patient data
- [ ] Decide on client IP in access log (DPDP personal data)
 
### 2.5 Infra hardening ⏳
- [ ] HTTPS/security headers, non-root Docker user, dependency audit (pin PyJWT; `npm audit` 2 critical, B-049), secrets manager
 
### 2.6 Observability ⏳
- [ ] Langfuse, then Sentry
 
---
 
## Phase 3 — Multi-tenant redesign ⏳
- [ ] `business_type` prompt templates (salon, restaurant, CA firm…)
- [ ] Tenant scoping: **redesign needed** — Clerk Organizations plan is void after Supabase migration; decide `org_id` source (Supabase claims/table) ❓
- [ ] Every request verifies `org_id` against DB row
 
## Phase 4 — Data & billing ⏳
- [ ] Supabase Postgres, RLS per tenant, encryption at rest, retention/deletion policy (DPDP)
- [ ] Plan gating / billing (Clerk billing plan void → pick new approach)
- [ ] Prometheus + Grafana
 
## Phase 5 — Hosting & launch ⏳
- [ ] Railway, `notes.deepakai.in`, soft launch to 1–2 clients
 
## Deferred
- Tenant subdomains, native mobile app, NER redaction (Presidio)
 
## Locked decisions
- Single-container FastAPI + static Next.js export
- PII token map in-memory, request-scoped
- Patient email/phone stay client-side only until Phase 4
- Local verification = Docker build + run
- Auth = Supabase (Deepak's decision, Nov 2026)
 