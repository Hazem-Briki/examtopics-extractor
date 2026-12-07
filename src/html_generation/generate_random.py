
import random

from src.html_common import (
    QUESTIONS_PER_PAGE,
    build_html,
    get_page_folder,
    get_total_pages
)


# ============================================================
# GENERATE RANDOM HTML PAGES
# ============================================================

def generate_random(questions):

    total_pages = get_total_pages(questions)

    print("\nGenerating RANDOM pages...")

    for page_index in range(total_pages):

        start = page_index * QUESTIONS_PER_PAGE
        end = start + QUESTIONS_PER_PAGE

        page_questions = list(questions[start:end])

        # Randomize question order within each page.
        random.shuffle(page_questions)

        page_number = page_index + 1

        folder = get_page_folder(page_number)

        html = build_html(
            page_questions,
            f"Random Questions - Page {page_number}",
            randomize=True
        )

        output_file = folder / "random.html"

        output_file.write_text(html, encoding="utf-8")

        print(f"Created: {output_file}")
