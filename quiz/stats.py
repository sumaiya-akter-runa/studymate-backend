"""
FILE: quiz/stats.py
PURPOSE: Performance analysis. Turns raw answers into "which topics are you weak at?".

This is plain statistics (accuracy per topic), not machine learning. It is simple,
explainable, and reliable. A real ML model (for example predicting exam scores)
could be added later once there is enough student data.
"""
from .config import MIN_ANSWERS_PER_TOPIC, STRONG_AT_LEAST, WEAK_BELOW


def percentage(correct, total):
    """Percent with one decimal. Safe when total is 0."""
    return round(100 * correct / total, 1) if total else 0.0


def summarize_topics(rows):
    """
    rows    : iterable of (topic, is_correct) pairs, one per answered question
    returns : (topics, weak_topics, strong_topics)
              topics is sorted weakest first
    """
    counts = {}  # lowercase topic -> [display name, correct, total]
    for topic, is_correct in rows:
        key = topic.strip().lower() or "general"
        entry = counts.setdefault(key, [topic.strip() or "General", 0, 0])
        entry[1] += 1 if is_correct else 0
        entry[2] += 1

    topics = [
        {"topic": name, "correct": c, "total": t, "accuracy": percentage(c, t)}
        for name, c, t in counts.values()
    ]
    topics.sort(key=lambda x: (x["accuracy"], -x["total"]))

    # Only judge topics with enough answers; one lucky or unlucky answer proves nothing
    judged = [t for t in topics if t["total"] >= MIN_ANSWERS_PER_TOPIC]
    weak = [t["topic"] for t in judged if t["accuracy"] < WEAK_BELOW]
    strong = [t["topic"] for t in reversed(judged) if t["accuracy"] >= STRONG_AT_LEAST]
    return topics, weak, strong
