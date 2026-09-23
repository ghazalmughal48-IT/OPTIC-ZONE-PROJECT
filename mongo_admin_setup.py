import os
from opticzone_backend.mongo_db import users, utcnow
from accounts.mongo_models import hash_password, next_user_id

email = os.getenv('ADMIN_EMAIL', '').strip().lower()
password = os.getenv('ADMIN_PASSWORD', '')
name = os.getenv('ADMIN_NAME', 'OpticZone Admin').strip()
if not email or not password:
    raise SystemExit('Set ADMIN_EMAIL and ADMIN_PASSWORD environment variables first.')

doc = users.find_one({'email': email})
if doc:
    users.update_one({'_id': doc['_id']}, {'$set': {'name': name, 'password_hash': hash_password(password), 'role': 'admin', 'is_staff': True, 'is_superuser': True, 'is_active': True, 'updated_at': utcnow()}})
    print('Updated existing MongoDB admin:', email)
else:
    users.insert_one({'django_user_id': next_user_id(), 'username': email.split('@')[0], 'name': name, 'email': email, 'password_hash': hash_password(password), 'role': 'admin', 'is_staff': True, 'is_superuser': True, 'is_active': True, 'created_at': utcnow(), 'updated_at': utcnow()})
    print('Created MongoDB admin:', email)
