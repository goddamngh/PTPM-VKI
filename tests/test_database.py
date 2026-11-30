import sqlite3
import unittest

from src.database import DatabaseRepository, MAX_MESSAGE_LENGTH, MAX_NAME_LENGTH


class TestDatabaseRepository(unittest.TestCase):
    """Юнит-тесты класса DatabaseRepository."""

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    # --- add ---

    def test_add_returns_true_and_stores_record(self):
        """Успешное добавление возвращает True и сохраняет запись."""
        self.assertTrue(self.repo.add(1, "alice", "Hello"))
        record = self.repo.get_by_id(1)
        self.assertIsNotNone(record)
        self.assertEqual(record["id"], 1)
        self.assertEqual(record["name"], "alice")
        self.assertEqual(record["message"], "Hello")

    def test_add_duplicate_id_raises_integrity_error(self):
        """Добавление с дублирующимся id вызывает исключение IntegrityError."""
        self.repo.add(1, "alice", "Hello")
        with self.assertRaises(sqlite3.IntegrityError):
            self.repo.add(1, "bob", "Another message")

    def test_add_validates_name_length(self):
        """Имя длиннее MAX_NAME_LENGTH символов отклоняется."""
        with self.assertRaises(ValueError):
            self.repo.add(1, "a" * (MAX_NAME_LENGTH + 1), "message")

    def test_add_validates_message_length(self):
        """Сообщение длиннее MAX_MESSAGE_LENGTH символов отклоняется."""
        with self.assertRaises(ValueError):
            self.repo.add(1, "alice", "a" * (MAX_MESSAGE_LENGTH + 1))

    def test_add_validates_argument_types(self):
        """Некорректные типы аргументов вызывают TypeError."""
        with self.assertRaises(TypeError):
            self.repo.add("1", "alice", "message")
        with self.assertRaises(TypeError):
            self.repo.add(1, 123, "message")
        with self.assertRaises(TypeError):
            self.repo.add(1, "alice", 123)

    # --- get_by_id ---

    def test_get_by_id_returns_record_as_dict(self):
        """Получение существующей записи возвращает словарь с полями."""
        self.repo.add(10, "alice", "Hello")
        self.assertEqual(
            self.repo.get_by_id(10),
            {"id": 10, "name": "alice", "message": "Hello"},
        )

    def test_get_by_id_returns_none_for_missing(self):
        """Получение несуществующего id возвращает None."""
        self.assertIsNone(self.repo.get_by_id(999))

    # --- get_by_name ---

    def test_get_by_name_returns_all_user_records(self):
        """Возвращаются все записи пользователя."""
        self.repo.add(1, "alice", "First")
        self.repo.add(2, "alice", "Second")
        self.repo.add(3, "bob", "Other")
        records = self.repo.get_by_name("alice")
        self.assertEqual(len(records), 2)
        self.assertTrue(all(r["name"] == "alice" for r in records))

    def test_get_by_name_returns_empty_for_unknown(self):
        """Для неизвестного пользователя возвращается пустой список."""
        self.assertEqual(self.repo.get_by_name("nobody"), [])

    # --- update ---

    def test_update_changes_message(self):
        """Успешное обновление изменяет message и возвращает 1."""
        self.repo.add(1, "alice", "Old")
        self.assertEqual(self.repo.update(1, "New message"), 1)
        self.assertEqual(self.repo.get_by_id(1)["message"], "New message")

    def test_update_missing_id_returns_zero(self):
        """Обновление несуществующего id возвращает 0."""
        self.assertEqual(self.repo.update(999, "New message"), 0)

    def test_update_validates_message_length(self):
        """Обновление слишком длинным сообщением отклоняется."""
        self.repo.add(1, "alice", "Old")
        with self.assertRaises(ValueError):
            self.repo.update(1, "a" * (MAX_MESSAGE_LENGTH + 1))

    # --- delete ---

    def test_delete_removes_record(self):
        """Удаление существующей записи возвращает 1 и запись исчезает."""
        self.repo.add(1, "alice", "Hello")
        self.assertEqual(self.repo.delete(1), 1)
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_missing_id_returns_zero(self):
        """Удаление несуществующего id возвращает 0."""
        self.assertEqual(self.repo.delete(999), 0)


if __name__ == "__main__":
    unittest.main()
