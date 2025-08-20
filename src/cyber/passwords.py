from __future__ import annotations

import math
import re
from typing import Dict, List


LOWER_RE = re.compile(r"[a-z]")
UPPER_RE = re.compile(r"[A-Z]")
DIGIT_RE = re.compile(r"\d")
SYMBOL_RE = re.compile(r"[^A-Za-z0-9]")


def _character_space_size(password: str) -> int:
	space = 0
	if LOWER_RE.search(password):
		space += 26
	if UPPER_RE.search(password):
		space += 26
	if DIGIT_RE.search(password):
		space += 10
	if SYMBOL_RE.search(password):
		space += 33
	return max(space, 1)


def _entropy_bits(password: str) -> float:
	space = _character_space_size(password)
	return math.log2(space) * len(password)


def estimate_strength(password: str) -> Dict[str, object]:
	length = len(password)
	space = _character_space_size(password)
	entropy = _entropy_bits(password)
	classes = sum(
		bool(regex.search(password))
		for regex in (LOWER_RE, UPPER_RE, DIGIT_RE, SYMBOL_RE)
	)
	# Simple scoring from 0-4
	score = 0
	if length >= 8:
		score += 1
	if length >= 12:
		score += 1
	if classes >= 3:
		score += 1
	if entropy >= 60:
		score += 1

	suggestions: List[str] = []
	if length < 12:
		suggestions.append("Use at least 12 characters")
	if classes < 3:
		suggestions.append("Mix upper, lower, digits, and symbols")
	if entropy < 60:
		suggestions.append("Avoid common words or patterns")

	return {
		"length": length,
		"character_space": space,
		"entropy_bits": entropy,
		"character_classes": classes,
		"score": min(score, 4),
		"suggestions": suggestions,
	}
