from __future__ import annotations

import concurrent.futures
import socket
from typing import Dict, Iterable, List, Tuple


def parse_ports(spec: str) -> List[int]:
	"""Parse a ports specification string into a sorted list of unique ports.

	Examples:
	- "80"
	- "22,80,443"
	- "20-25"
	- "22,80-82"
	"""
	ports: set[int] = set()
	for token in spec.split(","):
		token = token.strip()
		if not token:
			continue
		if "-" in token:
			start_str, end_str = token.split("-", 1)
			start = int(start_str)
			end = int(end_str)
			if start > end:
				start, end = end, start
			for port in range(start, end + 1):
				if 0 < port < 65536:
					ports.add(port)
		else:
			port = int(token)
			if 0 < port < 65536:
				ports.add(port)
	return sorted(ports)


def _try_connect(host: str, port: int, timeout_seconds: float) -> Tuple[int, bool]:
	sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	sock.settimeout(timeout_seconds)
	try:
		result = sock.connect_ex((host, port))
		return port, result == 0
	except OSError:
		return port, False
	finally:
		sock.close()


def scan_ports(
	host: str,
	ports: Iterable[int],
	timeout_seconds: float = 0.5,
	max_workers: int = 100,
) -> Dict[int, bool]:
	"""Return a mapping of port -> is_open for the given host."""
	port_list = list(ports)
	results: Dict[int, bool] = {}
	with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
		futures = [
			executor.submit(_try_connect, host, port, timeout_seconds) for port in port_list
		]
		for future in concurrent.futures.as_completed(futures):
			port, is_open = future.result()
			results[port] = is_open
	return results
