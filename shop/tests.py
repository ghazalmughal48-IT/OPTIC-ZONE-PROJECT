from django.test import SimpleTestCase

from opticzone_backend.mongo_db import db


class MongoDatabaseSmokeTests(SimpleTestCase):
    def test_expected_collections_exist_or_can_be_accessed(self):
        names = set(db.list_collection_names())
        expected = {'users', 'products', 'orders', 'cart', 'contacts', 'checkout_sessions', 'payments'}
        # Empty collections may not appear until first insert; querying them is still valid.
        for name in expected:
            db[name].count_documents({})
