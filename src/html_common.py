
import sys
from pathlib import Path


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


# ============================================================
# HTML GENERATION MODULES
# ============================================================

from src.html_generation.html_helpers import (
    load_json_file,
    get_question_number,
    get_first_value,
    normalize_date,
    normalize_options,
    normalize_images
)

from src.html_generation.question_loader import (
    load_all_questions
)

from src.html_generation.question_renderer import (
    render_question
)

from src.html_generation.html_builder import (
    build_html
)


# ============================================================
# CENTRALIZED CONFIGURATION
# ============================================================

from config.settings import (
    HTML_DIR as OUTPUT_DIR,
    QUESTIONS_PER_PAGE
)


# ============================================================
# PAGE HELPERS
# ============================================================

def get_page_folder(page_number):

    folder = OUTPUT_DIR / f"page_{page_number:03d}"

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    return folder


def get_total_pages(questions):

    return (
        len(questions) + QUESTIONS_PER_PAGE - 1
    ) // QUESTIONS_PER_PAGE
