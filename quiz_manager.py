"""Question loading and quiz scoring."""
import json
from pathlib import Path

DATABASE_PATH = Path(__file__).with_name("questions.json")

class QuizDataError(Exception):
    """Invalid or unavailable quiz database."""

def load_questions(database_path=DATABASE_PATH):
    path = Path(database_path)
    try:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError as exc:
        raise QuizDataError(f"{path.name} was not found.") from exc
    except json.JSONDecodeError as exc:
        raise QuizDataError("The questions file contains invalid JSON.") from exc
    except OSError as exc:
        raise QuizDataError(f"Could not read the questions file: {exc}") from exc
    if not isinstance(data, list) or not data:
        raise QuizDataError("The questions file must contain a non-empty list.")
    ids = set()
    for n, q in enumerate(data, 1):
        if not isinstance(q, dict) or not all(k in q for k in ("id","question","options","correct_answer","explanation")):
            raise QuizDataError(f"Question {n} is missing required fields.")
        if q["id"] in ids:
            raise QuizDataError(f"Duplicate question id: {q['id']}")
        ids.add(q["id"])
        if not isinstance(q["options"], list) or len(q["options"]) < 2:
            raise QuizDataError(f"Question {n} needs at least two options.")
        values = [o.get("value") for o in q["options"]]
        if len(values) != len(set(values)) or q["correct_answer"] not in values:
            raise QuizDataError(f"Question {n} has invalid option values or correct answer.")
    return data

def grade_answers(questions, answers):
    details, score = [], 0
    for q in questions:
        selected = next((o for o in q["options"] if o["value"] == answers.get(q["id"])), None)
        correct = next(o for o in q["options"] if o["value"] == q["correct_answer"])
        is_correct = bool(selected and selected["value"] == q["correct_answer"])
        score += int(is_correct)
        details.append({
            "question": q["question"], "correct": is_correct,
            "selected_text": selected["text"] if selected else "Not answered",
            "correct_text": correct["text"], "explanation": q["explanation"]
        })
    total = len(questions)
    return {"score": score, "total": total, "percentage": score / total * 100 if total else 0, "details": details}
