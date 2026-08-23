from models.question import Question
from database.database import Database


class QuestionRepository:
    def __init__(self, database: Database):
        self.database = database

    def save_question(self, question: Question) -> int:
        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO questions (
                    question_number,
                    question_text,
                    question_type,
                    correct_answer,
                    question_image,
                    source_file,
                    source_page,
                    original_order,
                    needs_review,
                    review_reason
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    question.question_number,
                    question.question_text,
                    question.question_type,
                    question.correct_answer,
                    question.question_image,
                    question.source_file,
                    question.source_page,
                    question.original_order,
                    int(question.needs_review),
                    question.review_reason,
                ),
            )

            question_id = cursor.lastrowid

            for option in question.options:
                connection.execute(
                    """
                    INSERT INTO options (
                        question_id,
                        label,
                        text,
                        image_path,
                        original_order
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        question_id,
                        option.label,
                        option.text,
                        option.image_path,
                        option.original_order,
                    ),
                )

            connection.commit()

        return question_id