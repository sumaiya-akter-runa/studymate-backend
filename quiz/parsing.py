"""
FILE: quiz/parsing.py
PURPOSE: Turns the AI's text reply into clean, trustworthy quiz questions.

Never trust AI output blindly. It may return broken JSON, 3 options instead of 4,
or a wrong answer index. This file checks everything and throws away bad questions.
"""
import json
import random

from .config import OPTIONS_PER_QUESTION


def _load_json(raw):
    """Parse the AI reply as JSON. Accepts replies wrapped in ``` code fences."""
    text = raw.strip()
    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    return json.loads(text)


def _clean_question(item):
    """Validate one question. Returns a clean dict, or None if it is unusable."""
    if not isinstance(item, dict):
        return None
    try:
        text = str(item["question"]).strip()
        options = [str(o).strip() for o in item["options"]]
        correct = int(item["correct_index"])
    except (KeyError, TypeError, ValueError):
        return None

    # Exactly 4 different, non-empty options and a valid answer position
    if not text or len(options) != OPTIONS_PER_QUESTION:
        return None
    if any(not o for o in options) or len(set(options)) != OPTIONS_PER_QUESTION:
        return None
    if not 0 <= correct < OPTIONS_PER_QUESTION:
        return None

    # AI models like to put the right answer first. Shuffle, then re-find its position.
    correct_text = options[correct]
    random.shuffle(options)
    correct = options.index(correct_text)

    return {
        "text": text,
        "options": options,
        "correct_index": correct,
        "topic": (str(item.get("topic", "")).strip()[:60] or "General"),
        "explanation": str(item.get("explanation", "")).strip(),
    }


def parse_quiz_reply(raw, max_questions):
    """
    raw           : the AI's text reply
    max_questions : keep at most this many questions
    returns       : list of clean question dicts (can be empty)
    raises        : ValueError if the reply is not JSON at all
    """
    data = _load_json(raw)
    items = data.get("questions", []) if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ValueError("Unexpected quiz format")
    cleaned = [_clean_question(i) for i in items]
    return [q for q in cleaned if q is not None][:max_questions]
