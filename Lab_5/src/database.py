import sqlite3
from typing import Optional, List, Dict, Any


class DatabaseRepository:

    # Ограничения на длину полей
    MAX_NAME_LENGTH = 256
    MAX_MESSAGE_LENGTH = 8096

    def __init__(self, db_path: str = ":memory:"):

        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row  # доступ к полям по имени
        self._create_table()

    def _create_table(self) -> None:
        create_query = """
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            message TEXT NOT NULL
        )
        """
        with self.connection:
            self.connection.execute(create_query)

    def close(self) -> None:
        if self.connection:
            self.connection.close()

    # Валидация
    @staticmethod
    def _validate_id(comment_id: Any) -> None:
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise TypeError("comment_id должен быть целым числом (int).")
        if comment_id <= 0:
            raise ValueError("comment_id должен быть положительным числом.")

    def _validate_name(self, name: Any) -> None:
        if not isinstance(name, str):
            raise TypeError("name должен быть строкой (str).")
        if not name.strip():
            raise ValueError("name не может быть пустой строкой.")
        if len(name) > self.MAX_NAME_LENGTH:
            raise ValueError(
                f"Длина name не должна превышать {self.MAX_NAME_LENGTH} символов."
            )

    def _validate_message(self, message: Any) -> None:
        if not isinstance(message, str):
            raise TypeError("message должен быть строкой (str).")
        if len(message) > self.MAX_MESSAGE_LENGTH:
            raise ValueError(
                f"Длина message не должна превышать {self.MAX_MESSAGE_LENGTH} символов."
            )

    # CRUD
    def get_by_id(self, comment_id: int) -> Optional[Dict[str, Any]]:
        """Получить запись по ID"""
        self._validate_id(comment_id)
        cursor = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_name(self, username: str) -> List[Dict[str, Any]]:
        """Получить все записи пользователя с заданным name."""
        self._validate_name(username)
        cursor = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ?",
            (username,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавить новую запись"""
        self._validate_id(comment_id)
        self._validate_name(username)
        self._validate_message(message)

        try:
            with self.connection:
                self.connection.execute(
                    "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                    (comment_id, username, message),
                )
            return True
        except sqlite3.IntegrityError as e:
            raise ValueError(f"Запись с id={comment_id} уже существует.") from e

    def update(self, comment_id: int, new_message: str) -> bool:
        """Обновить message у записи с заданным ID"""
        self._validate_id(comment_id)
        self._validate_message(new_message)

        with self.connection:
            cursor = self.connection.execute(
                "UPDATE comments SET message = ? WHERE id = ?",
                (new_message, comment_id),
            )
        return cursor.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        """Удалить запись по ID"""
        self._validate_id(comment_id)
        with self.connection:
            cursor = self.connection.execute(
                "DELETE FROM comments WHERE id = ?",
                (comment_id,),
            )
        return cursor.rowcount > 0