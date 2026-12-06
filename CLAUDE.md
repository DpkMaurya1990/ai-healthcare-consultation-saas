# CLAUDE.md — Consultation_Notes_App
 
This file is read by Claude Code at the start of every session. Keep it accurate. If something here is wrong or out of date, say so and propose the fix instead of silently working around it.
 
## 1. What this project is
AI-powered consultation notes tool for doctors. The doctor types visit notes; the AI streams back 3 sections:
1. Summary of visit (doctor's records)
2. Next steps
3. Draft email to patient (patient-friendly, includes vitals in plain language)
 
The doctor can send the patient draft via Gmail / WhatsApp deep-link or copy it. It is the first product of a multi-product suite under **DeepAKAI** and must later serve other verticals (salons, restaurants, CA firms) via a `business_type` template system.
 
Repo: `DpkMaurya1990/ai-healthcare-consultation-saas`
Related docs in the repo root: `ROADMAP.md` (locked phase order), `BACKLOG.md` (parked ideas/bugs).
 
## 2. Tech stack
- Frontend: Next.js 16.1.6 (Turbopack), **static export** (`output: 'export'`), Supabase Auth (`@supabase/supabase-js`; Clerk fully removed on branch `feature/supabase-auth-migration`), ReactMarkdown, react-datepicker, `@microsoft/fetch-event-source` (SSE)
- Backend: FastAPI, `PyJWT[crypto]` (Supabase ES256 tokens verified via JWKS at `<SUPABASE_URL>/auth/v1/.well-known/jwks.json`; HS256 only as fallback), SSE streaming
- AI: OpenAI `gpt-5-nano` in production; Groq (`openai/gpt-oss-120b`, override with `GROQ_MODEL`; Groq retired `llama-3.3-70b-versatile` in Aug 2026) for dev/testing via the OpenAI-compatible endpoint. Selected by `AI_PROVIDER`. Groq output quality is NOT proof for prompt changes — validate against OpenAI before shipping.
- Deploy: one combined Docker container (FastAPI serves API + static frontend), `EXPOSE 7860`
- Live auto-deploy: Hugging Face Spaces via `.github/workflows/deploy-hf.yml`, triggered on push only: `dev` deploys the dev Space `dpkmaurya2025/ai-healthcare-consultation-saas-dev` (**private**) immediately (no approval), `main` deploys the prod Space `dpkmaurya2025/ai-healthcare-consultation-saas-prod` (**public**; GitHub environment `prod` approval). The workflow rsyncs the whole repo into the Space. Space Variables reach the Docker build as build-args; Space Secrets do not
- Planned: Supabase Postgres (Phase 4), Railway (Phase 5), AWS App Runner later
 
**Locked architecture:** single-container FastAPI + static Next.js export is permanent. Do not propose Vercel/Render split or server-side Next.js features (middleware, API routes, SSR).
 
## 3. Repo layout
```
Dockerfile                 combined build; ARG/ENV for NEXT_PUBLIC_API_URL, NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY; frontend out/ copied to ./static
backend/
  main.py                  FastAPI app, /api/v1 routes, Supabase JWT auth, resolve_supabase_url(), validate_runtime_config(), OpenAI/Groq streaming, catch-all static route, system prompt
  pii_redaction.py         PIIRedactor class: mask_patient_name, restore_patient_name, prepare_for_llm, restore_in_chunks (Phase 2.1)
  rate_limiter.py          in-memory per-user / per-IP / daily limits
  static/                  gitignored + dockerignored; generated frontend build only (never commit)
  tests/                   unit/integration tests (run with unittest), incl. test_runtime_config.py
  requirements.txt
  .env                     gitignored — SUPABASE_URL (or NEXT_PUBLIC_SUPABASE_URL), SUPABASE_JWT_SECRET (optional, HS256 fallback only), OPENAI_API_KEY, AI_PROVIDER, GROQ_API_KEY
  cons_app_venv/           gitignored — Python 3.12.3 venv
pages/
  index.tsx                landing
  product.tsx              consultation form + streaming output + Send/Copy actions
  sign-in.tsx              Supabase sign-in page
  _app.tsx                 app wrapper (Supabase session)
lib/supabaseClient.ts      Supabase browser client
.env.local                 gitignored — NEXT_PUBLIC_API_URL (keep EMPTY), NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY
README.md                  PUBLIC on the HF Space — no internal notes, no real keys
```
Verify against the actual tree before relying on this; the layout can drift.
 
## 4. Environment
- WSL Ubuntu only. Node via `nvm` (v24.x), Python 3.12.3 in `backend/cons_app_venv`. VS Code via WSL extension.
- Never use Windows-native commands or the Windows-side npm (`/mnt/c/...`). `which npm` must resolve under `~/.nvm`.
- **`npm run dev` was broken** ("Middleware cannot be used with output: export"). `proxy.ts` is now removed; not yet re-checked. Until re-checked, do not suggest it.
- **Local verification = full Docker build + run** (matches production). Rebuild the image after every change, or the old code runs:
```bash
docker build -t consultation-app-test:latest \
  --build-arg NEXT_PUBLIC_SUPABASE_URL=$(grep NEXT_PUBLIC_SUPABASE_URL .env.local | cut -d '=' -f2) \
  --build-arg NEXT_PUBLIC_SUPABASE_ANON_KEY=$(grep NEXT_PUBLIC_SUPABASE_ANON_KEY .env.local | cut -d '=' -f2) \
  --build-arg NEXT_PUBLIC_API_URL=$(grep NEXT_PUBLIC_API_URL .env.local | cut -d '=' -f2) \
  .
docker run -p 7860:7860 --env-file backend/.env -e ALLOWED_ORIGINS=http://localhost:7860 consultation-app-test
```
- Production startup check: with `APP_ENV=production`, the app refuses to start without `SUPABASE_URL` (or `NEXT_PUBLIC_SUPABASE_URL`) and the AI provider key. `SUPABASE_JWT_SECRET` is optional.
- Supabase Auth Redirect URLs must include each deployed origin (dev Space URL is already allowed) plus localhost.
- A free Supabase project pauses after ~7 days idle; login then fails with DNS NXDOMAIN on `<ref>.supabase.co`. Restore it in the dashboard (check every account/org).
- Old containers survive restarts and hold port 7860: run `docker ps` and `docker stop <name>` before every `docker run`.
- Backend unit tests: `backend/cons_app_venv/bin/python -m unittest backend.tests.<module>` from the repo root.
 
## 5. Hard rules (never break)
**Git / deploy**
- Pushing to `main` triggers a live deploy to the prod Hugging Face Space; pushing to `dev` deploys the dev Space immediately. Pull requests do not deploy. Never push or open PRs directly to `main`.
- Branches: `main` and `dev` only on remote. One feature branch per task, created off `dev`, deleted after merge. PRs go to `dev` first.
- **Claude Code does not run `git add`, `git commit`, `git push`, `git merge`, `git rm`, or any branch-changing command.** It may run read-only git (`status`, `diff`, `log`, `branch`, `ls-files`, `check-ignore`). Deepak runs write commands himself after Claude Chat tells him the exact branch and command.
- Before any commit, `git status` must show the correct feature branch (changes have landed on `dev` by accident before).
- Auth is Supabase (Deepak's decision). Do not reintroduce Clerk.
- Touching `.github/workflows/` needs a PAT with the `workflow` scope — if a push is rejected for this, say so; it is not a code bug.
- Prod Space is public: before any `main` deploy, internal docs/tests/.github must be excluded from the rsync (BACKLOG B-040).
 
**Security / privacy**
- Patient name + notes go to a third-party LLM. PII redaction (Phase 2.1) is the top priority. Never send raw patient names or contact details to the LLM.
- `patientEmail` / `patientPhone` are client-side only: never in the `/api/v1/consultation` body, never to the LLM, never logged.
- PII token map is in-memory and request-scoped. Never persisted, never logged.
- Logs are metadata only (request_id, user_id, org_id, timestamp, action). No patient data in logs, ever — this includes the browser console (`console.log`).
- Regex must be simple and bounded — no nested quantifiers (ReDoS).
- Secrets live in `backend/.env` (locally) or HF Space **Secrets** (deployed) without a `NEXT_PUBLIC_` prefix. Never add that prefix to a secret, never put a secret in a Space Variable.
- Send/Copy actions use only the "Draft of email to patient" section; the doctor's summary and next steps must never reach the patient.
- Use `navigator.clipboard.writeText()` for copy (no `execCommand`).
 
**Frontend**
- `NEXT_PUBLIC_API_URL` stays EMPTY (relative same-origin paths).
- Use `??` not `||` where an empty string is a valid value.
- `NEXT_PUBLIC_*` values are baked at build time — always via `--build-arg`.
 
## 6. How to work in this repo
Deepak works **one small step at a time** and wants to understand each step.
- Do exactly the step you were given. If you notice other problems, report them at the end as "found, not changed" so they can go to `BACKLOG.md`. Do not fix them.
- Do not add features, dependencies, or refactors that were not asked for. Flag new dependencies before adding them (image size and cold start matter).
- Prefer small diffs. Show what changed and why. Do not rewrite whole files to change a few lines.
- Always show the diff (old -> new) with a few lines of context in your report.
- Run the relevant tests after a change and report pass/fail honestly. If something was not run, say so.
- When finished, report: files changed, what was verified, what was not, and the suggested next step. Never claim success on code you did not run.
- User-facing text (UI copy, error messages shown to doctors/patients) is **simple English**. Chat with Deepak is Hinglish.
- Think about the doctor and the clinic: typos in inputs, slow responses, misconfiguration, cost spikes, tenant leakage, clear error messages. Raise risks you see.
 
## 7. Working split
- **Claude Chat (claude.ai Project)** plans, designs, reviews, and writes the prompts Deepak pastes into Claude Code. It also maintains `ROADMAP.md` and `BACKLOG.md` content.
- **Claude Code** edits the code and runs tests in WSL.
- **Deepak** runs git write commands, Docker runs, HF/Supabase dashboard changes, and decides Keep/Undo.
 
## 8. Current focus
See `ROADMAP.md`. Right now: **Step 0 — finish the Clerk → Supabase auth migration** on `feature/supabase-auth-migration`. Clerk is fully removed (code, Dockerfile, package, old `backend/static/` build, README). Dev Space is private, its Variables/Secrets are set, and its URL is in Supabase Redirect URLs. Next: docs commit, push the branch, PR to `dev`, check the dev Space deploy. Then Phase 2.1 fixes: partial-name matching and real streaming.
 
## 9. Keeping this file accurate
Update this file when architecture, rules, env, or commands change. If a rule here conflicts with an instruction in the session, ask Deepak which one wins.
 