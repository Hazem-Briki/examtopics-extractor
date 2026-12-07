
import json
import re
import sys
import time
from pathlib import Path

from ddgs import DDGS

# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


# ============================================================
# IMPORTS
# ============================================================

from config.settings import (
    QUESTIONS_FILE,
    TOTAL_QUESTIONS,
    START_QUESTION,
    REQUEST_DELAY,
    build_question_url,
)

from src.extraction.question_downloader import (
    create_session,
    download_question,
)


# ============================================================
# SEARCH CONFIGURATION
# ============================================================

SEARCH_TIMEOUT = 8


class SearchUnavailableError(Exception):
    pass


# ============================================================
# LOAD AND SAVE QUESTIONS
# ============================================================

def load_questions():

    if not QUESTIONS_FILE.exists():
        return []

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_questions(questions):

    QUESTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = QUESTIONS_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(questions, file, indent=4, ensure_ascii=False)

    temp_file.replace(QUESTIONS_FILE)


# ============================================================
# ENSURE ALL QUESTION RECORDS EXIST
# ============================================================

def ensure_question_records(questions):

    existing_numbers = {
        int(item["question"])
        for item in questions
        if item.get("question") is not None
    }

    created = 0

    for number in range(
        START_QUESTION,
        START_QUESTION + TOTAL_QUESTIONS
    ):

        if number not in existing_numbers:

            questions.append({
                "question": number,
                "id": None,
                "url": None,
                "discovery_status": "missing",
                "extraction_status": "not_started",
            })

            created += 1

    questions.sort(key=lambda item: int(item["question"]))

    print(f"Expected questions: {TOTAL_QUESTIONS}")
    print(f"Existing question numbers: {len(existing_numbers)}")
    print(f"Missing records created: {created}")

    return questions


# ============================================================
# VALIDATE DISCUSSION URL
# ============================================================

def is_valid_discussion(item):

    question_number = item.get("question")
    question_id = item.get("id")
    url = item.get("url")

    if not question_number or not question_id or not url:
        return False

    pattern = (
        rf"/{re.escape(str(question_id))}-exam-"
        rf".*-question-{question_number}-discussion/"
    )

    return bool(re.search(pattern, url))


# ============================================================
# EXTRACT DISCUSSION ID FROM SEARCH RESULT
# ============================================================

def extract_discussion(text):

    if not text:
        return None

    match = re.search(
        r"/discussions/[^/]+/view/(\d+)-exam-[^/]+-topic-\d+-question-(\d+)-discussion/",
        text,
        re.IGNORECASE,
    )

    if not match:
        return None

    return {
        "id": match.group(1),
        "question": int(match.group(2)),
    }


# ============================================================
# SEARCH FOR A QUESTION
# ============================================================

def search_question(ddgs, question_number, used_ids, current_id=None):

    queries = [
        (
            f'site:examtopics.com/discussions/anthropic/view/ '
            f'"question-{question_number}-discussion"'
        ),
        f"ExamTopics {question_number} CCAR-P discussion",
    ]

    for query in queries:

        try:

            results = ddgs.text(query, max_results=10)

            for result in results:

                text = (
                    result.get("href", "")
                    + " "
                    + result.get("title", "")
                )

                discussion = extract_discussion(text)

                if not discussion:
                    continue

                if discussion["question"] != question_number:
                    continue

                question_id = discussion["id"]

                if question_id in used_ids:
                    continue

                if current_id and question_id == str(current_id):
                    continue

                return {
                    "id": question_id,
                    "url": build_question_url(
                        question_id,
                        question_number,
                    ),
                }

        except Exception as error:

            message = str(error).lower()

            if "no results found" in message:
                print("No results for this search query.")
                continue

            print(f"Search unavailable: {error}")
            raise SearchUnavailableError from error

        time.sleep(REQUEST_DELAY)

    return None


# ============================================================
# DISCOVER MISSING IDS AND URLS
# ============================================================

def discover_questions(questions, ddgs):

    used_ids = {
        str(item["id"])
        for item in questions
        if item.get("id")
    }

    pending = [
        item for item in questions
        if not is_valid_discussion(item)
    ]

    print(f"\nQuestions requiring discovery: {len(pending)}")

    discovered = 0
    failed = 0
    search_stopped = False

    for item in pending:

        number = int(item["question"])

        print(f"\nSearching question {number}...")

        current_id = item.get("id")

        available_ids = used_ids.copy()

        if current_id:
            available_ids.discard(str(current_id))

        try:

            result = search_question(
                ddgs,
                number,
                available_ids,
                current_id,
            )

        except SearchUnavailableError:

            item["discovery_status"] = "search_unavailable"
            save_questions(questions)

            search_stopped = True

            print(
                "Stopping discovery because the search service "
                "is unavailable. Continuing to extraction."
            )

            break

        if result:

            if current_id:
                used_ids.discard(str(current_id))

            item["id"] = result["id"]
            item["url"] = result["url"]
            item["discovery_status"] = "found"

            used_ids.add(str(result["id"]))

            discovered += 1

            print(f"Found ID: {result['id']}")

        else:

            item["discovery_status"] = "not_found"
            failed += 1

            print("No valid discussion found.")

        save_questions(questions)

    print("\nDISCOVERY SUMMARY")
    print(f"New IDs discovered: {discovered}")
    print(f"Questions not found: {failed}")

    if search_stopped:
        print("Remaining discovery searches skipped due to timeout.")

    return questions


# ============================================================
# EXTRACT ALL QUESTIONS WITH VALID URLS
# ============================================================

def extract_questions(questions, ddgs, session):

    pending = [
        item for item in questions
        if is_valid_discussion(item)
        and item.get("extraction_status") in (
            "incomplete",
            "not_started",
        )
    ]

    print(f"\nQuestions requiring extraction: {len(pending)}")

    extracted = 0
    incomplete = 0
    recovered = 0

    for item in pending:

        number = int(item["question"])

        result = download_question(session, item)

        # ----------------------------------------------------
        # RECOVER FROM HTTP 404
        # ----------------------------------------------------

        if result.get("error_type") == "not_found":

            print(
                f"Searching for an alternative ID "
                f"for question {number}..."
            )

            old_id = str(item["id"])

            used_ids = {
                str(other["id"])
                for other in questions
                if other.get("id")
                and int(other["question"]) != number
            }

            try:

                alternative = search_question(
                    ddgs,
                    number,
                    used_ids,
                    old_id,
                )

            except SearchUnavailableError:

                alternative = None
                print("Alternative ID search unavailable.")

            if alternative:

                print(f"Alternative ID found: {alternative['id']}")

                item["id"] = alternative["id"]
                item["url"] = alternative["url"]
                item["discovery_status"] = "found"

                save_questions(questions)

                result = download_question(session, item)
                recovered += 1

            else:

                print(
                    f"No alternative ID found for question {number}."
                )

        # ----------------------------------------------------
        # UPDATE EXISTING JSON RECORD
        # ----------------------------------------------------

        item.update(result)

        save_questions(questions)

        if item.get("extraction_status") == "complete":
            extracted += 1
        else:
            incomplete += 1

        time.sleep(REQUEST_DELAY)

    print("\nEXTRACTION SUMMARY")
    print(f"Completed questions: {extracted}")
    print(f"Incomplete questions: {incomplete}")
    print(f"Alternative IDs recovered: {recovered}")

    return questions


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("EXAMTOPICS - DISCOVERY AND EXTRACTION")
    print("=" * 60)

    questions = load_questions()

    print(f"Total records loaded: {len(questions)}")

    questions = ensure_question_records(questions)
    save_questions(questions)

    with DDGS(timeout=SEARCH_TIMEOUT) as ddgs:

        questions = discover_questions(questions, ddgs)

        session = create_session()

        try:

            questions = extract_questions(
                questions,
                ddgs,
                session,
            )

        finally:
            session.close()

    print("\n" + "=" * 60)
    print("DISCOVERY AND EXTRACTION COMPLETED")
    print(f"Total records: {len(questions)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
