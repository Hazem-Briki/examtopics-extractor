
import random

from src.html_common import (
    QUESTIONS_PER_PAGE,
    build_html,
    get_page_folder,
    get_total_pages
)


# ============================================================
# GENERATE PROGRESSIVE HTML PAGES
# ============================================================

def generate_progressive(questions):

    total_pages = get_total_pages(questions)

    print("\nGenerating PROGRESSIVE pages...")

    for page_index in range(total_pages):

        end = (page_index + 1) * QUESTIONS_PER_PAGE

        # Include all questions up to the current page.
        progressive_questions = list(questions[:end])

        # Randomize question order.
        random.shuffle(progressive_questions)

        page_number = page_index + 1

        folder = get_page_folder(page_number)

        html = build_html(
            progressive_questions,
            f"Progressive Questions - Page {page_number}",
            randomize=True
        )

        output_file = folder / "progressive.html"

        output_file.write_text(html, encoding="utf-8")

        print(f"Created: {output_file}")
