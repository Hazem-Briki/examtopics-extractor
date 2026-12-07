
import random
from html import escape

from src.html_generation.html_helpers import (
    normalize_options,
    normalize_images
)


# ============================================================
# RENDER QUESTION
# ============================================================

def render_question(question, randomize_options=False):

    number = str(question.get("number", "Unknown"))

    text = question.get("question_text") or ""

    status = str(
        question.get("extraction_status") or "incomplete"
    ).strip().lower()

    publication_date = question.get("publication_date")

    options = normalize_options(
        question.get("options", [])
    )

    images = normalize_images(
        question.get("images", [])
    )

    url = question.get("url")

    # --------------------------------------------------------
    # RANDOMIZE OPTIONS
    # --------------------------------------------------------

    if randomize_options:
        random.shuffle(options)

    # --------------------------------------------------------
    # QUESTION HEADER
    # --------------------------------------------------------

    question_html = f"""
    <article class="question">

        <div class="question-header">

            <h2>Question {escape(number)}</h2>

            <span class="status status-{escape(status)}">
                {escape(status)}
            </span>

        </div>
    """

    # --------------------------------------------------------
    # PUBLICATION DATE
    # --------------------------------------------------------

    if publication_date:

        question_html += f"""
        <div class="publication-date">
            Publication date: {escape(str(publication_date))}
        </div>
        """

    else:

        question_html += """
        <div class="publication-date">
            Publication date: Not available
        </div>
        """

    # --------------------------------------------------------
    # QUESTION TEXT
    # --------------------------------------------------------

    if str(text).strip():

        question_html += f"""
        <div class="question-text">
            {escape(str(text))}
        </div>
        """

    else:

        question_html += """
        <div class="empty-question">
            Question text is not available.
        </div>
        """

    # --------------------------------------------------------
    # IMAGES
    # --------------------------------------------------------

    for image_url in images:

        question_html += f"""
        <div class="question-image">

            <img
                src="{escape(image_url)}"
                alt="Question {escape(number)}"
                loading="lazy"
            >

        </div>
        """

    # --------------------------------------------------------
    # OPTIONS
    # --------------------------------------------------------

    if options:

        question_html += '<div class="options">'

        for option in options:

            letter = option["letter"]

            question_html += '<div class="option">'

            # Show original labels only in Static mode.
            if not randomize_options:

                question_html += (
                    f"<strong>{escape(str(letter))}.</strong>"
                )

            question_html += f"""
                <span>{escape(str(option["text"]))}</span>

            </div>
            """

        question_html += "</div>"

    else:

        question_html += """
        <div class="empty-options">
            Options are not available.
        </div>
        """

    # --------------------------------------------------------
    # MISSING INFORMATION
    # --------------------------------------------------------

    if status == "incomplete":

        missing_fields = []

        if not str(text).strip():
            missing_fields.append("Question text")

        if not options:
            missing_fields.append("Options")

        if not publication_date:
            missing_fields.append("Publication date")

        if not url:
            missing_fields.append("Original URL")

        question_html += """
        <div class="missing-information">

            <div class="missing-title">
                Missing information
            </div>

            <ul>
        """

        if missing_fields:

            for field in missing_fields:

                question_html += (
                    f"<li>{escape(field)}</li>"
                )

        else:

            question_html += """
            <li>
                No missing fields detected, but the extraction
                status is still incomplete.
            </li>
            """

        question_html += """
            </ul>

        </div>
        """

    # --------------------------------------------------------
    # ORIGINAL URL
    # --------------------------------------------------------

    if url:

        question_html += f"""
        <div class="source-link">

            <a
                href="{escape(str(url))}"
                target="_blank"
                rel="noopener noreferrer"
            >
                Open original question
            </a>

        </div>
        """

    question_html += "</article>"

    return question_html
