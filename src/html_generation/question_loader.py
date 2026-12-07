
import sys
from pathlib import Path


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


# ============================================================
# CONFIGURATION
# ============================================================

from config.settings import QUESTIONS_FILE


# ============================================================
# HELPERS
# ============================================================

from src.html_generation.html_helpers import (
    load_json_file,
    get_question_number,
    get_first_value,
    normalize_date
)


# ============================================================
# LOAD QUESTIONS
# ============================================================

def load_all_questions():

    questions = load_json_file(QUESTIONS_FILE)

    print(f"Questions JSON records: {len(questions)}")

    all_questions = []

    for index, question in enumerate(questions):

        # Preserve the original record.
        merged = dict(question)

        number = get_question_number(question)

        if number is None:
            number = index + 1

        merged["number"] = str(number)

        # ----------------------------------------------------
        # QUESTION ID
        # ----------------------------------------------------

        merged["id"] = get_first_value(
            question.get("id"),
            question.get("question_id")
        )

        # ----------------------------------------------------
        # URL
        # ----------------------------------------------------

        merged["url"] = question.get("url")

        # ----------------------------------------------------
        # QUESTION TEXT
        # ----------------------------------------------------

        merged["question_text"] = (
            question.get("question_text") or ""
        )

        # ----------------------------------------------------
        # OPTIONS
        # ----------------------------------------------------

        merged["options"] = (
            question.get("options") or []
        )

        # ----------------------------------------------------
        # IMAGES
        # ----------------------------------------------------

        merged["images"] = (
            question.get("images") or []
        )

        # ----------------------------------------------------
        # PUBLICATION DATE
        # ----------------------------------------------------

        merged["publication_date"] = normalize_date(question)

        # ----------------------------------------------------
        # EXTRACTION STATUS
        # ----------------------------------------------------

        status = get_first_value(
            question.get("extraction_status"),
            question.get("status"),
            "incomplete"
        )

        status = str(status).strip().lower()

        if status == "completed":
            status = "complete"

        merged["extraction_status"] = status.replace(" ", "_")

        all_questions.append(merged)

    print(f"Total questions prepared: {len(all_questions)}")

    return all_questions
