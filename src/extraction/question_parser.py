
import json
import re

from datetime import datetime
from urllib.parse import urljoin
from bs4 import BeautifulSoup


# ============================================================
# GET QUESTION BODY
# ============================================================

def get_question_body(soup):

    return soup.select_one(".question-body")


# ============================================================
# EXTRACT QUESTION TEXT
# ============================================================

def extract_question_text(soup):

    question_body = get_question_body(soup)

    if not question_body:
        return ""

    paragraph = question_body.select_one("p.card-text")

    if not paragraph:
        return ""

    raw_text = paragraph.get_text("\n", strip=True)

    option_pattern = re.compile(
        r"(?m)^[ \t]*[A-Z]\.[ \t]*"
    )

    match = option_pattern.search(raw_text)

    if match:
        raw_text = raw_text[:match.start()]

    return " ".join(raw_text.split()).strip()


# ============================================================
# EXTRACT OPTIONS
# ============================================================

def extract_options(soup):

    question_body = get_question_body(soup)

    if not question_body:
        return []

    paragraph = question_body.select_one("p.card-text")

    if not paragraph:
        return []

    raw_text = paragraph.get_text("\n", strip=True)

    pattern = re.compile(
        r"(?m)^[ \t]*([A-Z])\.[ \t]*"
    )

    matches = list(pattern.finditer(raw_text))

    if not matches:
        return []

    options = []

    for index, match in enumerate(matches):

        letter = match.group(1)
        start = match.end()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(raw_text)

        option_text = raw_text[start:end].strip()
        option_text = " ".join(option_text.split())

        if option_text:
            options.append({
                "letter": letter,
                "text": option_text
            })

    return options


# ============================================================
# EXTRACT IMAGES
# ============================================================

def extract_images(soup, page_url):

    question_body = get_question_body(soup)

    if not question_body:
        return []

    images = []
    seen = set()

    for img in question_body.select("img"):

        image_url = (
            img.get("data-src")
            or img.get("data-original")
            or img.get("src")
        )

        if not image_url:
            continue

        image_url = urljoin(page_url, image_url)

        if image_url in seen:
            continue

        seen.add(image_url)

        images.append({
            "url": image_url,
            "alt": img.get("alt", "")
        })

    return images


# ============================================================
# NORMALIZE PUBLICATION DATE
# ============================================================

def normalize_date(value):

    if not value:
        return None

    value = str(value).strip()

    try:
        parsed = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        return parsed.date().isoformat()

    except ValueError:
        pass

    formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%B %d, %Y",
        "%b %d, %Y",
        "%d %B %Y",
        "%d %b %Y",
        "%B %d, %Y %I:%M %p",
        "%b %d, %Y %I:%M %p"
    ]

    for date_format in formats:

        try:
            parsed = datetime.strptime(
                value,
                date_format
            )

            return parsed.date().isoformat()

        except ValueError:
            continue

    return None


# ============================================================
# EXTRACT PUBLICATION DATE
# ============================================================

def extract_publication_date(soup):

    selectors = [
        'meta[property="article:published_time"]',
        'meta[name="datePublished"]',
        'meta[itemprop="datePublished"]',
        'meta[property="og:published_time"]',
        'time[itemprop="datePublished"]',
        'time[datetime]'
    ]

    for selector in selectors:

        element = soup.select_one(selector)

        if not element:
            continue

        value = (
            element.get("content")
            or element.get("datetime")
            or element.get_text(strip=True)
        )

        publication_date = normalize_date(value)

        if publication_date:
            return publication_date

    # JSON-LD structured data
    for script in soup.select(
        'script[type="application/ld+json"]'
    ):

        try:
            data = json.loads(
                script.string or script.get_text()
            )

        except (json.JSONDecodeError, TypeError):
            continue

        objects = data if isinstance(data, list) else [data]

        for obj in objects:

            if not isinstance(obj, dict):
                continue

            publication_date = normalize_date(
                obj.get("datePublished")
            )

            if publication_date:
                return publication_date

            graph = obj.get("@graph", [])

            if isinstance(graph, list):

                for item in graph:

                    if not isinstance(item, dict):
                        continue

                    publication_date = normalize_date(
                        item.get("datePublished")
                    )

                    if publication_date:
                        return publication_date

    # ExamTopics publication date inside <i>
    for element in soup.find_all("i"):

        value = element.get_text(" ", strip=True)

        publication_date = normalize_date(value)

        if publication_date:
            return publication_date

    return None


# ============================================================
# CLASSIFY QUESTION
# ============================================================

def classify_question(question_text, options, images):

    has_text = bool(question_text.strip())
    has_options = len(options) > 0
    has_images = len(images) > 0

    if has_text and has_options:
        return {
            "content_type": "text_based",
            "extraction_status": "complete"
        }

    if has_text and has_images and not has_options:
        return {
            "content_type": "mixed",
            "extraction_status": "review_required"
        }

    if not has_text and has_images:
        return {
            "content_type": "image_based",
            "extraction_status": "review_required"
        }

    if has_text and not has_options and not has_images:
        return {
            "content_type": "text_based",
            "extraction_status": "incomplete"
        }

    return {
        "content_type": "unknown",
        "extraction_status": "incomplete"
    }
