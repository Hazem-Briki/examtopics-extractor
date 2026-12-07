
# ExamTopics Extractor

Python project to search Google for ExamTopics discussion pages and download their HTML content.

## Features

- Search Google for exam questions
- Retrieve ExamTopics discussion URLs
- Download HTML pages
- Save downloaded pages locally

## Requirements

- Python 3.12+
- pip

## Project Structure

```text
examtopics-extractor/
│
├── .venv/
├── .gitignore
├── requirements.txt
├── README.md
│
└── src/
    └── search_examtopics.py
```

## Setup

### 1. Create virtual environment

```powershell
python -m venv .venv
```

### 2. Activate virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Usage

Run the Google search script:

```powershell
python src/search_examtopics.py
```

## Configuration

Exam, topic, and question numbers are currently configured directly in `search_examtopics.py`.
