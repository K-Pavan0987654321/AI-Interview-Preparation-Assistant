from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
import math

def _normalize_text(s):
    if not s: return ''
    s = str(s).lower()
    s = re.sub(r'[\r\n\t]+', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def _safe_cosine_tfidf(a,b, ngram_range=(1,2), min_df=1):
    a=_normalize_text(a); b=_normalize_text(b)
    if not a or not b: return 0.0
    v = TfidfVectorizer(ngram_range=ngram_range, min_df=min_df)
    try:
        X = v.fit_transform([a,b])
    except Exception:
        return 0.0
    sim = cosine_similarity(X[0:1], X[1:2])[0,0]
    if math.isnan(sim): return 0.0
    return max(0.0, min(1.0, float(sim)))

def evaluate_answer(user_answer, expected_answer, ngram_range=(1,2), min_df=1, thresholds=(85,60)):
    sim = _safe_cosine_tfidf(user_answer, expected_answer, ngram_range=ngram_range, min_df=min_df)
    score = round(sim*100,1)
    if user_answer and expected_answer and user_answer.strip().lower() == expected_answer.strip().lower():
        score = 100.0
    excellent, good = thresholds
    if score >= excellent:
        fb='Excellent'
    elif score >= good:
        fb='Good'
    else:
        fb='Needs Improvement'
    return score, fb
