"""SampleHub API — FastAPI backend.

Run with:  uvicorn main:app --reload --port 4000
"""
import os
import re
import uuid
from datetime import datetime, timezone, timedelta

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import store
from catalog import CATEGORIES, CATEGORY_KEYS, DEFAULT_ITEMS

load_dotenv()  # read .env into environment

JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-secret-change-me")
JWT_ALGO = "HS256"
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

app = FastAPI(title="SampleHub API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- helpers ---
def now_iso():
    return datetime.now(timezone.utc).isoformat()


def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt(rounds=12)).decode()


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode(), hashed.encode())
    except ValueError:
        return False


def sign_token(user) -> str:
    payload = {
        "sub": user["id"],
        "email": user["email"],
        "admin": bool(user.get("isAdmin")),
        "exp": datetime.now(timezone.utc) + timedelta(days=7),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)


def public_user(u):
    return {"id": u["id"], "email": u["email"], "name": u["name"], "isAdmin": bool(u.get("isAdmin"))}


def slugify(text: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-") or "item"
    slug = base
    i = 2
    while store.get_item(slug):
        slug = f"{base}-{i}"
        i += 1
    return slug


# --- auth dependencies ---
def current_user(authorization: str = Header(default="")):
    token = authorization[7:] if authorization.startswith("Bearer ") else None
    if not token:
        raise HTTPException(status_code=401, detail="Not signed in.")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired session.")
    user = store.find_user_by_id(payload.get("sub"))
    if not user:
        raise HTTPException(status_code=401, detail="User not found.")
    return user


def admin_user(user=Depends(current_user)):
    if not user.get("isAdmin"):
        raise HTTPException(status_code=403, detail="Admin access required.")
    return user


# --- request models ---
class RegisterIn(BaseModel):
    email: str
    password: str
    name: str | None = None


class LoginIn(BaseModel):
    email: str
    password: str


class ClaimIn(BaseModel):
    itemId: str
    itemTitle: str | None = None


class ItemIn(BaseModel):
    title: str
    category: str
    remaining: int = 0
    icon: str | None = "🎁"


class ItemPatch(BaseModel):
    title: str | None = None
    category: str | None = None
    remaining: int | None = None
    icon: str | None = None


# --- startup: seed items + admin ---
@app.on_event("startup")
def startup():
    store.seed_items(DEFAULT_ITEMS)
    email = (os.getenv("ADMIN_EMAIL") or "").lower()
    password = os.getenv("ADMIN_PASSWORD") or ""
    if email and password and not store.find_user_by_email(email):
        store.create_user({
            "id": str(uuid.uuid4()),
            "email": email,
            "name": "Administrator",
            "passwordHash": hash_password(password),
            "isAdmin": True,
            "createdAt": now_iso(),
        })
        print(f"Admin account ready: {email}")


# --- public routes ---
@app.get("/")
def root():
    return {"service": "SampleHub API", "status": "ok"}


@app.post("/api/register", status_code=201)
def register(body: RegisterIn):
    if not EMAIL_RE.match(body.email or ""):
        raise HTTPException(status_code=400, detail="Enter a valid email address.")
    if not isinstance(body.password, str) or len(body.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")
    if store.find_user_by_email(body.email):
        raise HTTPException(status_code=409, detail="An account with that email already exists.")
    user = store.create_user({
        "id": str(uuid.uuid4()),
        "email": body.email.lower(),
        "name": (body.name or "").strip() or body.email.split("@")[0],
        "passwordHash": hash_password(body.password),
        "isAdmin": False,
        "createdAt": now_iso(),
    })
    return {"token": sign_token(user), "user": public_user(user)}


@app.post("/api/login")
def login(body: LoginIn):
    user = store.find_user_by_email(body.email) if EMAIL_RE.match(body.email or "") else None
    ok = verify_password(body.password, user["passwordHash"]) if user else False
    if not ok:
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    return {"token": sign_token(user), "user": public_user(user)}


@app.get("/api/me")
def me(user=Depends(current_user)):
    return {"user": public_user(user)}


@app.get("/api/catalog")
def catalog():
    items = store.all_items()
    sections = []
    for cat in CATEGORIES:
        sections.append({
            "key": cat["key"],
            "label": cat["label"],
            "icon": cat["icon"],
            "items": [
                {"id": it["id"], "title": it["title"], "icon": it.get("icon", "🎁"), "remaining": it["remaining"]}
                for it in items if it["category"] == cat["key"]
            ],
        })
    return {"sections": sections, "categories": CATEGORIES}


@app.post("/api/claim", status_code=201)
def claim(body: ClaimIn, user=Depends(current_user)):
    item = store.get_item(body.itemId)
    if not item:
        raise HTTPException(status_code=404, detail="Unknown item.")
    if store.has_claimed(user["id"], body.itemId):
        raise HTTPException(status_code=409, detail="You already claimed this.")
    remaining = store.decrement_item(body.itemId)
    if remaining == 0 and not store.has_claimed(user["id"], body.itemId):
        raise HTTPException(status_code=410, detail="Sorry, this is out of stock.")
    claim_rec = store.add_claim({
        "id": str(uuid.uuid4()),
        "userId": user["id"],
        "itemId": body.itemId,
        "itemTitle": item["title"],
        "claimedAt": now_iso(),
    })
    return {"claim": claim_rec, "remaining": remaining}


@app.get("/api/claims")
def my_claims(user=Depends(current_user)):
    return {"claims": store.claims_for_user(user["id"])}


# --- admin: dashboard overview ---
@app.get("/api/admin/overview")
def admin_overview(user=Depends(admin_user)):
    users = [u for u in store.all_users() if not u.get("isAdmin")]
    claims = store.all_claims()

    claims_by_user = {}
    for c in claims:
        claims_by_user.setdefault(c["userId"], []).append(c)

    customers = [
        {
            "id": u["id"],
            "name": u["name"],
            "email": u["email"],
            "joinedAt": u["createdAt"],
            "claimCount": len(claims_by_user.get(u["id"], [])),
            "claims": [{"item": c["itemTitle"], "at": c["claimedAt"]} for c in claims_by_user.get(u["id"], [])],
        }
        for u in users
    ]

    user_by_id = {u["id"]: u for u in users}
    activity = sorted(
        [
            {
                "name": user_by_id.get(c["userId"], {}).get("name", "—"),
                "email": user_by_id.get(c["userId"], {}).get("email", "—"),
                "item": c["itemTitle"],
                "at": c["claimedAt"],
            }
            for c in claims
        ],
        key=lambda a: a["at"],
        reverse=True,
    )

    return {
        "stats": {
            "customers": len(customers),
            "claims": len(claims),
            "interested": len([c for c in customers if c["claimCount"] > 0]),
        },
        "customers": customers,
        "activity": activity,
    }


# --- admin: manage samples (CRUD) ---
@app.get("/api/admin/items")
def admin_list_items(user=Depends(admin_user)):
    return {"items": store.all_items(), "categories": CATEGORIES}


@app.post("/api/admin/items", status_code=201)
def admin_add_item(body: ItemIn, user=Depends(admin_user)):
    if not (body.title or "").strip():
        raise HTTPException(status_code=400, detail="Title is required.")
    if body.category not in CATEGORY_KEYS:
        raise HTTPException(status_code=400, detail="Unknown category.")
    if body.remaining < 0:
        raise HTTPException(status_code=400, detail="Remaining cannot be negative.")
    item = {
        "id": slugify(body.title),
        "category": body.category,
        "title": body.title.strip(),
        "icon": (body.icon or "🎁").strip() or "🎁",
        "remaining": int(body.remaining),
    }
    store.add_item(item)
    return {"item": item}


@app.patch("/api/admin/items/{item_id}")
def admin_update_item(item_id: str, body: ItemPatch, user=Depends(admin_user)):
    fields = {}
    if body.title is not None:
        if not body.title.strip():
            raise HTTPException(status_code=400, detail="Title cannot be empty.")
        fields["title"] = body.title.strip()
    if body.category is not None:
        if body.category not in CATEGORY_KEYS:
            raise HTTPException(status_code=400, detail="Unknown category.")
        fields["category"] = body.category
    if body.remaining is not None:
        if body.remaining < 0:
            raise HTTPException(status_code=400, detail="Remaining cannot be negative.")
        fields["remaining"] = int(body.remaining)
    if body.icon is not None:
        fields["icon"] = body.icon.strip() or "🎁"

    updated = store.update_item(item_id, fields)
    if not updated:
        raise HTTPException(status_code=404, detail="Item not found.")
    return {"item": updated}


@app.delete("/api/admin/items/{item_id}")
def admin_delete_item(item_id: str, user=Depends(admin_user)):
    if not store.delete_item(item_id):
        raise HTTPException(status_code=404, detail="Item not found.")
    return {"ok": True}
