from database.database import Database


database = Database()

with database.connect() as connection:

    questions = connection.execute(
        """
        SELECT
            id,
            question_number,
            question_text,
            question_image,
            source_page
        FROM questions
        ORDER BY id
        """
    ).fetchall()

    print("=" * 70)
    print("DATABASE CHECK")
    print("=" * 70)
    print(f"Total questions: {len(questions)}")
    print()

    for question in questions:

        print(
            f"Question {question['question_number']} "
            f"| ID: {question['id']} "
            f"| Page: {question['source_page']}"
        )

        print(
            f"Image: {question['question_image']}"
        )

        options = connection.execute(
            """
            SELECT
                label,
                text,
                image_path,
                original_order
            FROM options
            WHERE question_id = ?
            ORDER BY original_order
            """,
            (question["id"],)
        ).fetchall()

        if options:

            print("Options:")

            for option in options:

                print(
                    f"  {option['label']}: "
                    f"{option['text']} "
                    f"| Image: {option['image_path']}"
                )

        else:

            print("Options: None")

        print("-" * 70)