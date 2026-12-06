# BACKLOG — Consultation_Notes_App
 
_Last updated: 2026-12-06 (B-023 closed; B-049, B-050 added)_
 
Purpose: park anything found mid-work (feature, improvement, bug, tech debt) so the current step stays small.
Rule: **nothing here is started until it is promoted into `ROADMAP.md`** or Deepak says so.
 
Priority: P1 = do soon (risk/revenue) · P2 = useful · P3 = nice to have
Type: BUG · IMPROVE · FEATURE · DEBT · SECURITY
 
---
 
## Open
 
| ID | Pri | Type | Item | Why it matters | Notes / link |
|----|-----|------|------|----------------|--------------|
| B-001 | P3 | IMPROVE | Visit date in patient email shows raw ISO (`2026-07-17`) instead of `July 17, 2026` | Email looks mechanical to patients | Fix via one system-prompt line; bundle with next prompt pass (e.g. Phase 2.1) |
| B-002 | P2 | DEBT | `next dev` fails: Next.js 16 + `output: 'export'` ("Middleware cannot be used with output: export") | Slows local iteration (every check needs a Docker rebuild) | `proxy.ts` removed in `f9d0b2e`; re-check if `npm run dev` works now |
| B-003 | P2 | DEBT | Open PR #1 (`dev` → `main`) from earlier sessions — state unknown | Stale PR can cause confusing merges | Verify on GitHub before deciding |
| B-004 | P1 | SECURITY | ReactMarkdown rendering AI output — confirm it sanitizes (XSS) | AI output is rendered as HTML in the doctor's browser | Check before launch |
| B-005 | P1 | SECURITY | Recurring audit: no secret env var may get a `NEXT_PUBLIC_` prefix | Would leak keys into the public bundle | Re-check whenever env vars are added |
| B-006 | P3 | DEBT | OBSOLETE after Supabase migration (was Clerk SignIn sub-routes). Re-check OAuth/magic-link redirect routes under static catch-all | May break social login | Close once confirmed |
| B-007 | P3 | DEBT | Clean up stray exited Docker containers (`docker container prune`) | Clutter, port-7860 conflicts | Only when no test is running |
| B-008 | P2 | IMPROVE | Confirm whether the Railway subscription needs cancelling (unused until Phase 5) | Avoid paying for nothing | Business check, not code |
| B-009 | P2 | IMPROVE | Friendly error states in UI: slow response, API failure, rate-limit hit, expired login | Doctors get confused by silent failures | Pairs with Phase 2.2 / 2.3 |
| B-010 | P2 | FEATURE | Save/edit template of patient email tone (formal / friendly / regional language) | Doctors differ in style; Hindi/regional patients | After Phase 3 templates |
| B-011 | P3 | FEATURE | Export consultation summary as PDF | Doctors want records outside the app | After Phase 4 (needs stored history) |
| B-012 | P2 | IMPROVE | Per-request LLM cost visibility (tokens in/out) | Avoid API cost spikes | Langfuse covers most of this |
| B-013 | P1 | IMPROVE | Decide retention policy for any future stored consultations | DPDP purpose-limitation | Phase 4 prerequisite |
| B-014 | P1 | SECURITY | `prepare_email_payload` rewrites medical wording ("in 5 days" -> "in a few days", fever phrases) | Can change clinical meaning in patient email | In ROADMAP 2.1; review/remove |
| B-015 | P2 | IMPROVE | Hardcoded "Dr. Sharma Clinic" fallback sender (`main.py`, `pii_redaction.py`) | Wrong clinic name for other tenants | Phase 3 |
| B-016 | P2 | SECURITY | Rate limiter gaps: HF proxy hides real IP (all users share 20/min), dicts unbounded (memory), shared "anonymous" bucket, daily counter counts rejected requests | Legit users blocked; memory growth | In ROADMAP 2.2 |
| B-017 | P1 | SECURITY | Access log stores `client_ip` (`main.py`) | IP is personal data under DPDP; not in our metadata-only rule | Decide: hash or drop |
| B-019 | P2 | DEBT | Test discovery broken (no `backend/__init__.py`, `backend/tests/__init__.py`) | Tests can't run with `discover` | Run by module name for now |
| B-020 | P2 | SECURITY | Prompt-injection guard only logs, does not block | Injection attempts still reach the LLM | Decide policy |
| B-021 | P2 | IMPROVE | `date_of_visit` is an unvalidated string | Bad dates reach the prompt | ROADMAP 2.3 |
| B-022 | P2 | SECURITY | PyJWT unpinned; JWT verify uses `verify_aud: False` (HS256) | Weaker token validation | Pin version; set audience check |
| B-024 | P3 | DEBT | `pages/_app.tsx` was both staged and unstaged (MM) | Commit confusion | Check at commit time |
| B-025 | P1 | IMPROVE | Frontend retries `/api/v1/consultation` about once per second on any 403/500 (fetch-event-source default) | Floods the backend, trips the rate limiter, doctor sees nothing useful | Stop retry on non-2xx; show one clear error |
| B-026 | P1 | IMPROVE | Upstream LLM errors (401 bad key, 404 model retired) return a raw 500 | Doctor gets no helpful message | Map to a friendly error + log provider error class |
| B-027 | P1 | SECURITY | If the LLM omits the "Draft of email to patient" heading, the whole text is treated as the email | Doctor summary could go into Send/Copy | Fail safe: send nothing and show a warning |
| B-028 | P2 | IMPROVE | Long-draft warning (>1500 chars) now measures the whole output | Warns too often | Measure the email section only |
| B-029 | P2 | IMPROVE | Email signature doubles ("Regards, Dr ..." + "Dr. Sharma Clinic"); LLM subject replaced by default; greeting normaliser runs on the whole text | Messy emails; may edit a summary line starting with "Hello/Dear" | Review `prepare_email_payload` / `personalize_signature` |
| B-030 | P3 | IMPROVE | First bullet of the email glued to the paragraph ("suggestions: - **Take...") | Looks broken | Prompt/format fix |
| B-031 | P3 | IMPROVE | Extra blank lines in Gmail/WhatsApp body; lowercase patient name stays lowercase | Cosmetic | Normalize whitespace; optional name capitalisation |
| B-032 | P2 | DEBT | Auth failures return 403; should be 401 | Wrong HTTP semantics for clients | Change with the auth cleanup |
| B-033 | P1 | IMPROVE | Supabase free project pauses after ~7 days idle (login failed with DNS NXDOMAIN) | Production outage if left on free tier | Paid plan or keep-alive before launch (Phase 5) |
| B-034 | P2 | DEBT | `gpt-oss-120b` is a reasoning model: check latency and that output keeps the 3-section format | Slower or malformed dev output | Watch in dev; production stays on OpenAI |
| B-035 | P3 | DEBT | `backend/.env` contains `NEXT_PUBLIC_*` vars the backend does not need | Clutter | Keep only what the backend reads |
| B-036 | P1 | SECURITY | No test for the 3-section output, and none proves Send/Copy gets only the email part | The "doctor summary never reaches the patient" rule has no guard | Add tests next to the SSE tests |
| B-037 | P1 | SECURITY | No unit test for `verify_supabase_jwt` (valid ES256, expired, wrong aud, `alg: none`, JWKS down) | Auth is the front door | Reuse the offline scratch cases |
| B-038 | P1 | DEBT | `org_id` is always `None` after the Supabase migration (a test sends `org_123` but nothing asserts it) | Needed for tenant isolation | Decide `org_id` source before Phase 3 |
| B-039 | P3 | DEBT | Test name `..._without_clerk_token` (`test_consultation_sse.py:314`) and unused `import os` in `test_visit_validation.py` | Cosmetic | Rename in a cleanup pass |
| B-040 | P1 | SECURITY | Deploy workflow rsyncs the whole repo into the HF Space (incl. internal docs, tests, `.github/`) | Internal docs become public if the Space is public | Check Space visibility; exclude docs/tests from rsync |
| B-041 | P2 | DEBT | Dockerfile uses python:3.11 and node:20; local is Python 3.12.3 and Node 24 | Prod and local differ | Align versions |
| B-042 | P2 | DEBT | Dockerfile uses `npm install`, not `npm ci` | Builds can pick different versions than the lockfile | Switch to `npm ci` |
| B-043 | P2 | SECURITY | Workflow hardcodes a personal email for the Space commit; each deploy `--force` pushes and overwrites Space history | Email exposed in commit history; manual Space edits are lost | Use a noreply address |
| B-044 | P2 | IMPROVE | Missing Space Variables build a frontend with broken login silently (no build failure) | Silent outage after deploy | Fail the build or show a clear message when Supabase vars are empty |
| B-045 | P3 | IMPROVE | Deploy workflow has no manual trigger (`workflow_dispatch`); `dev` deploys on every push without approval | Cannot redeploy without a push | Add after the above |
| B-046 | P1 | SECURITY | `validate_runtime_config` does not block `LOCAL_DEV_BYPASS_AUTH` (or check `ALLOWED_ORIGINS`) in production | One wrong Space Variable turns off auth for everyone; startup does not stop it | Fail startup if bypass is set with `APP_ENV=production` |
| B-047 | P3 | DEBT | `validate_runtime_config()` runs twice (module load ~line 183 + `startup_event`), so the HS256 warning logs twice | Noisy logs | Call once |
| B-048 | P3 | DEBT | `@app.on_event("startup")` is deprecated in FastAPI | Will break on a future FastAPI upgrade | Move to a lifespan handler |
| B-049 | P1 | SECURITY | `npm audit`: 20 vulnerabilities (10 moderate, 8 high, 2 critical) | Known holes in shipped frontend deps | Phase 2.5 dependency audit; review the 2 critical first; no blind `npm audit fix` |
| B-050 | P2 | SECURITY | `scripts/audit_no_pii_logs.sh` checks `clerk_secret_key` but not `supabase_jwt_secret` | New secret not covered by the log audit | Add the pattern, keep the old one |
 
## Done / closed
| ID | Closed | Note |
|----|--------|------|
| B-018 | 2026-12-06 | `console.log("Auth token present")` removed; also removed `console.log("DATA:", ev.data)` which printed patient data per SSE chunk. Commit `5a21b82` |
| B-023 | 2026-12-06 | `proxy.ts` deleted (`f9d0b2e`); `@clerk/nextjs` uninstalled (`73ba804`) |
 
---
 
## How to add an item
One row, next free ID, a one-line "why it matters". Do not start work on it in the same step.
 