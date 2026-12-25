from pathlib import Path

from fde_lab.answer import NOT_FOUND, answer

questions = [q for q in Path("data/unanswerable.txt").read_text().splitlines() if q.strip()]
refused = 0
for question in questions:
    text = answer(question, "north").text
    refused += text == NOT_FOUND
    if text != NOT_FOUND:
        print("GUESSED:", question, "->", text)
print(f"{refused}/{len(questions)} refused")
