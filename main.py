
from src.html_generation.question_loader import load_all_questions

from src.html_generation.generate_static import generate_static
from src.html_generation.generate_random import generate_random
from src.html_generation.generate_progressive import generate_progressive


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 55)
    print("EXAMTOPICS - HTML GENERATOR")
    print("=" * 55)

    # Load and merge questions from JSON files.
    questions = load_all_questions()

    if not questions:
        print("ERROR: No questions found.")
        return

    print("\nStarting HTML generation...")

    # Generate static pages.
    generate_static(questions)

    # Generate random pages.
    generate_random(questions)

    # Generate progressive pages.
    generate_progressive(questions)

    print("\n" + "=" * 55)
    print("HTML GENERATION COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    main()
