"""MongoDB data helpers. No Django ORM models are used"""
from datetime import timezone

from django.contrib.auth.hashers import check_password, make_password

from opticzone_backend.mongo_db import users


def next_user_id():
    doc = users.find_one({"django_user_id": {"$exists": True}}, sort=[("django_user_id", -1)])
    return int(doc.get("django_user_id", 0)) + 1 if doc else 1


def hash_password(raw_password):
    return make_password(raw_password)


def verify_password(raw_password, password_hash):
    return bool(password_hash and check_password(raw_password, password_hash))


def public_user(doc):
    if not doc:
        return None
    out = dict(doc)
    out.pop("password_hash", None)
    out.pop("password", None)
    if hasattr(out.get("created_at"), "astimezone"):
        out["created_at"] = out["created_at"].astimezone(timezone.utc).isoformat()
    return out
