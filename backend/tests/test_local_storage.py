import unittest

try:
    from backend.config.local_storage import get_db, ADMINS_COLLECTION
except ModuleNotFoundError:
    from config.local_storage import get_db, ADMINS_COLLECTION


class LocalStorageTests(unittest.TestCase):
    def setUp(self):
        self.db = get_db()
        self.db.clear_collection(ADMINS_COLLECTION)

    def tearDown(self):
        self.db.clear_collection(ADMINS_COLLECTION)

    def test_collection_document_round_trip(self):
        doc_id = "admin-1"
        self.db.collection(ADMINS_COLLECTION).document(doc_id).set({
            "id": doc_id,
            "name": "Local Admin",
            "email": "admin@example.com",
            "password_hash": "hash",
        })

        docs = list(self.db.collection(ADMINS_COLLECTION).where("email", "==", "admin@example.com").limit(1).stream())
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0].to_dict()["name"], "Local Admin")


if __name__ == "__main__":
    unittest.main()
