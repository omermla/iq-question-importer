const API_BASE_URL = "http://127.0.0.1:5000";

let questions = [];
let currentQuestionIndex = 0;
let userAnswers = {};
let testFinished = false;

let questionNumber;
let questionText;
let questionImageContainer;
let questionImage;
let optionsContainer;
let previousButton;
let nextButton;
let progressText;
let progressBar;
let loading;
let errorBox;
let questionNavigation;

document.addEventListener(
    "DOMContentLoaded",
    initialize
);

async function initialize() {
    try {
        cacheElements();
        bindNavigationEvents();

        showLoading(true);

        await loadQuestions();

        createQuestionNavigation();
        renderQuestion();

        showLoading(false);
    } catch (error) {
        console.error(error);

        showLoading(false);

        showError(
            "Sorular yüklenirken hata oluştu: " +
            error.message
        );
    }
}

function cacheElements() {
    questionNavigation =
        document.getElementById(
            "questionNavigation"
        );

    questionNumber =
        document.getElementById(
            "questionNumber"
        );

    questionText =
        document.getElementById(
            "questionText"
        );

    questionImageContainer =
        document.getElementById(
            "questionImageContainer"
        );

    questionImage =
        document.getElementById(
            "questionImage"
        );

    optionsContainer =
        document.getElementById(
            "optionsContainer"
        );

    previousButton =
        document.getElementById(
            "previousButton"
        );

    nextButton =
        document.getElementById(
            "nextButton"
        );

    progressText =
        document.getElementById(
            "progressText"
        );

    progressBar =
        document.getElementById(
            "progressBar"
        );

    loading =
        document.getElementById(
            "loading"
        );

    errorBox =
        document.getElementById(
            "error"
        );
}

function bindNavigationEvents() {
    if (previousButton) {
        previousButton.addEventListener(
            "click",
            goToPreviousQuestion
        );
    }

    if (nextButton) {
        nextButton.addEventListener(
            "click",
            goToNextQuestion
        );
    }
}

async function loadQuestions() {
    const response =
        await fetch(
            `${API_BASE_URL}/questions`
        );

    if (!response.ok) {
        throw new Error(
            `Questions API error: ${response.status}`
        );
    }

    questions =
        await response.json();

    if (
        !Array.isArray(questions) ||
        questions.length === 0
    ) {
        throw new Error(
            "Veritabanında soru bulunamadı."
        );
    }

    questions.sort(
        (a, b) =>
            Number(
                a.original_order || a.id
            ) -
            Number(
                b.original_order || b.id
            )
    );
}

function createQuestionNavigation() {
    if (!questionNavigation) {
        return;
    }

    questionNavigation.innerHTML = "";

    questions.forEach(
        (question, index) => {
            const button =
                document.createElement(
                    "button"
                );

            button.type = "button";

            button.className =
                "question-number-button";

            button.textContent =
                question.question_number ||
                index + 1;

            button.addEventListener(
                "click",
                () => {
                    currentQuestionIndex =
                        index;

                    if (testFinished) {
                        restoreQuizScreen();
                    }

                    renderQuestion();

                    updateQuestionNavigation();
                }
            );

            questionNavigation.appendChild(
                button
            );
        }
    );
}

function renderQuestion() {
    const question =
        questions[
            currentQuestionIndex
        ];

    if (!question) {
        return;
    }

    questionNumber.textContent =
        `Question ${question.question_number}`;

    questionText.textContent =
        question.question_text || "";

    questionText.classList.toggle(
        "hidden",
        Boolean(
            question.question_image
        )
    );

    renderQuestionImage(question);
    renderAnswerArea(question);

    updateProgress();
    updateNavigation();
    updateQuestionNavigation();
}

function renderQuestionImage(question) {
    questionImageContainer.classList.add(
        "hidden"
    );

    questionImage.removeAttribute(
        "src"
    );

    if (!question.question_image) {
        return;
    }

    const imagePath =
        normalizeImagePath(
            question.question_image
        );

    questionImage.src =
        `${API_BASE_URL}/images/questions/${imagePath}`;

    questionImage.alt =
        `Question ${question.question_number}`;

    questionImage.onload = () => {
        questionImageContainer.classList.remove(
            "hidden"
        );
    };

    questionImage.onerror = () => {
        questionImageContainer.classList.add(
            "hidden"
        );
    };
}

function renderAnswerArea(question) {
    optionsContainer.innerHTML = "";

    const options =
        Array.isArray(
            question.options
        )
            ? question.options
            : [];

    if (
        question.question_type ===
        "multiple_select"
    ) {
        renderDatabaseOptions(
            question,
            options
        );

        return;
    }

    if (options.length > 0) {
        renderDatabaseOptions(
            question,
            options
        );

        return;
    }

    if (
        question.question_type ===
        "visual"
    ) {
        renderVisualAnswerArea(
            question
        );

        return;
    }

    renderTextInput(question);
}

function renderDatabaseOptions(
    question,
    options
) {
    const isMultipleSelect =
        question.question_type ===
        "multiple_select";

    const selectedAnswers =
        isMultipleSelect
            ? normalizeMultipleAnswer(
                userAnswers[
                    question.id
                ]
            )
            : [];

    options.forEach(option => {
        const button =
            document.createElement(
                "button"
            );

        button.type = "button";
        button.className = "option";

        const optionLabel =
            String(
                option.label || ""
            )
                .trim()
                .toUpperCase();

        const selected =
            isMultipleSelect
                ? selectedAnswers.includes(
                    optionLabel
                )
                : isSameAnswer(
                    userAnswers[
                        question.id
                    ],
                    option.label
                );

        if (selected) {
            button.classList.add(
                "selected"
            );
        }

        const label =
            document.createElement(
                "span"
            );

        label.className =
            "option-label";

        label.textContent =
            option.label;

        button.appendChild(
            label
        );

        if (option.image_path) {
            const image =
                document.createElement(
                    "img"
                );

            image.className =
                "option-image";

            image.alt =
                `Option ${option.label}`;

            const imagePath =
                normalizeImagePath(
                    option.image_path
                );

            image.src =
                `${API_BASE_URL}/images/questions/${imagePath}`;

            button.appendChild(
                image
            );
        } else {
            const text =
                document.createElement(
                    "span"
                );

            text.className =
                "option-text";

            text.textContent =
                option.text || "";

            button.appendChild(
                text
            );
        }

        button.addEventListener(
            "click",
            () => {
                if (isMultipleSelect) {
                    toggleMultipleAnswer(
                        question,
                        option.label
                    );
                } else {
                    selectAnswer(
                        question,
                        option.label
                    );
                }
            }
        );

        optionsContainer.appendChild(
            button
        );
    });
}

function toggleMultipleAnswer(
    question,
    answer
) {
    let selected =
        normalizeMultipleAnswer(
            userAnswers[
                question.id
            ]
        );

    const normalizedAnswer =
        String(answer)
            .trim()
            .toUpperCase();

    if (
        selected.includes(
            normalizedAnswer
        )
    ) {
        selected =
            selected.filter(
                item =>
                    item !==
                    normalizedAnswer
            );
    } else {
        selected.push(
            normalizedAnswer
        );
    }

    selected.sort();

    userAnswers[
        question.id
    ] =
        selected.join(",");

    renderAnswerArea(
        question
    );

    updateQuestionNavigation();
}

function normalizeMultipleAnswer(
    value
) {
    if (
        value === undefined ||
        value === null
    ) {
        return [];
    }

    return String(value)
        .split(",")
        .map(
            item =>
                item
                    .trim()
                    .toUpperCase()
        )
        .filter(
            item =>
                item !== ""
        )
        .sort();
}

function renderVisualAnswerArea(
    question
) {
    const number =
        String(
            question.question_number || ""
        );

    const visualOptionCounts = {
        "1": 5,
        "6": 4,
        "7": 5,
        "10": 5,
        "14": 5,
        "15": 5,
        "21": 6,
        "36": 5,
        "38": 7
    };

    const textAnswerVisualQuestions = [
        "9",
        "31"
    ];

    const wrapper =
        document.createElement(
            "div"
        );

    wrapper.className =
        "visual-answer-wrapper";

    const title =
        document.createElement(
            "div"
        );

    title.className =
        "answer-input-wrapper";

    if (
        textAnswerVisualQuestions.includes(
            number
        )
    ) {
        title.textContent =
            "Cevabınızı yazın";

        wrapper.appendChild(
            title
        );

        const input =
            document.createElement(
                "input"
            );

        input.type = "text";
        input.className = "answer-input";
        input.placeholder =
            "Cevabınızı buraya yazın...";
        input.autocomplete = "off";

        input.value =
            userAnswers[
                question.id
            ] || "";

        input.addEventListener(
            "input",
            () => {
                userAnswers[
                    question.id
                ] =
                    input.value.trim();

                updateQuestionNavigation();
            }
        );

        input.addEventListener(
            "keydown",
            event => {
                if (
                    event.key === "Enter"
                ) {
                    event.preventDefault();
                    goToNextQuestion();
                }
            }
        );

        wrapper.appendChild(
            input
        );

        optionsContainer.appendChild(
            wrapper
        );

        setTimeout(
            () => input.focus(),
            50
        );

        return;
    }

    const optionCount =
        visualOptionCounts[
            number
        ];

    if (!optionCount) {
        title.textContent =
            "Cevabınızı yazın";

        wrapper.appendChild(
            title
        );

        const input =
            document.createElement(
                "input"
            );

        input.type = "text";
        input.className = "answer-input";
        input.placeholder =
            "Cevabınızı buraya yazın...";
        input.autocomplete = "off";

        input.value =
            userAnswers[
                question.id
            ] || "";

        input.addEventListener(
            "input",
            () => {
                userAnswers[
                    question.id
                ] =
                    input.value.trim();

                updateQuestionNavigation();
            }
        );

        input.addEventListener(
            "keydown",
            event => {
                if (
                    event.key === "Enter"
                ) {
                    event.preventDefault();
                    goToNextQuestion();
                }
            }
        );

        wrapper.appendChild(
            input
        );

        optionsContainer.appendChild(
            wrapper
        );

        setTimeout(
            () => input.focus(),
            50
        );

        return;
    }

    title.textContent =
        "Cevabınızı seçin";

    wrapper.appendChild(
        title
    );

    const grid =
        document.createElement(
            "div"
        );

    grid.className =
        "visual-answer-grid";

    const letters =
        "ABCDEFGH"
            .slice(
                0,
                optionCount
            )
            .split("");

    letters.forEach(
        letter => {
            const button =
                document.createElement(
                    "button"
                );

            button.type =
                "button";

            button.className =
                "option visual-option";

            if (
                isSameAnswer(
                    userAnswers[
                        question.id
                    ],
                    letter
                )
            ) {
                button.classList.add(
                    "selected"
                );
            }

            const label =
                document.createElement(
                    "span"
                );

            label.className =
                "option-label";

            label.textContent =
                letter;

            button.appendChild(
                label
            );

            button.addEventListener(
                "click",
                () => {
                    selectAnswer(
                        question,
                        letter
                    );
                }
            );

            grid.appendChild(
                button
            );
        }
    );

    wrapper.appendChild(
        grid
    );

    optionsContainer.appendChild(
        wrapper
    );
}

function renderTextInput(
    question
) {
    const wrapper =
        document.createElement(
            "div"
        );

    wrapper.className =
        "answer-input-wrapper";

    const input =
        document.createElement(
            "input"
        );

    input.type = "text";
    input.className = "answer-input";
    input.placeholder =
        "Cevabınızı buraya yazın...";
    input.autocomplete = "off";

    input.value =
        userAnswers[
            question.id
        ] || "";

    input.addEventListener(
        "input",
        () => {
            userAnswers[
                question.id
            ] =
                input.value.trim();

            updateQuestionNavigation();
        }
    );

    input.addEventListener(
        "keydown",
        event => {
            if (
                event.key === "Enter"
            ) {
                event.preventDefault();
                goToNextQuestion();
            }
        }
    );

    wrapper.appendChild(
        input
    );

    optionsContainer.appendChild(
        wrapper
    );

    setTimeout(
        () => input.focus(),
        50
    );
}

function selectAnswer(
    question,
    answer
) {
    userAnswers[
        question.id
    ] = answer;

    renderAnswerArea(
        question
    );

    updateQuestionNavigation();
}

function updateProgress() {
    const total =
        questions.length;

    const current =
        currentQuestionIndex + 1;

    progressText.textContent =
        `${current} / ${total}`;

    const percentage =
        (current / total) * 100;

    progressBar.style.width =
        `${percentage}%`;
}

function updateNavigation() {
    previousButton.disabled =
        currentQuestionIndex === 0;

    const isLast =
        currentQuestionIndex ===
        questions.length - 1;

    nextButton.textContent =
        isLast
            ? "Finish"
            : "Next →";
}

function updateQuestionNavigation() {
    if (!questionNavigation) {
        return;
    }

    const buttons =
        questionNavigation.querySelectorAll(
            ".question-number-button"
        );

    buttons.forEach(
        (button, index) => {
            const question =
                questions[index];

            if (!question) {
                return;
            }

            button.classList.remove(
                "current",
                "answered",
                "correct",
                "wrong",
                "blank"
            );

            if (!testFinished) {
                if (
                    hasAnswer(
                        userAnswers[
                            question.id
                        ]
                    )
                ) {
                    button.classList.add(
                        "answered"
                    );
                }

                if (
                    index ===
                    currentQuestionIndex
                ) {
                    button.classList.add(
                        "current"
                    );
                }

                return;
            }

            const answer =
                userAnswers[
                    question.id
                ];

            if (
                !hasAnswer(answer)
            ) {
                button.classList.add(
                    "blank"
                );
            } else if (
                isAnswerCorrect(
                    question,
                    answer
                )
            ) {
                button.classList.add(
                    "correct"
                );
            } else {
                button.classList.add(
                    "wrong"
                );
            }
        }
    );
}

function goToPreviousQuestion() {
    if (
        currentQuestionIndex <= 0
    ) {
        return;
    }

    currentQuestionIndex--;

    renderQuestion();
}

async function goToNextQuestion() {
    const isLast =
        currentQuestionIndex ===
        questions.length - 1;

    if (!isLast) {
        currentQuestionIndex++;

        renderQuestion();

        return;
    }

    await finishQuiz();
}

async function finishQuiz() {
    const unansweredCount =
        questions.filter(
            question =>
                !hasAnswer(
                    userAnswers[
                        question.id
                    ]
                )
        ).length;

    if (
        unansweredCount > 0
    ) {
        const confirmed =
            window.confirm(
                `${unansweredCount} soru boş bırakıldı.\n\nTesti yine de bitirmek istiyor musunuz?`
            );

        if (!confirmed) {
            return;
        }
    }

    try {
        showLoading(true);

        const answers =
            questions.map(
                question => ({
                    question_id:
                        question.id,

                    answer:
                        hasAnswer(
                            userAnswers[
                                question.id
                            ]
                        )
                            ? userAnswers[
                                question.id
                            ]
                            : null
                })
            );

        const response =
            await fetch(
                `${API_BASE_URL}/submit`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({
                            answers
                        })
                }
            );

        let result = {};

        try {
            result =
                await response.json();
        } catch {
            result = {};
        }

        if (!response.ok) {
            throw new Error(
                result.error ||
                "Test gönderilemedi."
            );
        }

        testFinished = true;

        showLoading(false);

        updateQuestionNavigation();

        showResults(result);
    } catch (error) {
        console.error(error);

        showLoading(false);

        testFinished = false;

        showError(
            error.message ||
            "Sonuçlar hesaplanırken hata oluştu."
        );
    }
}

function calculateLocalResults() {
    let correct = 0;
    let wrong = 0;
    let unanswered = 0;
    let review = 0;

    questions.forEach(
        question => {
            const answer =
                userAnswers[
                    question.id
                ];

            if (
                !hasAnswer(answer)
            ) {
                unanswered++;
                return;
            }

            const result =
                isAnswerCorrect(
                    question,
                    answer
                );

            if (
                result === null
            ) {
                review++;
                return;
            }

            if (
                result === true
            ) {
                correct++;
                return;
            }

            wrong++;
        }
    );

    return {
        correct,
        wrong,
        unanswered,
        review,
        total: questions.length
    };
}

function showResults(result) {
    const quizCard =
        document.querySelector(
            ".quiz-card"
        );

    const localResults =
        calculateLocalResults();

    const total =
        localResults.total;

    const correct =
        localResults.correct;

    const wrong =
        localResults.wrong;

    const unanswered =
        localResults.unanswered;

    const review =
        localResults.review;

    const scoredQuestions =
        correct + wrong;

    const percentage =
        scoredQuestions > 0
            ? (
                correct /
                scoredQuestions *
                100
            ).toFixed(2)
            : "—";
    quizCard.innerHTML = "";

    const resultsPage =
        document.createElement(
            "div"
        );

    resultsPage.className =
        "results-page";

    const title =
        document.createElement(
            "h2"
        );

    title.className =
        "results-title";

    title.textContent =
        "Test Completed";

    const score =
        document.createElement(
            "div"
        );

    score.className =
        "results-score";

    score.textContent =
        `${percentage}%`;

    const scoreText =
        document.createElement(
            "div"
        );

    scoreText.className =
        "results-score-text";

    scoreText.textContent =
        "Your Score";

    const summary =
        document.createElement(
            "div"
        );

    summary.className =
        "results-summary";

    summary.appendChild(
        createResultBox(
            correct,
            "Correct",
            "correct"
        )
    );

    summary.appendChild(
        createResultBox(
            wrong,
            "Wrong",
            "wrong"
        )
    );

    summary.appendChild(
        createResultBox(
            unanswered,
            "Blank",
            "blank"
        )
    );

    summary.appendChild(
        createResultBox(
            total,
            "Total",
            "total"
        )
    );

    const reviewTitle =
        document.createElement(
            "h3"
        );

    reviewTitle.className =
        "results-review-title";

    reviewTitle.textContent =
        "Question Review";

    const reviewGrid =
        document.createElement(
            "div"
        );

    reviewGrid.className =
        "results-review-grid";

    questions.forEach(
        (question, index) => {
            const button =
                document.createElement(
                    "button"
                );

            button.type =
                "button";

            button.className =
                "result-question";

            const questionNumberText =
                document.createElement(
                    "span"
                );

            questionNumberText.className =
                "result-question-number";

            questionNumberText.textContent =
                question.question_number ||
                index + 1;

            const icon =
                document.createElement(
                    "span"
                );

            icon.className =
                "result-question-icon";

            const answer =
                userAnswers[
                    question.id
                ];

            if (
    !hasAnswer(answer)
) {
    button.classList.add(
        "blank"
    );

    icon.textContent =
        "—";
} else {
    const isCorrect =
        isAnswerCorrect(
            question,
            answer
        );

    if (
        isCorrect === null
    ) {
        button.classList.add(
            "review"
        );

        icon.textContent =
            "?";
    } else if (
        isCorrect === true
    ) {
        button.classList.add(
            "correct"
        );

        icon.textContent =
            "✓";
    } else {
        button.classList.add(
            "wrong"
        );

        icon.textContent =
            "×";
    }
}
            button.appendChild(
                questionNumberText
            );

            button.appendChild(
                icon
            );

            button.addEventListener(
                "click",
                () => {
                    currentQuestionIndex =
                        index;

                    testFinished = true;

                    restoreQuizScreen();

                    renderQuestion();

                    updateQuestionNavigation();
                }
            );

            reviewGrid.appendChild(
                button
            );
        }
    );

    const actions =
        document.createElement(
            "div"
        );

    actions.className =
        "results-actions";

    const restartButton =
        document.createElement(
            "button"
        );

    restartButton.type =
        "button";

    restartButton.className =
        "results-button primary";

    restartButton.textContent =
        "Restart Test";

    restartButton.addEventListener(
        "click",
        restartTest
    );

    actions.appendChild(
        restartButton
    );

    resultsPage.appendChild(
        title
    );

    resultsPage.appendChild(
        score
    );

    resultsPage.appendChild(
        scoreText
    );

    resultsPage.appendChild(
        summary
    );

    resultsPage.appendChild(
        reviewTitle
    );

    resultsPage.appendChild(
        reviewGrid
    );

    resultsPage.appendChild(
        actions
    );

    quizCard.appendChild(
        resultsPage
    );

    progressText.textContent =
        `${questions.length} / ${questions.length}`;

    progressBar.style.width =
        "100%";

    updateQuestionNavigation();
}

function createResultBox(
    value,
    label,
    type
) {
    const box =
        document.createElement(
            "div"
        );

    box.className =
        `result-box ${type}`;

    const number =
        document.createElement(
            "strong"
        );

    number.textContent =
        value;

    const text =
        document.createElement(
            "span"
        );

    text.textContent =
        label;

    box.appendChild(
        number
    );

    box.appendChild(
        text
    );

    return box;
}

function restoreQuizScreen() {
    const quizCard =
        document.querySelector(
            ".quiz-card"
        );

    quizCard.innerHTML = `
        <div class="question-header">
            <span id="questionNumber">
                Question
            </span>
        </div>

        <div
            id="questionText"
            class="question-text">
        </div>

        <div
            id="questionImageContainer"
            class="question-image-container hidden">

            <img
                id="questionImage"
                class="question-image"
                alt="Question">
        </div>

        <div
            id="optionsContainer"
            class="options-container">
        </div>

        <div class="navigation">

            <button
                id="previousButton"
                class="nav-button secondary"
                type="button">

                ← Previous

            </button>

            <button
                id="nextButton"
                class="nav-button primary"
                type="button">

                Next →

            </button>

        </div>

        <div
            id="loading"
            class="loading hidden">

            Loading...

        </div>

        <div
            id="error"
            class="error hidden">
        </div>
    `;

    cacheElements();

    bindNavigationEvents();
}

function restartTest() {
    testFinished = false;

    currentQuestionIndex = 0;

    userAnswers = {};

    restoreQuizScreen();

    renderQuestion();

    updateQuestionNavigation();
}

function isAnswerCorrect(
    question,
    userAnswer
) {
    if (
        !hasAnswer(userAnswer)
    ) {
        return false;
    }

    const correctAnswer =
        question.correct_answer;

    if (
        correctAnswer === undefined ||
        correctAnswer === null ||
        String(correctAnswer).trim() === ""
    ) {
        return null;
    }

    if (
        question.question_type ===
        "multiple_select"
    ) {
        const userAnswers =
            normalizeMultipleAnswer(
                userAnswer
            );

        const correctAnswers =
            normalizeMultipleAnswer(
                correctAnswer
            );

        if (
            userAnswers.length !==
            correctAnswers.length
        ) {
            return false;
        }

        return userAnswers.every(
            answer =>
                correctAnswers.includes(
                    answer
                )
        );
    }

    const user =
        normalizeAnswer(
            userAnswer
        );

    const correct =
        normalizeAnswer(
            correctAnswer
        );

    if (
        user === correct
    ) {
        return true;
    }

    const options =
        Array.isArray(
            question.options
        )
            ? question.options
            : [];

    if (
        options.length > 0
    ) {
        const selectedOption =
            options.find(
                option =>
                    normalizeAnswer(
                        option.label
                    ) === user
            );

        if (
            selectedOption &&
            normalizeAnswer(
                selectedOption.text
            ) === correct
        ) {
            return true;
        }
    }

    return false;
}

function isSameAnswer(
    first,
    second
) {
    if (
        first === undefined ||
        first === null ||
        second === undefined ||
        second === null
    ) {
        return false;
    }

    return (
        normalizeAnswer(first) ===
        normalizeAnswer(second)
    );
}

function hasAnswer(answer) {
    return (
        answer !== undefined &&
        answer !== null &&
        String(answer).trim() !== ""
    );
}

function isLetterAnswer(answer) {
    if (
        answer === undefined ||
        answer === null
    ) {
        return false;
    }

    return /^[A-H]$/i.test(
        String(answer).trim()
    );
}

function normalizeAnswer(value) {
    return String(
        value ?? ""
    )
        .trim()
        .toLowerCase()
        .replace(
            /\s+/g,
            " "
        );
}

function normalizeImagePath(
    imagePath
) {
    if (!imagePath) {
        return "";
    }

    return imagePath
        .replaceAll(
            "\\",
            "/"
        )
        .replace(
            /^extracted_images\/questions\//,
            ""
        );
}

function showLoading(show) {
    if (!loading) {
        return;
    }

    if (show) {
        loading.classList.remove(
            "hidden"
        );
    } else {
        loading.classList.add(
            "hidden"
        );
    }
}

function showError(message) {
    if (!errorBox) {
        return;
    }

    errorBox.textContent =
        message;

    errorBox.classList.remove(
        "hidden"
    );
}