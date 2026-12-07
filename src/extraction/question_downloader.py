
import requests

from bs4 import BeautifulSoup

from config.settings import (
    REQUEST_TIMEOUT,
    USER_AGENT
)

from src.extraction.question_parser import (
    extract_question_text,
    extract_options,
    extract_images,
    extract_publication_date,
    classify_question
)


# ============================================================
# HTTP SESSION
# ============================================================

HEADERS = {
    "User-Agent": USER_AGENT
}


def create_session():

    session = requests.Session()
    session.headers.update(HEADERS)

    return session


# ============================================================
# DOWNLOAD AND EXTRACT ONE QUESTION
# ============================================================

def download_question(session, question):

    question_number = question["question"]
    question_id = question["id"]
    url = question["url"]

    print(f"Extracting Question {question_number}...")

    try:

        response = session.get(
            url,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        question_text = extract_question_text(soup)
        options = extract_options(soup)
        images = extract_images(soup, url)
        publication_date = extract_publication_date(soup)

        classification = classify_question(
            question_text,
            options,
            images
        )

        result = {
            "question": question_number,
            "id": question_id,
            "url": url,
            "question_text": question_text,
            "options": options,
            "images": images,
            "publication_date": publication_date,
            "content_type": classification["content_type"],
            "extraction_status": classification["extraction_status"],
            "http_status": response.status_code
        }

        print(
            f"Question {question_number}: "
            f"options={len(options)}, "
            f"images={len(images)}, "
            f"date={publication_date}, "
            f"status={result['extraction_status']}"
        )

        return result

    except requests.RequestException as error:

        response = getattr(error, "response", None)

        http_status = (
            response.status_code
            if response is not None
            else None
        )

        if http_status == 404:
            error_type = "not_found"
            print(
                f"404 ERROR: Question {question_number} "
                f"URL not found. ID may be incorrect."
            )

        elif http_status is not None:
            error_type = "http_error"
            print(
                f"HTTP ERROR {http_status}: {error}"
            )

        else:
            error_type = "connection_error"
            print(
                f"CONNECTION ERROR: {error}"
            )

        return {
            "question": question_number,
            "id": question_id,
            "url": url,
            "question_text": "",
            "options": [],
            "images": [],
            "publication_date": None,
            "content_type": "unknown",
            "extraction_status": "incomplete",
            "http_status": http_status,
            "error_type": error_type,
            "error": str(error)
        }
