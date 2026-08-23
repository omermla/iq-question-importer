from pathlib import Path
import os
import sqlite3

from flask import (
    Flask,
    jsonify,
    send_from_directory,
    request
)
from flask_cors import CORS


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATABASE_PATH = PROJECT_ROOT / "iq_questions.db"

FRONTEND_DIR = (
    PROJECT_ROOT
    / "frontend"
)

QUESTIONS_IMAGE_DIR = (
    PROJECT_ROOT
    / "extracted_images"
    / "questions"
)


app = Flask(
    __name__,
    static_folder=str(FRONTEND_DIR),
    static_url_path=""
)

CORS(app)


def get_connection():
    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = (
        sqlite3.Row
    )

    return connection


def serialize_options(
    connection,
    question_id
):

    option_rows = connection.execute(
        """
        SELECT
            id,
            label,
            text,
            image_path,
            original_order
        FROM options
        WHERE question_id = ?
        ORDER BY original_order ASC, id ASC
        """,
        (question_id,)
    ).fetchall()

    options = []

    for option in option_rows:

        options.append(
            {
                "id":
                    option["id"],

                "label":
                    option["label"],

                "text":
                    option["text"],

                "image_path":
                    option["image_path"],

                "original_order":
                    option["original_order"],
            }
        )

    return options


def serialize_question(
    connection,
    question
):

    return {
        "id":
            question["id"],

        "question_number":
            question["question_number"],

        "question_text":
            question["question_text"],

        "question_type":
            question["question_type"],

        "correct_answer":
            question["correct_answer"],

        "question_image":
            question["question_image"],

        "source_file":
            question["source_file"],

        "source_page":
            question["source_page"],

        "original_order":
            question["original_order"],

        "needs_review":
            bool(
                question["needs_review"]
            ),

        "review_reason":
            question["review_reason"],

        "options":
            serialize_options(
                connection,
                question["id"]
            ),
    }


@app.get("/questions")
def get_questions():

    connection = None

    try:

        connection = get_connection()

        question_rows = connection.execute(
            """
            SELECT
                id,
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
            FROM questions
            ORDER BY original_order ASC, id ASC
            """
        ).fetchall()

        questions = []

        for question in question_rows:

            questions.append(
                serialize_question(
                    connection,
                    question
                )
            )

        return jsonify(
            questions
        ), 200

    except Exception as error:

        print(
            "ERROR while loading questions:"
        )

        print(error)

        return jsonify(
            {
                "error":
                    "Questions could not be loaded.",

                "details":
                    str(error),
            }
        ), 500

    finally:

        if connection is not None:
            connection.close()


@app.get(
    "/questions/<int:question_id>"
)
def get_question(
    question_id
):

    connection = None

    try:

        connection = get_connection()

        question = connection.execute(
            """
            SELECT
                id,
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
            FROM questions
            WHERE id = ?
            """,
            (question_id,)
        ).fetchone()

        if question is None:

            return jsonify(
                {
                    "error":
                        "Question not found."
                }
            ), 404

        result = serialize_question(
            connection,
            question
        )

        return jsonify(
            result
        ), 200

    except Exception as error:

        print(
            "ERROR while loading question:"
        )

        print(error)

        return jsonify(
            {
                "error":
                    "Question could not be loaded.",

                "details":
                    str(error),
            }
        ), 500

    finally:

        if connection is not None:
            connection.close()


@app.post("/submit")
def submit_quiz():

    connection = None

    try:

        data = request.get_json(
            silent=True
        )

        if not data:

            return jsonify(
                {
                    "error":
                        "Request body is required."
                }
            ), 400

        answers = data.get(
            "answers"
        )

        if not isinstance(
            answers,
            list
        ):

            return jsonify(
                {
                    "error":
                        "Answers must be a list."
                }
            ), 400

        connection = get_connection()

        total = connection.execute(
            """
            SELECT COUNT(*)
            FROM questions
            """
        ).fetchone()[0]

        correct = 0
        wrong = 0
        unanswered = 0

        processed_question_ids = set()

        for submitted in answers:

            if not isinstance(
                submitted,
                dict
            ):
                continue

            question_id = submitted.get(
                "question_id"
            )

            answer = submitted.get(
                "answer"
            )

            if question_id is None:
                continue

            try:

                question_id = int(
                    question_id
                )

            except (
                TypeError,
                ValueError
            ):

                continue

            if question_id in (
                processed_question_ids
            ):
                continue

            processed_question_ids.add(
                question_id
            )

            question = connection.execute(
                """
                SELECT
                    correct_answer
                FROM questions
                WHERE id = ?
                """,
                (question_id,)
            ).fetchone()

            if question is None:
                continue

            correct_answer = (
                question["correct_answer"]
            )

            if (
                answer is None
                or str(answer).strip() == ""
            ):

                unanswered += 1

                continue

            if correct_answer is None:

                wrong += 1

                continue

            submitted_answer = (
                str(answer)
                .strip()
                .lower()
            )

            expected_answer = (
                str(correct_answer)
                .strip()
                .lower()
            )

            if (
                submitted_answer
                == expected_answer
            ):

                correct += 1

            else:

                wrong += 1

        answered_question_count = (
            correct
            + wrong
        )

        calculated_unanswered = max(
            total
            - answered_question_count,
            0
        )

        if (
            calculated_unanswered
            > unanswered
        ):

            unanswered = (
                calculated_unanswered
            )

        percentage = (
            round(
                (
                    correct
                    / total
                ) * 100,
                2
            )
            if total > 0
            else 0
        )

        return jsonify(
            {
                "score":
                    correct,

                "total":
                    total,

                "correct":
                    correct,

                "wrong":
                    wrong,

                "unanswered":
                    unanswered,

                "percentage":
                    percentage,
            }
        ), 200

    except Exception as error:

        print(
            "ERROR while submitting quiz:"
        )

        print(error)

        return jsonify(
            {
                "error":
                    "Quiz could not be submitted.",

                "details":
                    str(error),
            }
        ), 500

    finally:

        if connection is not None:
            connection.close()


@app.get(
    "/images/questions/<path:filename>"
)
def get_question_image(
    filename
):

    try:

        if not QUESTIONS_IMAGE_DIR.exists():

            return jsonify(
                {
                    "error":
                        "Question image directory not found.",

                    "path":
                        str(
                            QUESTIONS_IMAGE_DIR
                        ),
                }
            ), 404

        return send_from_directory(
            QUESTIONS_IMAGE_DIR,
            filename
        )

    except Exception as error:

        print(
            "ERROR while loading image:"
        )

        print(error)

        return jsonify(
            {
                "error":
                    "Image could not be loaded.",

                "details":
                    str(error),
            }
        ), 404


@app.get("/health")
def health_check():

    return jsonify(
        {
            "status":
                "ok",

            "database_exists":
                DATABASE_PATH.exists(),

            "images_directory_exists":
                QUESTIONS_IMAGE_DIR.exists(),
        }
    ), 200


@app.get("/")
def home():

    return send_from_directory(
        FRONTEND_DIR,
        "index.html"
    )


if __name__ == "__main__":

    print(
        "=" * 60
    )

    print(
        "IQ QUESTION API"
    )

    print(
        "=" * 60
    )

    print(
        f"Project root: "
        f"{PROJECT_ROOT}"
    )

    print(
        f"Database: "
        f"{DATABASE_PATH}"
    )

    print(
        f"Database exists: "
        f"{DATABASE_PATH.exists()}"
    )

    print(
        f"Frontend: "
        f"{FRONTEND_DIR}"
    )

    print(
        f"Frontend exists: "
        f"{FRONTEND_DIR.exists()}"
    )

    print(
        f"Question images: "
        f"{QUESTIONS_IMAGE_DIR}"
    )

    print(
        f"Images directory exists: "
        f"{QUESTIONS_IMAGE_DIR.exists()}"
    )

    print(
        "=" * 60
    )

    port = int(
        os.environ.get(
            "PORT",
            5000
        )
    )

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )