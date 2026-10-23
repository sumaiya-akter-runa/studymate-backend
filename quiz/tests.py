"""
FILE: quiz/tests.py
PURPOSE: Automatic tests for the quiz logic that does not need the database or the AI.

Run them with:  docker compose exec web python manage.py test quiz
"""
import json
import unittest

from .parsing import parse_quiz_reply
from .stats import percentage, summarize_topics

GOOD = {
    "question": "What does Dhaka Tesla Pool split?",
    "options": ["Fare", "Battery", "Route", "Seat color"],
    "correct_index": 0,
    "topic": "Fare splitting",
    "explanation": "The app splits the fare.",
}


class ParsingTests(unittest.TestCase):
    def test_shuffle_keeps_the_correct_answer(self):
        for _ in range(100):
            q = parse_quiz_reply(json.dumps({"questions": [GOOD]}), 5)[0]
            self.assertEqual(q["options"][q["correct_index"]], "Fare")

    def test_accepts_code_fenced_reply(self):
        raw = "```json\n" + json.dumps([GOOD]) + "\n```"
        self.assertEqual(len(parse_quiz_reply(raw, 5)), 1)

    def test_drops_invalid_questions_and_respects_limit(self):
        bad = [
            {"question": "x", "options": ["a", "b", "c"], "correct_index": 0},
            {"question": "x", "options": ["a", "a", "b", "c"], "correct_index": 0},
            {"question": "x", "options": ["a", "b", "c", "d"], "correct_index": 7},
            {"question": "", "options": ["a", "b", "c", "d"], "correct_index": 0},
            "not a dict",
        ]
        out = parse_quiz_reply(json.dumps({"questions": bad + [GOOD, GOOD, GOOD]}), 2)
        self.assertEqual(len(out), 2)

    def test_non_json_reply_raises(self):
        with self.assertRaises(ValueError):
            parse_quiz_reply("Sorry, I cannot do that", 5)


class StatsTests(unittest.TestCase):
    def test_weak_and_strong_topics(self):
        rows = [
            ("Fare splitting", True), ("fare splitting", False), ("Fare Splitting", False),
            ("Ride lifecycle", True), ("Ride lifecycle", True),
            ("Payments", False),  # only one answer, so it is not judged
        ]
        topics, weak, strong = summarize_topics(rows)
        self.assertEqual(weak, ["Fare splitting"])
        self.assertEqual(strong, ["Ride lifecycle"])
        self.assertEqual(topics[0]["topic"], "Payments")  # weakest first

    def test_percentage(self):
        self.assertEqual(percentage(3, 5), 60.0)
        self.assertEqual(percentage(0, 0), 0.0)
