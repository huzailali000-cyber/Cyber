from __future__ import annotations

import argparse
import sys
from typing import List

from . import __description__, __version__
from .hashing import compute_hash_file, compute_hash_string, list_algorithms
from .ports import parse_ports, scan_ports
from .passwords import estimate_strength


def _build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(
		prog="cyber",
		description=__description__,
	)
	parser.add_argument(
		"--version", action="version", version=f"%(prog)s {__version__}", help="Show version and exit"
	)

	subparsers = parser.add_subparsers(dest="command", required=True)

	# hash subcommand
	hash_parser = subparsers.add_parser("hash", help="Compute hashes of strings or files")
	hash_parser.add_argument(
		"--algo",
		default="sha256",
		choices=list(list_algorithms()),
		help="Hash algorithm to use",
	)
	input_group = hash_parser.add_mutually_exclusive_group(required=True)
	input_group.add_argument("--text", help="Text to hash")
	input_group.add_argument("--file", dest="file_path", help="Path to file to hash")

	# scan subcommand
	scan_parser = subparsers.add_parser("scan", help="Scan TCP ports on a host")
	scan_parser.add_argument("host", help="Hostname or IP to scan")
	scan_parser.add_argument(
		"--ports",
		default="1-1024",
		help="Ports to scan. Examples: '80', '22,80,443', '20-25', '22,80-82'",
	)
	scan_parser.add_argument("--timeout", type=float, default=0.5, help="Timeout per port in seconds")
	scan_parser.add_argument("--workers", type=int, default=100, help="Parallel workers")

	# pw subcommand
	pw_parser = subparsers.add_parser("pw", help="Estimate password strength")
	pw_parser.add_argument("password", help="Password to evaluate")

	return parser


def _handle_hash(args: argparse.Namespace) -> int:
	if args.text is not None:
		print(compute_hash_string(args.text, algorithm=args.algo))
		return 0
	if args.file_path is not None:
		print(compute_hash_file(args.file_path, algorithm=args.algo))
		return 0
	return 2


def _handle_scan(args: argparse.Namespace) -> int:
	ports = parse_ports(args.ports)
	results = scan_ports(args.host, ports, timeout_seconds=args.timeout, max_workers=args.workers)
	open_ports = [port for port, is_open in results.items() if is_open]
	closed_ports = [port for port, is_open in results.items() if not is_open]
	open_ports.sort()
	closed_ports.sort()
	if open_ports:
		print("Open:", ",".join(str(p) for p in open_ports))
	else:
		print("Open:")
	if closed_ports:
		print("Closed:", ",".join(str(p) for p in closed_ports))
	else:
		print("Closed:")
	return 0


def _handle_pw(args: argparse.Namespace) -> int:
	result = estimate_strength(args.password)
	print(
		f"score={result['score']} length={result['length']} classes={result['character_classes']} entropy_bits={result['entropy_bits']:.1f}"
	)
	if result["suggestions"]:
		for tip in result["suggestions"]:
			print("-", tip)
	return 0


def main(argv: List[str] | None = None) -> int:
	parser = _build_parser()
	args = parser.parse_args(argv)

	if args.command == "hash":
		return _handle_hash(args)
	if args.command == "scan":
		return _handle_scan(args)
	if args.command == "pw":
		return _handle_pw(args)
	return 2


if __name__ == "__main__":
	sys.exit(main())
