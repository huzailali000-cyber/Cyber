from __future__ import annotations

import hashlib
from typing import Iterable


SUPPORTED_ALGORITHMS = {
	"md5",
	"sha1",
	"sha224",
	"sha256",
	"sha384",
	"sha512",
}


def get_hasher(algorithm: str) -> "hashlib._Hash":
	algorithm_lower = algorithm.lower()
	if algorithm_lower not in SUPPORTED_ALGORITHMS:
		raise ValueError(
			f"Unsupported algorithm '{algorithm}'. Supported: {sorted(SUPPORTED_ALGORITHMS)}"
		)
	return hashlib.new(algorithm_lower)


def compute_hash_string(
	data: str,
	algorithm: str = "sha256",
	encoding: str = "utf-8",
) -> str:
	"""Compute a hex digest for a string using the specified algorithm."""
	hasher = get_hasher(algorithm)
	hasher.update(data.encode(encoding))
	return hasher.hexdigest()


def compute_hash_bytes(data: bytes, algorithm: str = "sha256") -> str:
	"""Compute a hex digest for raw bytes using the specified algorithm."""
	hasher = get_hasher(algorithm)
	hasher.update(data)
	return hasher.hexdigest()


def compute_hash_file(
	file_path: str,
	algorithm: str = "sha256",
	chunk_size_bytes: int = 64 * 1024,
) -> str:
	"""Compute a hex digest for a file by streaming chunks to avoid high memory usage."""
	hasher = get_hasher(algorithm)
	with open(file_path, "rb") as file_handle:
		for chunk in iter(lambda: file_handle.read(chunk_size_bytes), b""):
			hasher.update(chunk)
	return hasher.hexdigest()


def list_algorithms() -> Iterable[str]:
	return sorted(SUPPORTED_ALGORITHMS)
