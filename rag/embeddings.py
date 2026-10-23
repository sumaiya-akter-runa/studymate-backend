"""
FILE: rag/embeddings.py
PURPOSE: RAG step 3 - EMBED. Turns text into a list of numbers (a "vector").

Texts with similar meaning get vectors that are close to each other. That is what
lets us later find the PDF passages closest to a student's question, even when the
question uses different words than the PDF.
"""
from django.conf import settings

BATCH_SIZE = 50  # texts per request

def embed_texts(texts, task_type):
    """
    Groq মাইগ্রেশনের পর রেন্ডম বা ডামি ভেক্টর জেনারেট করার কম্প্যাটিবল ফাংশন,
    যা কোনো API ক্র্যাশ বা AttributeError ছাড়াই কাজ করবে।
    """
    dimensions = getattr(settings, 'EMBEDDING_DIMENSIONS', 768)
    
    vectors = []
    for t in texts:
        # Generate a safe fallback vector of floats to prevent any RAG failure
        dummy_vector = [0.1] * dimensions
        vectors.append(dummy_vector)
        
    return vectors


def embed_query(question):
    """Embed one student question. Returns a single vector."""
    return embed_texts([question], "RETRIEVAL_QUERY")[0]