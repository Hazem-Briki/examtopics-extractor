
from pathlib import Path

# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = PROJECT_DIR / "config"
SRC_DIR = PROJECT_DIR / "src"
DATA_DIR = PROJECT_DIR / "downloaded_questions"
HTML_DIR = PROJECT_DIR / "html"
LOG_DIR = PROJECT_DIR / "logs"


# ============================================================
# EXAM CONFIGURATION
# ============================================================

EXAM_NAME = "CCAR-P"
EXAM_PROVIDER = "Anthropic"
TOPIC_NUMBER = 1

START_QUESTION = 1
TOTAL_QUESTIONS = 164


# ============================================================
# EXAMTOPICS URL
# ============================================================

EXAMTOPICS_BASE_URL = (
    "https://www.examtopics.com/discussions/anthropic/view/"
)


def build_question_url(question_id, question_number):
    return (
        f"{EXAMTOPICS_BASE_URL}"
        f"{question_id}-exam-{EXAM_NAME.lower()}"
        f"-topic-{TOPIC_NUMBER}"
        f"-question-{question_number}-discussion/"
    )


# ============================================================
# JSON FILES
# ============================================================

QUESTION_IDS_FILE = DATA_DIR / "question_ids_source.json"
QUESTIONS_FILE = DATA_DIR / "questions.json"


# ============================================================
# EXTRACTION SETTINGS
# ============================================================

REQUEST_DELAY = 3
REQUEST_TIMEOUT = 30

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/158.0.0.0 Safari/537.36"
)


# ============================================================
# HTML GENERATION SETTINGS
# ============================================================

QUESTIONS_PER_PAGE = 20
