from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect
from django.utils.functional import SimpleLazyObject

from .mongo_db import users

SESSION_KEY = "mongo_user_id"
ADMIN_SESSION_KEY = "mongo_admin_user_id"


class MongoUser:
    """Small Django-template-compatible user object backed by one Mongo doc."""

    def __init__(self, doc=None):
        self._doc = doc or {}
        self.id = self._doc.get("django_user_id")
        self.username = self._doc.get("username", "")
        self.email = self._doc.get("email", "")
        self.first_name = self._doc.get("first_name", "")
        self.last_name = self._doc.get("last_name", "")
        self.phone = self._doc.get("phone", "")
        self.address = self._doc.get("address", "")
        self.role = self._doc.get("role", "user")
        self.is_staff = bool(self._doc.get("is_staff", self.role in {"admin", "staff"}))
        self.is_superuser = bool(self._doc.get("is_superuser", self.role == "admin"))
        self.is_active = self._doc.get("is_active", True)
        self.is_authenticated = bool(self.id is not None and self.is_active)
        self.is_anonymous = not self.is_authenticated

    def get_username(self):
        return self.username

    def get_full_name(self):
        full_name = " ".join(x for x in (self.first_name, self.last_name) if x).strip()
        return full_name or self._doc.get("name", "") or self.username

    def __str__(self):
        return self.username or self.email or "User"


class AnonymousMongoUser(MongoUser):
    def __init__(self):
        super().__init__({})
        self.is_authenticated = False
        self.is_anonymous = True
        self.is_staff = False
        self.is_superuser = False
        self.is_active = False


def get_user(user_id):
    if user_id in (None, ""):
        return AnonymousMongoUser()
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return AnonymousMongoUser()
    return MongoUser(users.find_one({"django_user_id": user_id}))


def get_user_from_request(request):
    return get_user(request.session.get(SESSION_KEY))


class MongoAuthenticationMiddleware:
    """Populate request.user from MongoDB instead of django.contrib.auth."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.user = SimpleLazyObject(lambda: get_user_from_request(request))
        return self.get_response(request)


def login_user(request, user):
    request.session.cycle_key()
    request.session[SESSION_KEY] = int(user.id)
    request.session.set_expiry(60 * 60 * 24 * 14)


def logout_user(request):
    request.session.flush()


def login_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, "Please login to continue.")
            return redirect("login")
        return view_func(request, *args, **kwargs)
    return wrapped


def get_admin_user_from_request(request):
    """Return the separately authenticated MongoDB admin user.

    Admin authentication intentionally uses its own session key so the admin
    panel and customer website can remain open in the same Chrome window.
    """
    raw_id = request.session.get(ADMIN_SESSION_KEY)
    if raw_id in (None, ""):
        return AnonymousMongoUser()
    try:
        raw_id = int(raw_id)
    except (TypeError, ValueError):
        return AnonymousMongoUser()
    return MongoUser(users.find_one({"django_user_id": raw_id}))


def login_admin(request, user):
    request.session[ADMIN_SESSION_KEY] = int(user.id)
    request.session.set_expiry(60 * 60 * 24 * 14)


def logout_admin(request):
    request.session.pop(ADMIN_SESSION_KEY, None)


def staff_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        admin_user = get_admin_user_from_request(request)
        if not admin_user.is_authenticated or not admin_user.is_staff:
            return redirect("admin_login")
        request.admin_user = admin_user
        return view_func(request, *args, **kwargs)
    return wrapped
