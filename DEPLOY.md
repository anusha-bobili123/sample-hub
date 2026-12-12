# Deploying SampleHub

**Architecture:** Frontend on **Vercel** · Backend on **Render** · Data in **PostgreSQL** (Render).

Data persists because the backend uses a database (SQLAlchemy), not a local file.

---

## Part 1 — Backend + database on Render

1. Go to **https://render.com** and sign in with GitHub.
2. Click **New +** → **Blueprint**.
3. Select the **`sample-hub`** repository. Render reads [`render.yaml`](render.yaml) and
   plans a **web service** (FastAPI) **+ a free PostgreSQL** database.
4. When prompted, set **`ADMIN_PASSWORD`** to a strong password (this is the admin
   dashboard login). `JWT_SECRET` and `DATABASE_URL` are filled in automatically.
5. Click **Apply** / **Create** and wait for the build to finish.
6. Copy your backend URL, e.g. **`https://sample-hub-api.onrender.com`**.
   Visit **`<backend-url>/docs`** to confirm it's live.

> Free tier note: the service sleeps after ~15 min idle; the first request after
> that takes ~30–50s to wake. Fine for demos.

---

## Part 2 — Frontend on Vercel

1. Go to **https://vercel.com** and sign in with GitHub.
2. **Add New → Project** → import the **`sample-hub`** repo.
3. Set **Root Directory** = **`frontend`** (click Edit next to Root Directory).
   Framework preset auto-detects **Vite**.
4. Under **Environment Variables**, add:
   - **Name:** `VITE_API_BASE`
   - **Value:** your Render URL, e.g. `https://sample-hub-api.onrender.com` (no trailing slash)
5. Click **Deploy**. You'll get a URL like `https://sample-hub.vercel.app`.

That's it — open the Vercel URL and the site talks to your Render backend.

---

## Admin dashboard (in production)

- `https://<your-vercel-url>/admin-login.html`
- Email: the `ADMIN_EMAIL` from Render (default `admin@samplehub.local`)
- Password: the `ADMIN_PASSWORD` you set in Render

---

## Running locally (unchanged)

Backend (uses a local SQLite file, no Postgres needed):
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload --port 4000
```
Frontend (leave `VITE_API_BASE` empty locally so the dev proxy is used):
```powershell
cd frontend
npm run dev
```
