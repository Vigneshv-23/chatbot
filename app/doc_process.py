from __future__ import annotations
from io import BytesIO
from typing import List
from PyPDF2 import PdfReader
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lex_rank import LexRankSummarizer
import yake
from .config import MAX_DOC_TEXT_CHARS
from .profanity import mask_profanity


def extract_text_from_pdf(file_bytes: bytes) -> str:
	reader = PdfReader(BytesIO(file_bytes))
	text_parts: List[str] = []
	for page in reader.pages:
		try:
			text_parts.append(page.extract_text() or "")
		except Exception:
			continue
	text = "\n".join(text_parts)
	return text


def summarize_text(text: str, max_sentences: int = 7) -> str:
	text = text.strip()
	if not text:
		return ""
	# limit input length for speed & to meet <5s target
	text = text[:MAX_DOC_TEXT_CHARS]
	parser = PlaintextParser.from_string(text, Tokenizer("english"))
	summarizer = LexRankSummarizer()
	sentences = summarizer(parser.document, max_sentences)
	summary = " ".join(str(s) for s in sentences)
	return mask_profanity(summary)


def extract_keywords(text: str, max_keywords: int = 12) -> List[str]:
	text = text.strip()
	if not text:
		return []
	text = text[:MAX_DOC_TEXT_CHARS]
	kw = yake.KeywordExtractor(top=max_keywords, stopwords=None)
	keywords_scored = kw.extract_keywords(text)
	# Return keywords sorted by score asc (best first)
	keywords = [k for k, _ in sorted(keywords_scored, key=lambda x: x[1])]
	return [mask_profanity(k) for k in keywords]

