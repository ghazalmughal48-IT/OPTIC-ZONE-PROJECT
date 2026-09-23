import os
from datetime import datetime, timezone
from pymongo import MongoClient, ASCENDING, DESCENDING

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "opticzone_db")

_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = _client[MONGO_DB_NAME]

users = db["users"]
products = db["products"]
orders = db["orders"]
contacts = db["contacts"]
cart = db["cart"]
checkout_sessions = db["checkout_sessions"]
payments = db["payments"]


def utcnow():
    return datetime.now(timezone.utc)


def ensure_indexes():
    users.create_index([("django_user_id", ASCENDING)], unique=True, sparse=True)
    users.create_index([("email", ASCENDING)], unique=True)
    products.create_index([("product_id", ASCENDING)], unique=True)
    products.create_index([("category", ASCENDING)])
    products.create_index([("stock", ASCENDING)])
    orders.create_index([("order_id", ASCENDING)], unique=True)
    orders.create_index([("django_user_id", ASCENDING), ("created_at", DESCENDING)])
    orders.create_index([("manual_checkout_id", ASCENDING)], unique=True, sparse=True)
    contacts.create_index([("created_at", DESCENDING)])
    cart.create_index([("django_user_id", ASCENDING)], unique=True)
    checkout_sessions.create_index([("manual_checkout_id", ASCENDING)], unique=True)
    checkout_sessions.create_index([("django_user_id", ASCENDING)])
    payments.create_index([("manual_checkout_id", ASCENDING)], unique=True)


try:
    ensure_indexes()
except Exception:
    # MongoDB may not be running while Django is being imported.
    pass
