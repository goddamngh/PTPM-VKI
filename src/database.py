"""Модуль доступа к данным: репозиторий для работы с таблицей comments (SQLite)."""

import sqlite3

MAX_NAME_LENGTH = 256
MAX_MESSAGE_LENGTH = 8096


class DatabaseRepository:
    """Репозиторий для хранения комментариев форума в базе SQLite."""

    def __init__(self, db_path: str):
        self._connection = sqlite3.connect(db_path)
        self._connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                message TEXT NOT NULL
            )
            """
        )
        self._connection.commit()

    @staticmethod
    def _validate_comment_id(comment_id: int) -> None:
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise TypeError("comment_id должен быть целым числом (int)")
        if comment_id < 0:
            raise ValueError("comment_id не может быть отрицательным")

    @staticmethod
    def _validate_username(username: str) -> None:
        if not isinstance(username, str):
            raise TypeError("username должен быть строкой (str)")
        if not username:
            raise ValueError("username не может быть пустой строкой")
        if len(username) > MAX_NAME_LENGTH:
            raise ValueError(
                f"username превышает допустимую длину {MAX_NAME_LENGTH} символов"
            )

    @staticmethod
    def _validate_message(message: str) -> None:
        if not isinstance(message, str):
            raise TypeError("message должен быть строкой (str)")
        if not message:
            raise ValueError("message не может быть пустой строкой")
        if len(message) > MAX_MESSAGE_LENGTH:
            raise ValueError(
                f"message превышает допустимую длину {MAX_MESSAGE_LENGTH} символов"
            )

    def get_by_id(self, comment_id: int):
        """Возвращает запись по id в виде словаря или None, если записи нет."""
        self._validate_comment_id(comment_id)
        cursor = self._connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row is not None else None

    def get_by_name(self, username: str):
        """Возвращает список записей пользователя с указанным именем."""
        self._validate_username(username)
        cursor = self._connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ?",
            (username,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавляет новую запись, валидируя типы и длины строк. Возвращает True."""
        self._validate_comment_id(comment_id)
        self._validate_username(username)
        self._validate_message(message)
        self._connection.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message),
        )
        self._connection.commit()
        return True

    def update(self, comment_id: int, new_message: str) -> int:
        """Обновляет message записи; возвращает количество изменённых строк."""
        self._validate_comment_id(comment_id)
        self._validate_message(new_message)
        cursor = self._connection.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id),
        )
        self._connection.commit()
        return cursor.rowcount

    def delete(self, comment_id: int) -> int:
        """Удаляет запись по id; возвращает количество удалённых строк."""
        self._validate_comment_id(comment_id)
        cursor = self._connection.execute(
            "DELETE FROM comments WHERE id = ?",
            (comment_id,),
        )
        self._connection.commit()
        return cursor.rowcount

    def close(self) -> None:
        """Закрывает соединение с базой данных."""
        self._connection.close()
