
import sys
import time

from pathlib import Path
from ddgs import DDGS


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


# ============================================================
# IMPORTS
# ============================================================

from config.settings import REQUEST_DELAY

from src.extraction.question_downloader import (
    create_session,
    download_question
)

from src.extraction.question_manager import (
    load_question_ids,
    load_existing_questions,
    save_questions,
    merge_question_data,
    select_questions_to_process
)

from src.discovery.search_examtopics import search_question


# ============================================================
# FIND USED QUESTION IDS
# ============================================================

def get_used_ids(existing_questions):

    return {
        str(item["id"])
        for item in existing_questions.values()
        if item.get("id")
    }


# ============================================================
# RECOVER QUESTION ID AFTER 404
# ============================================================

def recover_question_id(question, existing_questions):

    question_number = question["question"]
    old_id = str(question["id"])

    print("\n" + "-" * 60)
    print(f"404 RECOVERY - QUESTION {question_number}")
    print("-" * 60)

    used_ids = get_used_ids(existing_questions)

    print(f"Invalid ID: {old_id}")
    print("Searching for an alternative ID...")

    try:

        with DDGS() as ddgs:

            result = search_question(
                ddgs,
                question_number,
                used_ids,
                current_id=None
            )

    except Exception as error:

        print(f"Recovery search failed: {error}")
        return None

    if not result:

        print(
            f"No alternative ID found for Question {question_number}."
        )

        return None

    new_id = str(result["id"])

    # Final protection against duplicate IDs.
    if new_id in used_ids:

        print(
            f"Rejected ID {new_id}: already assigned to another question."
        )

        return None

    print("Alternative ID found:")
    print(f"Old ID: {old_id}")
    print(f"New ID: {new_id}")
    print(f"New URL: {result['url']}")

    return result


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("EXAMTOPICS - SMART QUESTION EXTRACTION")
    print("=" * 60)

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    questions_to_process = load_question_ids()
    existing_questions = load_existing_questions()

    selection = select_questions_to_process(
        questions_to_process,
        existing_questions
    )

    pending_questions = selection["pending_questions"]

    # --------------------------------------------------------
    # INITIAL CHECK
    # --------------------------------------------------------

    print("\n" + "=" * 60)
    print("INITIAL CHECK")
    print("=" * 60)

    print(f"Already complete: {selection['complete_count']}")
    print(f"Awaiting manual review: {selection['review_count']}")
    print(f"New questions: {selection['new_count']}")

    print(
        "Incomplete questions eligible for retry: "
        f"{selection['retry_count']}"
    )

    print(f"Questions to process: {len(pending_questions)}")

    if not pending_questions:

        print("\nNothing needs extraction.")
        return

    # --------------------------------------------------------
    # EXTRACTION
    # --------------------------------------------------------

    session = create_session()

    total = len(pending_questions)

    try:

        for index, item in enumerate(pending_questions, start=1):

            question = item["question_data"]
            is_retry = item["is_retry"]

            question_number = question["question"]
            key = str(question_number)

            print("\n" + "-" * 60)
            print(f"Progress: {index}/{total}")

            if is_retry:
                print(f"RETRY: Question {question_number}")
            else:
                print(f"NEW: Question {question_number}")

            print("-" * 60)

            # ------------------------------------------------
            # FIRST EXTRACTION ATTEMPT
            # ------------------------------------------------

            new_data = download_question(
                session,
                question
            )

            # ------------------------------------------------
            # RECOVER IF THE URL RETURNS 404
            # ------------------------------------------------

            if new_data.get("error_type") == "not_found":

                alternative = recover_question_id(
                    question,
                    existing_questions
                )

                if alternative:

                    # Update the question used by the downloader.
                    question["id"] = alternative["id"]
                    question["url"] = alternative["url"]

                    # Update the central database.
                    old_record = existing_questions.get(key, {})

                    old_record["id"] = alternative["id"]
                    old_record["url"] = alternative["url"]
                    old_record["discovery_status"] = "found"

                    old_record.pop("error", None)
                    old_record.pop("error_type", None)
                    old_record.pop("http_status", None)

                    existing_questions[key] = old_record

                    # Save the corrected ID before retrying.
                    save_questions(existing_questions)

                    print(
                        f"\nRetrying Question {question_number} "
                        f"with ID {alternative['id']}..."
                    )

                    # Only one retry with the alternative ID.
                    new_data = download_question(
                        session,
                        question
                    )

            # ------------------------------------------------
            # MERGE AND SAVE
            # ------------------------------------------------

            old_data = existing_questions.get(key, {})

            merged_data = merge_question_data(
                old_data,
                new_data,
                retry_attempted=is_retry
            )

            # Preserve HTTP diagnostic information.
            if "http_status" in new_data:
                merged_data["http_status"] = new_data["http_status"]
            else:
                merged_data.pop("http_status", None)

            if "error_type" in new_data:
                merged_data["error_type"] = new_data["error_type"]
            else:
                merged_data.pop("error_type", None)

            existing_questions[key] = merged_data

            # Save after every question.
            save_questions(existing_questions)

            print(
                f"Saved Question {question_number}: "
                f"status={merged_data['extraction_status']}, "
                f"ID={merged_data.get('id')}, "
                f"HTTP={merged_data.get('http_status', 'N/A')}"
            )

            if index < total:
                time.sleep(REQUEST_DELAY)

    finally:

        session.close()

    # --------------------------------------------------------
    # FINAL STATISTICS
    # --------------------------------------------------------

    all_results = list(existing_questions.values())

    final_complete = sum(
        1 for q in all_results
        if q.get("extraction_status") == "complete"
    )

    final_review = sum(
        1 for q in all_results
        if q.get("extraction_status") == "review_required"
    )

    final_incomplete = sum(
        1 for q in all_results
        if q.get("extraction_status") == "incomplete"
    )

    final_dates = sum(
        1 for q in all_results
        if q.get("publication_date")
    )

    final_retried = sum(
        1 for q in all_results
        if q.get("retry_attempted", False)
    )

    final_missing_urls = sum(
        1 for q in all_results
        if not q.get("id") or not q.get("url")
    )

    final_404 = sum(
        1 for q in all_results
        if q.get("http_status") == 404
    )

    print("\n" + "=" * 60)
    print("EXTRACTION SUMMARY")
    print("=" * 60)

    print(f"Total questions in JSON: {len(all_results)}")
    print(f"Complete: {final_complete}")
    print(f"Review required: {final_review}")
    print(f"Incomplete: {final_incomplete}")
    print(f"Questions with publication date: {final_dates}")
    print(f"Questions with missing IDs/URLs: {final_missing_urls}")
    print(f"Questions still returning 404: {final_404}")
    print(f"Retry already used: {final_retried}")

    print("\nExtraction completed.")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
