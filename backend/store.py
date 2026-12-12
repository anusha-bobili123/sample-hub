"""Database-backed store using SQLAlchemy.

- Local dev: defaults to a SQLite file (no setup needed).
- Production (Render): set DATABASE_URL to your PostgreSQL connection string.

The public functions return plain dicts in the same shape the rest of the app
already expects, so the API code did not have to change.
"""
import os

from sqlalchemy import (
    create_engine, String, Integer, Boolean, select, func,
)
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data.db")
# Render/Heroku style "postgres://" -> SQLAlchemy needs "postgresql://"
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    name: Mapped[str] = mapped_column(String)
    password_hash: Mapped[str] = mapped_column(String)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[str] = mapped_column(String)


class Item(Base):
    __tablename__ = "items"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    category: Mapped[str] = mapped_column(String, index=True)
    title: Mapped[str] = mapped_column(String)
    icon: Mapped[str] = mapped_column(String, default="🎁")
    remaining: Mapped[int] = mapped_column(Integer, default=0)


class Claim(Base):
    __tablename__ = "claims"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(String, index=True)
    item_id: Mapped[str] = mapped_column(String, index=True)
    item_title: Mapped[str] = mapped_column(String)
    claimed_at: Mapped[str] = mapped_column(String)


Base.metadata.create_all(engine)


# --- dict converters (keep the shape the API already uses) ---
def _user(u):
    return {"id": u.id, "email": u.email, "name": u.name,
            "passwordHash": u.password_hash, "isAdmin": u.is_admin, "createdAt": u.created_at}


def _item(i):
    return {"id": i.id, "category": i.category, "title": i.title, "icon": i.icon, "remaining": i.remaining}


def _claim(c):
    return {"id": c.id, "userId": c.user_id, "itemId": c.item_id,
            "itemTitle": c.item_title, "claimedAt": c.claimed_at}


# --- Users ---
def find_user_by_email(email):
    with SessionLocal() as s:
        u = s.scalar(select(User).where(User.email == email.lower()))
        return _user(u) if u else None


def find_user_by_id(user_id):
    with SessionLocal() as s:
        u = s.get(User, user_id)
        return _user(u) if u else None


def create_user(user):
    with SessionLocal() as s:
        row = User(
            id=user["id"], email=user["email"], name=user["name"],
            password_hash=user["passwordHash"], is_admin=bool(user.get("isAdmin")),
            created_at=user["createdAt"],
        )
        s.add(row)
        s.commit()
    return user


def all_users():
    with SessionLocal() as s:
        return [_user(u) for u in s.scalars(select(User))]


# --- Items ---
def seed_items(default_items):
    with SessionLocal() as s:
        if s.scalar(select(func.count(Item.id))) == 0:
            for it in default_items:
                s.add(Item(id=it["id"], category=it["category"], title=it["title"],
                           icon=it.get("icon", "🎁"), remaining=int(it["remaining"])))
            s.commit()


def all_items():
    with SessionLocal() as s:
        return [_item(i) for i in s.scalars(select(Item))]


def get_item(item_id):
    with SessionLocal() as s:
        i = s.get(Item, item_id)
        return _item(i) if i else None


def add_item(item):
    with SessionLocal() as s:
        s.add(Item(id=item["id"], category=item["category"], title=item["title"],
                   icon=item.get("icon", "🎁"), remaining=int(item["remaining"])))
        s.commit()
    return item


def update_item(item_id, fields):
    with SessionLocal() as s:
        i = s.get(Item, item_id)
        if not i:
            return None
        if "title" in fields:
            i.title = fields["title"]
        if "category" in fields:
            i.category = fields["category"]
        if "remaining" in fields:
            i.remaining = int(fields["remaining"])
        if "icon" in fields:
            i.icon = fields["icon"]
        s.commit()
        return _item(i)


def delete_item(item_id):
    with SessionLocal() as s:
        i = s.get(Item, item_id)
        if not i:
            return False
        s.delete(i)
        s.commit()
        return True


def decrement_item(item_id):
    with SessionLocal() as s:
        i = s.get(Item, item_id)
        if not i:
            return None
        if i.remaining <= 0:
            return 0
        i.remaining -= 1
        s.commit()
        return i.remaining


# --- Claims ---
def has_claimed(user_id, item_id):
    with SessionLocal() as s:
        return s.scalar(
            select(func.count(Claim.id)).where(Claim.user_id == user_id, Claim.item_id == item_id)
        ) > 0


def add_claim(claim):
    with SessionLocal() as s:
        s.add(Claim(id=claim["id"], user_id=claim["userId"], item_id=claim["itemId"],
                    item_title=claim["itemTitle"], claimed_at=claim["claimedAt"]))
        s.commit()
    return claim


def claims_for_user(user_id):
    with SessionLocal() as s:
        return [_claim(c) for c in s.scalars(select(Claim).where(Claim.user_id == user_id))]


def all_claims():
    with SessionLocal() as s:
        return [_claim(c) for c in s.scalars(select(Claim))]
