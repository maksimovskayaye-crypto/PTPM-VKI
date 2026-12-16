import unittest
from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):
    """тесты для репозитория."""

    def setUp(self):
        """Пересоздаёт БД перед каждым тестом."""
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    # add
    def test_add_success(self):
        self.assertTrue(self.repo.add(1, "alice", "Hello"))
        self.assertIsNotNone(self.repo.get_by_id(1))

    def test_add_duplicate_id_raises(self):
        self.repo.add(1, "alice", "Hello")
        with self.assertRaises(ValueError):
            self.repo.add(1, "bob", "World")

    def test_add_invalid_id_type(self):
        with self.assertRaises(TypeError):
            self.repo.add("1", "alice", "Hello")

    def test_add_name_too_long(self):
        with self.assertRaises(ValueError):
            self.repo.add(1, "a" * 300, "Hello")

    def test_add_message_too_long(self):
        with self.assertRaises(ValueError):
            self.repo.add(1, "alice", "x" * 9000)

    # get_by_id
    def test_get_by_id_exists(self):
        self.repo.add(42, "alice", "msg")
        row = self.repo.get_by_id(42)
        self.assertEqual(row["name"], "alice")
        self.assertEqual(row["message"], "msg")

    def test_get_by_id_missing(self):
        self.assertIsNone(self.repo.get_by_id(999))

    # get_by_name
    def test_get_by_name_multiple(self):
        self.repo.add(1, "alice", "m1")
        self.repo.add(2, "alice", "m2")
        self.repo.add(3, "bob", "m3")
        rows = self.repo.get_by_name("alice")
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["name"] == "alice" for r in rows))

    def test_get_by_name_empty(self):
        self.assertEqual(self.repo.get_by_name("ghost"), [])

    # update
    def test_update_success(self):
        self.repo.add(1, "alice", "old")
        self.assertTrue(self.repo.update(1, "new"))
        self.assertEqual(self.repo.get_by_id(1)["message"], "new")

    def test_update_nonexistent_returns_false(self):
        self.assertFalse(self.repo.update(999, "new"))

    def test_update_message_too_long(self):
        self.repo.add(1, "alice", "old")
        with self.assertRaises(ValueError):
            self.repo.update(1, "x" * 9000)

    # delete
    def test_delete_success(self):
        self.repo.add(1, "alice", "msg")
        self.assertTrue(self.repo.delete(1))
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_nonexistent_returns_false(self):
        self.assertFalse(self.repo.delete(999))


if __name__ == "__main__":
    unittest.main()