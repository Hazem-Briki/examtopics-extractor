
import json


# ============================================================
# JSON LOADING
# ============================================================

def load_json_file(file_path):
    """Load questions from a JSON file."""

    if not file_path.exists():
        return []

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        return data

    if isinstance(data, dict):

        for key in ("questions", "data", "items"):

            if isinstance(data.get(key), list):
                return data[key]

    return []


# ============================================================
# QUESTION NUMBER
# ============================================================

def get_question_number(question):

    return (
        question.get("number")
        or question.get("question")
        or question.get("question_number")
        or question.get("questionNumber")
    )


# ============================================================
# GENERAL VALUE HANDLING
# ============================================================

def get_first_value(*values):
    """
    Return the first available value.

    Empty strings, lists, and dictionaries are ignored.
    """

    for value in values:

        if value is None or value == "":
            continue

        if isinstance(value, (list, dict)) and not value:
            continue

        return value

    return None


# ============================================================
# DATE HANDLING
# ============================================================

def normalize_date(question):
    """Check different possible publication date field names."""

    return get_first_value(
        question.get("publication_date"),
        question.get("published_date"),
        question.get("date_published"),
        question.get("published_at"),
        question.get("question_date"),
        question.get("date")
    )


# ============================================================
# OPTIONS NORMALIZATION
# ============================================================

def normalize_options(options):

    normalized = []

    if not options:
        return normalized

    # Dictionary format:
    # {"A": "Option 1", "B": "Option 2"}

    if isinstance(options, dict):

        for letter, value in options.items():

            if isinstance(value, dict):

                option_text = (
                    value.get("text")
                    or value.get("option")
                    or value.get("value")
                    or ""
                )

            else:

                option_text = str(value)

            normalized.append({
                "letter": str(letter).replace(".", "").strip(),
                "text": str(option_text)
            })

    # List format:
    # [{"letter": "A", "text": "Option 1"}]

    elif isinstance(options, list):

        for index, option in enumerate(options):

            if isinstance(option, dict):

                letter = (
                    option.get("letter")
                    or option.get("label")
                    or chr(65 + index)
                )

                option_text = (
                    option.get("text")
                    or option.get("option")
                    or option.get("value")
                    or ""
                )

            else:

                letter = chr(65 + index)
                option_text = str(option)

            normalized.append({
                "letter": str(letter).replace(".", "").strip(),
                "text": str(option_text)
            })

    return normalized


# ============================================================
# IMAGE NORMALIZATION
# ============================================================

def normalize_images(images):

    normalized = []

    if not images:
        return normalized

    if isinstance(images, str):
        images = [images]

    elif isinstance(images, dict):
        images = list(images.values())

    if isinstance(images, list):

        for image in images:

            if isinstance(image, str):

                image_url = image

            elif isinstance(image, dict):

                image_url = (
                    image.get("url")
                    or image.get("src")
                    or image.get("image")
                    or ""
                )

            else:
                continue

            if image_url:
                normalized.append(str(image_url))

    return normalized
