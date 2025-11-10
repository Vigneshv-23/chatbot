from __future__ import annotations
import json
from pathlib import Path
from functools import lru_cache
from typing import List, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .profanity import mask_profanity

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
FAQ_FILE = DATA_DIR / "sample_faq.json"


@lru_cache(maxsize=1)
def _load_faq() -> List[dict]:
	if not FAQ_FILE.exists():
		return []
	return json.loads(FAQ_FILE.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _build_retriever():
	faq = _load_faq()
	if not faq:
		return None, None, []
	corpus = [f"{item.get('question','')}\n{item.get('answer','')}" for item in faq]
	# Use unigrams + bigrams to improve recall for short queries like "VPN access"
	vectorizer = TfidfVectorizer(stop_words="english", max_features=8000, ngram_range=(1, 2))
	matrix = vectorizer.fit_transform(corpus)
	return vectorizer, matrix, faq


def answer_query(query: str) -> Tuple[str, float, Optional[str]]:
	query = mask_profanity(query)
	# Simple small-talk handling
	qnorm = query.strip().lower()
	if qnorm in {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}:
		return ("Hello! You can ask me about HR policies, IT support, or upcoming events. "
		        "Try asking: \"How do I reset my password?\" or \"What is the annual leave policy?\"",
		        1.0, None)
	vectorizer, matrix, faq = _build_retriever()
	if not faq or vectorizer is None:
		return "I don't have any organizational FAQs yet.", 0.0, None
	q_vec = vectorizer.transform([query])
	sims = cosine_similarity(q_vec, matrix)[0]
	best_idx = int(sims.argmax())
	best_score = float(sims[best_idx])
	item = faq[best_idx]
	answer = item.get("answer", "No answer found.")
	answer = mask_profanity(answer)
	# Confidence thresholding
	if best_score < 0.05:
		return (
			"I'm not fully sure. (Note: inappropriate or restricted terms are filtered.) "
			"Try: \"annual leave policy\", \"reset my password\", or \"VPN access\".",
			best_score,
			None,
		)
	return answer, best_score, item.get("id")

