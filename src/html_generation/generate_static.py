
from src.html_common import (
    QUESTIONS_PER_PAGE,
    build_html,
    get_page_folder,
    get_total_pages
)


# ============================================================
# GENERATE STATIC HTML PAGES
# ============================================================

def generate_static(questions):

    total_pages = get_total_pages(questions)

    print("\nGenerating STATIC pages...")

    for page_index in range(total_pages):

        start = page_index * QUESTIONS_PER_PAGE
        end = start + QUESTIONS_PER_PAGE

        page_questions = questions[start:end]
        page_number = page_index + 1

        folder = get_page_folder(page_number)

        html = build_html(
            page_questions,
            f"Static Questions - Page {page_number}",
            randomize=False
        )

        output_file = folder / "static.html"

        output_file.write_text(html, encoding="utf-8")

        print(f"Created: {output_file}")
