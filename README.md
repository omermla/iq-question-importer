````
# 🧠 IQ Question Importer

A Python-based document processing and interactive quiz application for extracting IQ questions from multiple file formats, converting them into structured database records, preserving question images, and providing an interactive web-based testing experience.

---

# 🚀 Live Demo

Try the IQ Question Importer online:

**Live Demo:** [🚀 Open Live Demo](https://iq-question-importer.onrender.com)
The application is deployed on Render and provides the same interactive quiz experience as the local version.

> **Note:** The free Render instance may spin down after inactivity. The first request after a period of inactivity can therefore take longer than usual.

## 📌 Project Overview

**IQ Question Importer** is designed as an end-to-end pipeline for processing IQ test questions from different source formats.

The application separates document reading, question extraction, database persistence, API communication, and frontend presentation into dedicated components.

The complete workflow is:

```text
                 INPUT
                   │
        ┌──────────┼──────────┐
        │          │          │
       PDF        DOCX      IMAGE
                            JPG/JPEG/PNG
        │          │          │
        └──────────┼──────────┘
                   ▼
             ┌───────────┐
             │  Readers  │
             └─────┬─────┘
                   │
                   ▼
          ┌─────────────────┐
          │ Import Service  │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │ Question Model  │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │   Repository    │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │ SQLite Database │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │    Flask API    │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │    Frontend     │
          │ HTML/CSS/JS     │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │ Quiz & Results  │
          └─────────────────┘
```

---

# ✨ Features

## 📥 Multi-Format Question Import

The application supports importing questions from:

- PDF
- DOCX
- JPG
- JPEG
- PNG

The importer detects questions, extracts available content and answer options, preserves question order, and stores the extracted information in SQLite.

---

## 📄 PDF Processing

The PDF reader supports multi-page question documents.

It can handle:

- Page-by-page processing
- Question number detection
- Question text extraction
- Answer-option extraction
- Source page tracking
- Original question ordering
- Question image preservation
- Review status tracking

---

## 📝 DOCX Processing

The DOCX reader processes Word documents and extracts structured question information including:

- Question number
- Question text
- Answer options
- Question type
- Correct answer when available
- Review information

---

## 🖼️ Image Processing & OCR

Image-based questions can be processed from:

- JPG
- JPEG
- PNG

The image reader supports OCR-based extraction and can identify:

- Question numbers
- Question text
- Answer options
- Question types

Extracted question images can also be preserved for use in the quiz interface.

---

# 🧠 Supported Question Types

The application supports different question formats:

```text
multiple_choice
multiple_select
number
text
visual
```

### Multiple Choice

The user selects one answer from the available options.

### Multiple Select

The user can select multiple answers.

### Number

The user enters a numerical answer.

### Text

The user enters a text answer.

### Visual

The question image is displayed directly inside the quiz interface.

---

# ☑️ Multiple-Select Questions

Multiple-select questions support more than one correct answer.

For example:

```text
Question

☐ A
☑ B
☐ C
☐ D
☐ E
☑ F
```

Selected answers are normalized before comparison so that answer order does not affect the result.

---

# 🗄️ Database

The application uses **SQLite** for persistent question storage.

The database stores structured question records including information such as:

```text
question_number
question_text
question_type
correct_answer
question_image
source_file
source_page
original_order
needs_review
review_reason
```

Answer options are stored separately and associated with their corresponding questions.

The repository layer provides structured database access.

---

# 🖼️ Extracted Question Images

Extracted document and question images are stored in:

```text
extracted_images/
```

Example:

```text
extracted_images/
│
├── page_01.png
├── page_02.png
├── page_03.png
│
└── questions/
    ├── question_01.png
    ├── question_02.png
    ├── question_03.png
    └── ...
```

These images can be displayed for visual questions in the frontend.

---

# 🧪 Validation & Review

Document extraction may not always be completely reliable.

Instead of silently accepting incomplete extraction results, the application supports review tracking.

Questions can contain:

```text
needs_review
review_reason
```

This allows questionable extraction results to be identified and reviewed.

---

# 🖥️ Interactive Quiz

The project includes a browser-based IQ testing interface.

The frontend supports:

- Question navigation
- Direct question selection
- Multiple-choice questions
- Multiple-select questions
- Text answers
- Number answers
- Visual questions
- Answer selection
- Answer validation
- Score calculation
- Correct / wrong / unanswered states
- Question-by-question review
- Test restart

---

# 🧭 Question Navigation

The quiz interface provides numbered navigation buttons for the available questions.

Example:

```text
[ 1 ] [ 2 ] [ 3 ] [ 4 ] [ 5 ] ... [ 38 ]
```

Users can navigate directly between questions.

The navigation also reflects the current answer state.

---

# 🏁 Test Completion

After completing the test, the application evaluates the submitted answers and displays a results page.

The results include:

- Correct answers
- Wrong answers
- Unanswered questions
- Total questions
- Score percentage
- Question-by-question review

---

# 📊 Question Review

The results page visually separates question states:

| Status | Meaning |
|--------|---------|
| 🟢 Green | Correct |
| 🔴 Red | Wrong |
| ⚪ Gray | Unanswered |

Users can select an individual question from the review section to return to it.

---

# 🔄 Test Restart

The application supports restarting the test.

Restarting the test:

- Clears the current answers
- Resets the question index
- Resets the navigation state
- Returns the user to the beginning of the quiz

---

# 📸 Screenshots

## Quiz Interface

The main quiz interface provides question navigation, progress tracking, and answer selection.

![Quiz Interface](screenshots/quiz-interface.png)

---

## Multiple-Select Question

Multiple-select questions allow users to select more than one answer.

![Multiple Select Question](screenshots/multiple-select.png)

---

## Visual Question

Visual questions display their associated images directly inside the quiz interface.

![Visual Question](screenshots/visual-question.png)

---

## Results & Review

After completing the test, the application displays the score and provides question-by-question review.

![Results](screenshots/results.png)

---

# 🏗️ Architecture

The application is divided into several logical layers.

```text
                    ┌────────────────────┐
                    │     Input Files    │
                    │ PDF / DOCX / Image │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │      Readers       │
                    │ PDF / DOCX / Image│
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │   Import Service   │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │   Question Model   │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │     Repository     │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │   SQLite Database  │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │     Flask API      │
                    └──────────┬─────────┘
                               │
                               ▼
                    ┌────────────────────┐
                    │      Frontend      │
                    │    HTML/CSS/JS     │
                    └────────────────────┘
```

---

# 📂 Project Structure

```text
iq-question-importer/
│
├── api/
│   └── app.py
│
├── database/
│   ├── __init__.py
│   ├── database.py
│   └── repository.py
│
├── extracted_images/
│   ├── page_01.png
│   ├── page_02.png
│   └── questions/
│
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── style.css
│
├── models/
│   ├── __init__.py
│   └── question.py
│
├── readers/
│   ├── __init__.py
│   ├── base_reader.py
│   ├── pdf_reader.py
│   ├── docx_reader.py
│   └── image_reader.py
│
├── screenshots/
│   ├── multiple-select.png
│   ├── quiz-interface.png
│   ├── results.png
│   └── visual-question.png
│
├── answer_key.py
├── check_database.py
├── crop_questions.py
├── extract_images.py
├── extract_options.py
├── import_service.py
├── inspect_pdf.py
├── iq_questions.db
├── requirements.txt
└── README.md
```

---

# ⚙️ Installation

## Requirements

- Python 3.x
- Git
- pip

---

## 1. Clone the Repository

```bash
git clone https://github.com/omermla/iq-question-importer.git
cd iq-question-importer
```

---

## 2. Create a Virtual Environment

### Windows PowerShell

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

---

## 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

---

# 🚀 Quick Start

Once the dependencies are installed, start the Flask application:

```powershell
python api/app.py
```

The application starts on:

```text
http://127.0.0.1:5000
```

Open the following address in your browser:

**http://127.0.0.1:5000**

You can also use:

**http://localhost:5000**

The IQ Test interface will be loaded directly in the browser.

> **Note:** `localhost` and `127.0.0.1` are local development addresses and are accessible only from the computer running the application.

---

# 🖥️ Running Locally

Start the application:

```powershell
python api/app.py
```

The Flask development server will run on:

```text
http://127.0.0.1:5000
```

Open the address in your browser to launch the quiz.

To stop the development server:

```text
Ctrl + C
```

---

# 📥 Importing Questions

The main import service is:

```text
import_service.py
```

Run the importer with an input file:

```powershell
python import_service.py "questions.pdf"
```

Example:

```powershell
python import_service.py "Ultimate_IQ_Tests.pdf"
```

The import process:

1. Detects the input file type.
2. Selects the appropriate reader.
3. Processes the document.
4. Detects questions.
5. Extracts available answer options.
6. Preserves question order.
7. Preserves question images when available.
8. Creates structured question records.
9. Stores the records in SQLite.
10. Reports the import result.

Example:

```text
============================================================
TOTAL QUESTIONS FOUND: 38
============================================================

[1/38] Question 1 saved with ID 1
[2/38] Question 2 saved with ID 2
...
[38/38] Question 38 saved with ID 38

============================================================
IMPORT COMPLETED
============================================================
Total questions saved: 38
```

---

# 🌐 API

The backend API is implemented using Flask.

Main application:

```text
api/app.py
```

The API provides functionality for:

- Loading questions
- Loading individual questions
- Submitting quiz answers
- Serving question images
- Health checking the application

The local API is available at:

```text
http://127.0.0.1:5000
```

---

# 🔍 Answer Evaluation

Answers are evaluated according to the question type.

### Multiple Choice

The selected answer is compared with the expected answer.

### Multiple Select

Selected answers are normalized and compared as a set.

### Text

Text answers are normalized before comparison.

### Number

Numerical answers are normalized before comparison.

The general evaluation process is:

```text
User Answer
     │
     ▼
Normalize
     │
     ▼
Compare
     │
 ┌───┴────┐
 ▼        ▼
Match   No Match
 │        │
 ▼        ▼
Correct   Wrong
```

---

# 🛠️ Development Utilities

The repository includes helper scripts used during development and data processing.

### Database inspection

```powershell
python check_database.py
```

### PDF inspection

```powershell
python inspect_pdf.py
```

### Image extraction

```powershell
python extract_images.py
```

### Option extraction

```powershell
python extract_options.py
```

### Question image cropping

```powershell
python crop_questions.py
```

---

# 🧰 Technology Stack

| Layer | Technology |
|-------|------------|
| Programming Language | Python |
| Backend | Flask |
| Database | SQLite |
| PDF Processing | pypdf |
| DOCX Processing | python-docx |
| Image Processing | Pillow |
| OCR | pytesseract |
| Frontend | HTML5 / CSS3 / JavaScript |
| Version Control | Git |
| Repository Hosting | GitHub |

---

# 📋 Project / Assignment Coverage

## Input Processing

- [x] PDF support
- [x] DOCX support
- [x] JPG support
- [x] JPEG support
- [x] PNG support
- [x] Multi-page document processing
- [x] Original page ordering

## Question Extraction

- [x] Question number detection
- [x] Question text extraction
- [x] Answer-option extraction
- [x] Question type classification
- [x] Source file tracking
- [x] Source page tracking
- [x] Original question ordering

## Image Processing

- [x] Page image extraction
- [x] Question image preservation
- [x] Visual question support
- [x] OCR support

## Database

- [x] SQLite persistence
- [x] Repository layer
- [x] Structured question records
- [x] Answer storage
- [x] Review status
- [x] Review reason

## Frontend

- [x] Interactive quiz
- [x] Question navigation
- [x] Multiple-choice questions
- [x] Multiple-select questions
- [x] Text answers
- [x] Number answers
- [x] Visual questions
- [x] Answer evaluation
- [x] Score calculation
- [x] Correct / wrong / unanswered review
- [x] Test restart

---

# 🔮 Future Improvements

Possible future improvements include:

- Automated unit tests
- Integration tests
- Improved OCR preprocessing
- More robust answer-option detection
- Extraction confidence scoring
- Additional document formats
- REST API documentation
- OpenAPI / Swagger documentation
- Docker support
- CI/CD integration
- User authentication
- Persistent quiz history
- Multiple quiz sessions
- Online deployment
- Public live demo

---

# 👨‍💻 Author

## Ömer Faruk Mila

Software Engineering Student & Developer

**GitHub:**  
https://github.com/omermla

**Repository:**  
https://github.com/omermla/iq-question-importer

---

# 📌 Project Status

**Status: Completed**

The current repository includes:

- Multi-format question readers
- Question extraction pipeline
- SQLite database
- Extracted question images
- Flask API
- Interactive frontend
- Answer evaluation
- Results and review interface
- Project screenshots
- Installation instructions
- Dependency configuration
- Project documentation

---

# 📄 License

This project was created as a software engineering assignment and demonstration project.
````