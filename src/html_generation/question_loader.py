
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

from config.settings import (
    QUESTION_IDS_FILE as MASTER_FILE,
    QUESTIONS_FILE as EXTRACTED_FILE
)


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
# LOAD AND MERGE QUESTIONS
# ============================================================

def load_all_questions():

    master_questions = load_json_file(MASTER_FILE)

    extracted_questions = load_json_file(EXTRACTED_FILE)

    print(f"Master JSON records: {len(master_questions)}")
    print(f"Extracted JSON records: {len(extracted_questions)}")

    # Index extracted questions by question number.
    extracted_by_number = {}

    for question in extracted_questions:

        number = get_question_number(question)

        if number is not None:
            extracted_by_number[str(number)] = question

    all_questions = []

    # Preserve original master JSON order.
    for index, master_question in enumerate(master_questions):

        number = get_question_number(master_question)

        if number is None:
            number = index + 1

        number = str(number)

        extracted = extracted_by_number.get(number, {})

        # Start with the master record.
        merged = dict(master_question)

        # Merge extracted data.
        merged.update(extracted)

        merged["number"] = number

        # ----------------------------------------------------
        # QUESTION ID
        # ----------------------------------------------------

        merged["id"] = get_first_value(
            extracted.get("id"),
            extracted.get("question_id"),
            master_question.get("id"),
            master_question.get("question_id")
        )

        # ----------------------------------------------------
        # URL
        # ----------------------------------------------------

        merged["url"] = get_first_value(
            extracted.get("url"),
            master_question.get("url")
        )

        # ----------------------------------------------------
        # QUESTION TEXT
        # ----------------------------------------------------

        merged["question_text"] = get_first_value(
            extracted.get("question_text"),
            master_question.get("question_text"),
            ""
        )

        # ----------------------------------------------------
        # OPTIONS
        # ----------------------------------------------------

        merged["options"] = get_first_value(
            extracted.get("options"),
            master_question.get("options"),
            []
        )

        # ----------------------------------------------------
        # IMAGES
        # ----------------------------------------------------

        merged["images"] = get_first_value(
            extracted.get("images"),
            master_question.get("images"),
            []
        )

        # ----------------------------------------------------
        # PUBLICATION DATE
        # ----------------------------------------------------

        merged["publication_date"] = get_first_value(
            normalize_date(extracted),
            normalize_date(master_question)
        )

        # ----------------------------------------------------
        # EXTRACTION STATUS
        # ----------------------------------------------------

        status = get_first_value(
            extracted.get("extraction_status"),
            extracted.get("status"),
            master_question.get("extraction_status"),
            master_question.get("status"),
            "incomplete"
        )

        status = str(status).strip().lower()

        if status == "completed":
            status = "complete"

        status = status.replace(" ", "_")

        merged["extraction_status"] = status

        all_questions.append(merged)

    print(f"Total questions prepared: {len(all_questions)}")

    return all_questions
