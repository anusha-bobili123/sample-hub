# SampleHub

A simple samples & gift-cards web app. **Two separate apps:**

- **backend/** — **Python / FastAPI** API (port 4000), run with **uvicorn** in a virtual environment
- **frontend/** — **Vite** app (port 5173) that calls the API; `npm run dev` opens it in the browser

Users create an account **on this site**. Passwords are hashed with bcrypt — the
app never sees or stores a plain-text password, and it never asks for your email
provider's (e.g. Gmail) password.

---

## Requirements

- [Python](https://www.python.org/) 3.11+ (tested on 3.13) — for the backend
- [Node.js](https://nodejs.org/) 20.6+ (tested on Node 24) — for the frontend

---

## Setup (first time only)

### Backend — create the virtual environment and install

```powershell
cd "c:\new project\backend"
python -m venv venv
.\venv\Scripts\Activate.ps1          # activate the environment
pip install -r requirements.txt
copy .env.example .env               # then edit .env (JWT_SECRET + admin creds)
```

> If PowerShell blocks activation ("running scripts is disabled"), run once:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### Frontend — install

```powershell
cd "c:\new project\frontend"
npm install
```

---

## Run — two terminals

The backend and frontend run separately, so open **two terminals**.

### Terminal 1 — backend (FastAPI + uvicorn)

```powershell
cd "c:\new project\backend"
.\venv\Scripts\Activate.ps1          # activate the env (prompt shows "(venv)")
uvicorn main:app --reload --port 4000
```

You should see:

```
Admin account ready: admin@samplehub.local
Uvicorn running on http://127.0.0.1:4000
```

Interactive API docs are at **http://localhost:4000/docs**.

### Terminal 2 — frontend (website)

```powershell
cd "c:\new project\frontend"
npm run dev
```

Vite starts and **auto-opens your browser** at:

```
http://localhost:5173
```

The frontend forwards every `/api/...` request to the backend on port 4000
(configured in `frontend/vite.config.js`), so you don't deal with CORS or URLs.

### Stop either server

Press `Ctrl + C` in its terminal.

---

## Admin dashboard

- Open **http://localhost:5173/admin-login.html** (or the **Admin** link in the footer)
- Log in with the credentials from `backend/.env`
  (default `admin@samplehub.local` / `Admin@12345` — change these)
- See stats, who claimed what, and your customer list

---

## How to use

1. On the home page, click any **Request Sample / Claim** button.
2. If you're not signed in, you're taken to the **Login** page.
3. Click **Create an account**, register, and you're sent back.
4. Now the claim button works, and the top-right shows **Hi, \<your name\>**.

---

## Project layout

```
new project/
├─ README.md
├─ frontend/              # Vite app (port 5173)
│  ├─ index.html          # Home: Food / Beauty / Gift Cards
│  ├─ login.html          # Login page
│  ├─ register.html       # Create account
│  ├─ admin-login.html    # Admin login
│  ├─ admin.html          # Admin dashboard
│  ├─ app.js              # Catalog + claim logic
│  ├─ auth.js             # Login/register logic
│  ├─ admin.js            # Dashboard logic
│  ├─ styles.css
│  ├─ vite.config.js      # dev server + /api proxy to backend
│  └─ package.json
└─ backend/               # Python / FastAPI API (port 4000)
   ├─ main.py             # FastAPI app + routes
   ├─ store.py            # JSON-file data store
   ├─ catalog.py          # sample/gift-card catalog
   ├─ requirements.txt    # Python dependencies
   ├─ venv/               # virtual environment (not committed)
   ├─ .env                # your config (not committed)
   ├─ .env.example
   └─ data.json           # created on first run (users + claims + stock)
```

---

## API endpoints

| Method | Path            | Auth | Purpose                          |
|--------|-----------------|------|----------------------------------|
| POST   | `/api/register` | no   | Create an account                |
| POST   | `/api/login`    | no   | Log in, returns a token          |
| GET    | `/api/me`       | yes  | Current user                     |
| POST   | `/api/claim`    | yes  | Claim a sample / gift card       |
| GET    | `/api/claims`   | yes  | List your claims                 |
| GET    | `/api/catalog`  | no   | All samples with live stock      |
| GET    | `/api/admin/overview` | admin | Customers + claim activity  |

Send the token as a header: `Authorization: Bearer <token>`.

---

## Environment variables (`backend/.env`)

| Variable         | Default                 | Description                          |
|------------------|-------------------------|--------------------------------------|
| `JWT_SECRET`     | `dev-only-secret...`    | Secret used to sign login tokens     |
| `ADMIN_EMAIL`    | `admin@samplehub.local` | Admin account email (seeded at start)|
| `ADMIN_PASSWORD` | `Admin@12345`           | Admin account password               |

> The API port is set by uvicorn's `--port` flag (e.g. `--port 4000`), not by `.env`.
> If you change it, update the proxy target in `frontend/vite.config.js` to match.
