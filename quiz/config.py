"""
FILE: quiz/config.py
PURPOSE: The numbers that control the quiz feature, all in one place.
"""
DEFAULT_QUESTIONS = 5        # questions per quiz if the student does not choose
MAX_QUESTIONS = 10           # upper limit per quiz (keeps AI cost and wait time small)
CONTEXT_CHUNKS = 10          # how many PDF chunks we show the AI when writing questions
OPTIONS_PER_QUESTION = 4     # A, B, C, D

WEAK_BELOW = 60              # a topic under 60% accuracy counts as "weak"
STRONG_AT_LEAST = 80         # 80% or more counts as "strong"
MIN_ANSWERS_PER_TOPIC = 2    # a topic needs at least 2 answers before we judge it (avoids noise)
TREND_ATTEMPTS = 10          # how many recent attempts appear in the score trend
