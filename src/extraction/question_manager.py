
import json
import shutil
from datetime import datetime

from config.settings import (
    QUESTION_IDS_FILE,
    QUESTIONS_FILE
)


# ============================================================
# FILE CONFIGURATION
# ============================================================

OUTPUT_FILE = QUESTIONS_FILE
LEGACY_INPUT_FILE = QUESTION_IDS_FILE


# ============================================================
# JSON HELPERS
# ============================================================

def read_json_file(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(
            f"Expected a JSON list in: {file_path}"
        )

    return data


def write_json_file(file_path, data):

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_file = file_path.with_suffix(
        file_path.suffix + ".tmp"
    )

    with open(temporary_file, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    temporary_file.replace(file_path)


def get_question_number(item):

    number = (
        item.get("question")
        or item.get("question_number")
    )

    return str(number) if number is not None else None


# ============================================================
# MIGRATE TWO JSON FILES INTO ONE
# ============================================================

def migrate_to_single_json():

    print("\n" + "=" * 60)
    print("MIGRATING TO SINGLE QUESTIONS.JSON")
    print("=" * 60)

    if not LEGACY_INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Discovery file not found: {LEGACY_INPUT_FILE}"
        )

    if not OUTPUT_FILE.exists():
        raise FileNotFoundError(
            f"Extraction file not found: {OUTPUT_FILE}"
        )

    discovery_data = read_json_file(LEGACY_INPUT_FILE)
    extraction_data = read_json_file(OUTPUT_FILE)

    print(f"Discovery records: {len(discovery_data)}")
    print(f"Extraction records: {len(extraction_data)}")

    # --------------------------------------------------------
    # Create backups before modifying anything
    # --------------------------------------------------------

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    discovery_backup = LEGACY_INPUT_FILE.with_name(
        f"{LEGACY_INPUT_FILE.stem}_{timestamp}.bak.json"
    )

    extraction_backup = OUTPUT_FILE.with_name(
        f"{OUTPUT_FILE.stem}_{timestamp}.bak.json"
    )

    shutil.copy2(LEGACY_INPUT_FILE, discovery_backup)
    shutil.copy2(OUTPUT_FILE, extraction_backup)

    print("\nBackups created:")
    print(f"- {discovery_backup.name}")
    print(f"- {extraction_backup.name}")

    # --------------------------------------------------------
    # Load existing extracted records first
    # --------------------------------------------------------

    merged_questions = {}

    for item in extraction_data:

        question_number = get_question_number(item)

        if question_number is None:
            print("WARNING: Skipping extraction record without question number.")
            continue

        if question_number in merged_questions:
            raise ValueError(
                f"Duplicate question number in questions.json: {question_number}"
            )

        record = item.copy()

        record["question"] = int(question_number)

        merged_questions[question_number] = record

    # --------------------------------------------------------
    # Merge discovery records
    # --------------------------------------------------------

    for item in discovery_data:

        question_number = get_question_number(item)

        if question_number is None:
            print("WARNING: Skipping discovery record without question number.")
            continue

        question_id = (
            item.get("id")
            or item.get("question_id")
        )

        url = item.get("url")

        # Existing extracted record
        if question_number in merged_questions:

            existing = merged_questions[question_number]

            # Only fill missing IDs and URLs.
            # Never overwrite existing values during migration.
            if not existing.get("id") and question_id:
                existing["id"] = str(question_id)

            if not existing.get("url") and url:
                existing["url"] = url

        # New question found during discovery
        else:

            merged_questions[question_number] = {
                "question": int(question_number),
                "id": str(question_id) if question_id else None,
                "url": url,
                "discovery_status": (
                    "found" if question_id and url else "missing"
                ),
                "extraction_status": "not_started"
            }

    # --------------------------------------------------------
    # Normalize discovery status
    # --------------------------------------------------------

    for record in merged_questions.values():

        if record.get("id") and record.get("url"):
            record["discovery_status"] = "found"
        else:
            record["discovery_status"] = "missing"

        record.setdefault(
            "extraction_status",
            "not_started"
        )

    # --------------------------------------------------------
    # Sort and validate
    # --------------------------------------------------------

    sorted_questions = sorted(
        merged_questions.values(),
        key=lambda item: int(item["question"])
    )

    question_numbers = [
        str(item["question"])
        for item in sorted_questions
    ]

    if len(question_numbers) != len(set(question_numbers)):
        raise ValueError(
            "Migration validation failed: duplicate question numbers."
        )

    valid_url_count = sum(
        1 for item in sorted_questions
        if item.get("id") and item.get("url")
    )

    missing_url_count = len(sorted_questions) - valid_url_count

    # --------------------------------------------------------
    # Save combined JSON atomically
    # --------------------------------------------------------

    write_json_file(
        OUTPUT_FILE,
        sorted_questions
    )

    # --------------------------------------------------------
    # Final verification
    # --------------------------------------------------------

    verification_data = read_json_file(OUTPUT_FILE)

    if len(verification_data) != len(sorted_questions):
        raise ValueError(
            "Migration verification failed: record count mismatch."
        )

    print("\n" + "=" * 60)
    print("MIGRATION COMPLETED")
    print("=" * 60)

    print(f"Total questions: {len(verification_data)}")
    print(f"Questions with valid IDs/URLs: {valid_url_count}")
    print(f"Questions missing IDs/URLs: {missing_url_count}")
    print(f"Output file: {OUTPUT_FILE}")


# ============================================================
# LOAD QUESTION IDS FROM SINGLE JSON
# ============================================================

def load_question_ids():

    if not OUTPUT_FILE.exists():
        raise FileNotFoundError(
            f"Questions file not found: {OUTPUT_FILE}"
        )

    data = read_json_file(OUTPUT_FILE)

    print(f"Total questions in database: {len(data)}")

    valid_questions = []
    missing_questions = []

    for item in data:

        question_number = get_question_number(item)

        question_id = item.get("id")
        url = item.get("url")

        if not question_id or not url:
            missing_questions.append(question_number)
            continue

        valid_questions.append({
            "question": int(question_number),
            "id": str(question_id),
            "url": url
        })

    print(f"Questions with valid URLs: {len(valid_questions)}")
    print(f"Questions missing IDs/URLs: {len(missing_questions)}")

    if missing_questions:
        print(f"Missing question numbers: {missing_questions}")

    return valid_questions


# ============================================================
# LOAD EXISTING QUESTIONS
# ============================================================

def load_existing_questions():

    if not OUTPUT_FILE.exists():
        print("No existing questions.json found. Starting fresh.")
        return {}

    data = read_json_file(OUTPUT_FILE)

    existing = {}

    for item in data:

        question_number = get_question_number(item)

        if question_number is not None:
            existing[question_number] = item

    print(f"Existing questions: {len(existing)}")

    return existing


# ============================================================
# SAVE QUESTIONS
# ============================================================

def save_questions(existing_questions):

    sorted_questions = sorted(
        existing_questions.values(),
        key=lambda item: int(item.get("question", 0))
    )

    write_json_file(
        OUTPUT_FILE,
        sorted_questions
    )


# ============================================================
# MERGE NEW EXTRACTION DATA WITH EXISTING DATA
# ============================================================

def merge_question_data(old, new, retry_attempted=False):

    merged = old.copy()

    merged["question"] = new["question"]

    # Update ID and URL only when new values are available.
    if new.get("id"):
        merged["id"] = str(new["id"])

    if new.get("url"):
        merged["url"] = new["url"]

    # Preserve extracted fields when new extraction data is empty.
    for field in (
        "question_text",
        "options",
        "images",
        "content_type",
        "publication_date"
    ):

        if field in new and new[field] not in (None, "", []):
            merged[field] = new[field]

    merged["discovery_status"] = (
        "found" if merged.get("id") and merged.get("url")
        else "missing"
    )

    merged["retry_attempted"] = (
        old.get("retry_attempted", False) or retry_attempted
    )

    from src.extraction.question_parser import classify_question

    classification = classify_question(
        merged.get("question_text", ""),
        merged.get("options", []),
        merged.get("images", [])
    )

    merged.update(classification)

    if new.get("error"):
        merged["error"] = new["error"]
    else:
        merged.pop("error", None)

    return merged


# ============================================================
# SELECT QUESTIONS TO PROCESS
# ============================================================

def select_questions_to_process(
    questions_to_process,
    existing_questions
):

    pending_questions = []

    complete_count = 0
    review_count = 0
    incomplete_count = 0
    new_count = 0

    for question in questions_to_process:

        key = str(question["question"])

        if key not in existing_questions:

            pending_questions.append({
                "question_data": question,
                "is_retry": False
            })

            new_count += 1
            continue

        existing = existing_questions[key]

        status = str(
            existing.get("extraction_status", "")
        ).strip().lower()

        if status == "complete":

            complete_count += 1
            continue

        if status == "review_required":

            review_count += 1
            continue

        if status in ("incomplete", "not_started", ""):

            pending_questions.append({
                "question_data": question,
                "is_retry": status != "not_started"
            })

            incomplete_count += 1
            continue

        # Unknown statuses are retried.
        pending_questions.append({
            "question_data": question,
            "is_retry": True
        })

        incomplete_count += 1

    return {
        "pending_questions": pending_questions,
        "complete_count": complete_count,
        "review_count": review_count,
        "already_retried_count": 0,
        "retry_count": incomplete_count,
        "new_count": new_count
    }
