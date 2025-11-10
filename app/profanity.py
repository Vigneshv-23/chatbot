from __future__ import annotations
import re
from pathlib import Path
import os
from typing import Set


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PROFANITY_FILE = DATA_DIR / "profanity.txt"


_CACHED_WORDS: Set[str] = set()
_CACHED_MTIME: float = -1.0


def load_profanity_words() -> Set[str]:
	global _CACHED_WORDS, _CACHED_MTIME
	try:
		mtime = os.path.getmtime(PROFANITY_FILE)
	except OSError:
		_CACHED_WORDS = set()
		_CACHED_MTIME = -1.0
		return _CACHED_WORDS
	if mtime != _CACHED_MTIME:
		_CACHED_MTIME = mtime
		words: Set[str] = set()
		for line in PROFANITY_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
			word = line.strip().lower()
			if not word or word.startswith("#"):
				continue
			words.add(word)
		_CACHED_WORDS = words
	return _CACHED_WORDS


def _mask_word(word: str) -> str:
	if len(word) <= 2:
		return "*" * len(word)
	return word[0] + "*" * (len(word) - 2) + word[-1]


def mask_profanity(text: str) -> str:
	words = load_profanity_words()
	if not words:
		return text
	# Build regex to match whole words (case-insensitive)
	pattern = re.compile(r"\b(" + "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)) + r")\b", re.IGNORECASE)
	def repl(m: re.Match) -> str:
		return _mask_word(m.group(0))
	return pattern.sub(repl, text)

