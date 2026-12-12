"""Tiny JSON-file data store. Swap for a real DB (SQLite/Postgres) in production."""
import json
import os
import threading

_DB_PATH = os.path.join(os.path.dirname(__file__), "data.json")
_lock = threading.Lock()


def _load():
    if not os.path.exists(_DB_PATH):
        return {"users": [], "claims": [], "items": []}
    try:
        with open(_DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return {"users": [], "claims": [], "items": []}
    data.setdefault("users", [])
    data.setdefault("claims", [])
    data.setdefault("items", [])
    return data


def _save(data):
    with open(_DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# --- Users ---
def find_user_by_email(email):
    email = email.lower()
    return next((u for u in _load()["users"] if u["email"] == email), None)


def find_user_by_id(user_id):
    return next((u for u in _load()["users"] if u["id"] == user_id), None)


def create_user(user):
    with _lock:
        data = _load()
        data["users"].append(user)
        _save(data)
    return user


def all_users():
    return _load()["users"]


# --- Items (samples) ---
def seed_items(default_items):
    """Populate items only if the store has none yet."""
    with _lock:
        data = _load()
        if not data["items"]:
            data["items"] = [dict(it) for it in default_items]
            _save(data)
        return data["items"]


def all_items():
    return _load()["items"]


def get_item(item_id):
    return next((it for it in _load()["items"] if it["id"] == item_id), None)


def add_item(item):
    with _lock:
        data = _load()
        data["items"].append(item)
        _save(data)
    return item


def update_item(item_id, fields):
    with _lock:
        data = _load()
        for it in data["items"]:
            if it["id"] == item_id:
                it.update(fields)
                _save(data)
                return it
        return None


def delete_item(item_id):
    with _lock:
        data = _load()
        before = len(data["items"])
        data["items"] = [it for it in data["items"] if it["id"] != item_id]
        removed = len(data["items"]) < before
        if removed:
            _save(data)
        return removed


def decrement_item(item_id):
    """Reduce an item's remaining stock by 1. Returns new count, 0 if empty, None if missing."""
    with _lock:
        data = _load()
        for it in data["items"]:
            if it["id"] == item_id:
                if it["remaining"] <= 0:
                    return 0
                it["remaining"] -= 1
                _save(data)
                return it["remaining"]
        return None


# --- Claims ---
def has_claimed(user_id, item_id):
    return any(c["userId"] == user_id and c["itemId"] == item_id for c in _load()["claims"])


def add_claim(claim):
    with _lock:
        data = _load()
        data["claims"].append(claim)
        _save(data)
    return claim


def claims_for_user(user_id):
    return [c for c in _load()["claims"] if c["userId"] == user_id]


def all_claims():
    return _load()["claims"]
