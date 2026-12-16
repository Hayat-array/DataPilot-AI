# DataPilot AI Vercel deployment

## Fix for Vercel 5,807 MB bundle failure (December 16, 2026)

The failed deployment in Vercel used **branch `add-python-static-ci-20261215`, commit `8ad8d71`**. That branch still has the original heavyweight `requirements.txt` with `sentence-transformers`, FAISS, LangChain, NumPy and pandas. It is **not** the updated production source.

**Do not redeploy that old commit or its preview URL.** The current `main` branch has only Flask, python-dotenv, pymongo, openpyxl and xlrd runtime requirements, a pinned Python 3.12, and a Flask serverless startup smoke test. A new CI size guard verifies installed packages remain under 300 MiB (allowing headroom below Vercel's 500 MB Python function cap). This is a source-code/CI check, not a guarantee of Vercel's final package size.

In Vercel → **Deployments**, select a deployment sourced from the latest `main` commit (or a new preview built from a branch based on that commit). Do not choose `add-python-static-ci-20261215`. In **Settings → Git**, confirm `Hayat-array/DataPilot-AI` and production branch `main`, with project root `./`. Once the Hobby quota allows, deploy `main` to Production. Check `/` and `/api/health/live` on its assigned Ready domain.

**Important:** To keep the serverless bundle safe, AI-generated Python execution is disabled, and the browser retains dataset preview/filter/chart features. Production uploads cached in `/tmp` are temporary and not shared across instances. Restore full AI analysis only via a separate isolated execution backend.

---

 (December 2026)

## First: resolve DEPLOYMENT_NOT_FOUND

A Vercel `404 DEPLOYMENT_NOT_FOUND` page means the requested deployment is unavailable at the Vercel platform. It is **not** proof that Flask returned a 404, and GitHub changes alone cannot restore an unassigned domain or deleted deployment.

1. In Vercel, open the **DataPilot AI** project and confirm the connected GitHub repo is `Hayat-array/DataPilot-AI`, root directory `./`, production branch `main`.
2. Confirm that `data-pilot-ai-six.vercel.app` is assigned to that project's **Production** domain. If it was removed or the project was deleted, add the appropriate domain or use the valid production URL Vercel assigns.
3. Once the account deployment quota resets, create a new **Production** deployment from the latest `main` commit. Do not redeploy a missing/old deployment URL.
4. Verify the resulting deployment shows **Ready**, then open `/` and `/api/health/live` on the *actual domain shown under the Ready deployment*.
5. If `/` shows a Flask 500, inspect Vercel **Runtime Logs**. If the page still says `DEPLOYMENT_NOT_FOUND`, inspect **Domains**, **Git**, and **Deployments** in Vercel instead of debugging Flask.

The repository config keeps Flask in `api/index.py`, uses Python 3.12, and uses stdout logging and `/tmp` for Vercel temporary files. The homepage and liveness check can load without MongoDB or an AI key; configure integrations in Vercel Environment Variables for the features that use them. Don't paste real credentials in tickets or chats.

**Behavior and safety:** Browser-side dataset preview, filters and charts are available. **AI-generated Python execution is intentionally disabled** until isolated code execution is implemented; `/api/chat` returns 503 instead of executing untrusted code. Uploaded datasets are cached in instance-local `/tmp`; Vercel does not guarantee persistence or cross-instance sharing. A durable database/object storage integration is required for production datasets.

---

# Deploying DataPilot AI to Vercel

## Prerequisites

- Vercel account at [vercel.com](https://vercel.com)
- GitHub repo connected to Vercel
- Your API keys ready (Groq, Google, Upstash)

---

## Step-by-Step Deployment

### 1. Connect GitHub Repo to Vercel

1. Go to [vercel.com/new](https://vercel.com/new)
2. Import your GitHub repository: `Hayat-array/DataPilot-AI`
3. Select **Framework Preset → Other**
4. Set **Root Directory** to `.` (project root)

### 2. Set Environment Variables

In your Vercel dashboard → Project → Settings → Environment Variables, add:

| Variable | Value |
|---|---|
| `FLASK_ENV` | `production` |
| `SECRET_KEY` | *(generate a long random string)* |
| `GROQ_API_KEY` | *(your Groq API key)* |
| `GOOGLE_API_KEY` | *(your Google API key)* |
| `UPSTASH_VECTOR_REST_URL` | *(your Upstash vector URL)* |
| `UPSTASH_VECTOR_REST_TOKEN` | *(your Upstash vector token)* |
| `VALIDATE_ENV_ON_START` | `false` |

> **⚠️ NEVER** commit real keys to `.env` or `.env.example` — always use Vercel dashboard for secrets.

### 3. Deploy

Vercel will automatically deploy on every push to `main`.

Or trigger manually:

```bash
npm i -g vercel
vercel --prod
```

---

## File Structure for Vercel

```
backend/
├── api/
│   └── index.py       ← Vercel WSGI entry point (auto-detected)
├── app/               ← Flask application package
├── vercel.json        ← Vercel build + routing config
├── requirements.txt   ← Python dependencies
└── .env.example       ← Environment variable template (safe placeholders only)
```

---

## Important Notes

- **File uploads / sandbox execution** use the local filesystem which is **ephemeral** on Vercel. For production, configure cloud storage (e.g., AWS S3 or Cloudflare R2) for the `uploads/` and `generated_code/` directories.
- **Cold starts** may be slow on the free tier — consider upgrading to Vercel Pro for better performance.
- **Max Lambda size** is set to `50mb` in `vercel.json` — if ML libraries like `sentence-transformers` exceed this, consider moving heavy inference to a separate microservice.
