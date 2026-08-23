import sqlite3
from pathlib import Path


class Database:
    def __init__(self, db_path: str = "iq_questions.db"):
        self.db_path = Path(db_path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def create_tables(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_number TEXT,
                    question_text TEXT,
                    question_type TEXT,
                    correct_answer TEXT,
                    question_image TEXT,
                    source_file TEXT NOT NULL,
                    source_page INTEGER,
                    original_order INTEGER NOT NULL,
                    needs_review INTEGER NOT NULL DEFAULT 0,
                    review_reason TEXT
                )
                """
            )

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS options (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_id INTEGER NOT NULL,
                    label TEXT NOT NULL,
                    text TEXT,
                    image_path TEXT,
                    original_order INTEGER NOT NULL,
                    FOREIGN KEY (question_id)
                        REFERENCES questions(id)
                        ON DELETE CASCADE
                )
                """
            )

            connection.commit()
            
    def clear_questions(self) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM options")
            connection.execute("DELETE FROM questions")
            connection.execute(
                "DELETE FROM sqlite_sequence WHERE name = 'questions'"
            )
            connection.execute(
                "DELETE FROM sqlite_sequence WHERE name = 'options'"
            )
            connection.commit()