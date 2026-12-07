
from html import escape
from pathlib import Path

from src.html_generation.question_renderer import render_question


# ============================================================
# CSS CONFIGURATION
# ============================================================

CSS_FILE = (
    Path(__file__).resolve().parent
    / "templates"
    / "style.css"
)


# ============================================================
# LOAD CSS
# ============================================================

def load_css():

    if not CSS_FILE.exists():

        raise FileNotFoundError(
            f"CSS file not found: {CSS_FILE}"
        )

    with open(CSS_FILE, "r", encoding="utf-8") as file:
        return file.read()


# ============================================================
# BUILD HTML DOCUMENT
# ============================================================

def build_html(questions, title, randomize=False):

    question_blocks = []

    for question in questions:

        question_blocks.append(
            render_question(
                question,
                randomize_options=randomize
            )
        )

    content = "\n".join(question_blocks)

    css = load_css()

    # Shuffle questions in the browser on every page load.
    shuffle_script = ""

    if randomize:

        shuffle_script = """
        <script>
        document.addEventListener("DOMContentLoaded", function () {

            const container = document.querySelector(".container");

            if (!container) {
                return;
            }

            const questions = Array.from(
                container.querySelectorAll(".question")
            );

            // Fisher-Yates shuffle
            for (let i = questions.length - 1; i > 0; i--) {

                const j = Math.floor(Math.random() * (i + 1));

                [questions[i], questions[j]] =
                    [questions[j], questions[i]];
            }

            // Reinsert questions in shuffled order.
            questions.forEach(function (question) {
                container.appendChild(question);
            });

        });
        </script>
        """

    return f"""<!DOCTYPE html>

<html lang="en">

<head>

    <meta charset="UTF-8">

    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>{escape(title)}</title>

    <style>

        {css}

    </style>

</head>

<body>

    <div class="container">

        <h1>{escape(title)}</h1>

        {content}

    </div>

    {shuffle_script}

</body>

</html>
"""
