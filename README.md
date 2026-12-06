---
title: AI Healthcare Consultation SaaS
emoji: 🏥
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# 🏥 AI Healthcare Consultation SaaS (GenAI + Streaming)

🚀 A production-style **Generative AI SaaS application** that transforms doctor consultation notes into structured summaries with real-time streaming responses — doctor summary, next steps, and a patient-friendly email draft.

---

## ⚡ Key Features
* 🔐 Secure authentication using Supabase Auth (Google login, JWT-based)
* 🧠 AI-powered consultation summary generation (OpenAI in production, Groq for dev/testing)
* ⚡ Real-time streaming responses (SSE)
* 📄 Structured output:
  * Summary for doctor's records
  * Next steps
  * Patient-friendly email draft

---

## 🧠 How It Works
```text
User → Login (Supabase Auth, Google)
     → Enter Notes (Next.js frontend)
     → API Call (FastAPI backend, same container)
     → OpenAI / Groq Streaming Response
     → Live Output Rendered (ReactMarkdown)
```

---

## 🛠️ Tech Stack
### Frontend
* Next.js (static export)
* ReactMarkdown (render AI output)
* Supabase Auth (`@supabase/supabase-js`)
* fetch-event-source (SSE streaming)

### Backend
* FastAPI
* OpenAI API / Groq API (streaming, switchable via `AI_PROVIDER`)
* Supabase JWT verification (ES256 via JWKS at `<SUPABASE_URL>/auth/v1/.well-known/jwks.json`; HS256 only as an optional fallback)
* Uvicorn (ASGI server)

### Deployment
* **Single combined Docker container** — FastAPI serves both the API and the static Next.js frontend
* Current auto-deploy target: **Hugging Face Spaces** (via GitHub Actions on push to `main`/`dev`)
* Planned: Railway (initial hosting), AWS App Runner (scale)

---

## 📂 Project Structure
```bash
.
├── Dockerfile              # combined build: Next.js static export + FastAPI
├── backend/
│   ├── main.py              # FastAPI app, /api/v1 routes, Supabase JWT auth, OpenAI/Groq streaming
│   └── requirements.txt
├── pages/
│   ├── index.tsx
│   └── product.tsx
├── next.config.ts           # output: 'export'
└── README.md
```

---

## 🚀 Getting Started (Local Setup)

### 1️⃣ Backend Setup
📍 Use the [Local Runbook](#-local-runbook) for start/stop/rebuild commands.

### 2️⃣ Frontend Setup
📍 For local browser testing, use the [Local Runbook](#-local-runbook). If you are only rebuilding static frontend assets after editing `pages/`, run:
```bash
npm run build
cp -a out/. backend/static/
```

### 3️⃣ Full Docker Build (recommended, matches production)
📍 Run from project root
```bash
docker build -t consultation-app-test:latest \
  --build-arg NEXT_PUBLIC_SUPABASE_URL=$(grep NEXT_PUBLIC_SUPABASE_URL .env.local | cut -d '=' -f2) \
  --build-arg NEXT_PUBLIC_SUPABASE_ANON_KEY=$(grep NEXT_PUBLIC_SUPABASE_ANON_KEY .env.local | cut -d '=' -f2) \
  --build-arg NEXT_PUBLIC_API_URL=$(grep NEXT_PUBLIC_API_URL .env.local | cut -d '=' -f2) \
  .

docker run -p 7860:7860 --env-file backend/.env -e ALLOWED_ORIGINS=http://localhost:7860 consultation-app-test
```

---

## 🧭 Local Runbook

### Start the backend for local testing
Run this from the repo root so the backend starts from the correct folder with local auth bypass:
```bash
bash scripts/dev.sh start
# or: ./scripts/dev.sh start
```

Open:
```text
http://127.0.0.1:8000/product
```

### Stop the backend
If an old server is still holding port 8000:
```bash
bash scripts/dev.sh stop
# or: ./scripts/dev.sh stop
```

### Rebuild frontend and resync static assets
Run this from the repo root after editing `pages/`:
```bash
bash scripts/dev.sh rebuild
# or: ./scripts/dev.sh rebuild
```

### Run no-PII logging audit
Run this from the repo root to scan backend source for obvious raw PII logging patterns:
```bash
bash scripts/audit_no_pii_logs.sh
# or: ./scripts/audit_no_pii_logs.sh
```
Expected:
- Exit code `0` with `OK` message when no obvious PII logging patterns are found.
- Exit code `1` with suspicious line output when manual review is required.

---

## 🔐 Environment Variables

### Frontend (root `.env.local`)
```env
NEXT_PUBLIC_SUPABASE_URL=https://<your-project>.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
NEXT_PUBLIC_API_URL=
```
> Leave `NEXT_PUBLIC_API_URL` empty for same-origin relative API calls (works for both local Docker and production, since frontend and backend are served from the same container/domain).

### Backend (`backend/.env`)
```env
SUPABASE_URL=https://<your-project>.supabase.co   # or set NEXT_PUBLIC_SUPABASE_URL instead
SUPABASE_JWT_SECRET=your_supabase_jwt_secret      # optional, HS256 fallback only
AI_PROVIDER=openai   # or 'groq' for dev/testing
OPENAI_API_KEY=your_openai_key
GROQ_API_KEY=your_groq_key
ALLOWED_ORIGINS=http://localhost:7860
APP_ENV=development   # 'production' enables startup config checks
```

---

## 🧪 API Endpoints
* `GET /health` → Health check
* `POST /api/v1/consultation` → Generate AI summary (SSE streaming)

---

## 🚀 Roadmap
1. **Phase 1 — Stabilize deployment** ✅
2. **Phase 2 — Security & compliance** (PII redaction, rate limiting, input validation, audit logging)
3. **Phase 3 — Multi-tenant redesign** (business-type templates, organization-based tenancy)
4. **Phase 4 — Data & billing** (Supabase Postgres, plan gating, RLS)
5. **Phase 5 — Hosting & launch** (Railway → AWS App Runner, custom domain)

---

## 🧠 Author
**Deepak Maurya**
Founder, DeepAKAI

---

## ⭐ If you found this useful
Give it a ⭐ on GitHub!