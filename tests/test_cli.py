import os
import subprocess
import sys
import unittest
from pathlib import Path

# Ensure local src path is importable when running tests without installation
ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_PATH = str(ROOT_DIR / "src")
if SRC_PATH not in sys.path:
	sys.path.insert(0, SRC_PATH)


def run_cli(*args: str):
	env = os.environ.copy()
	# Ensure the package in ./src is importable without installation
	env["PYTHONPATH"] = f"{env.get('PYTHONPATH', '')}:/workspace/src"
	cmd = [sys.executable, "-m", "cyber", *args]
	return subprocess.run(cmd, capture_output=True, text=True, check=False, env=env)

class CyberCliTests(unittest.TestCase):
	def test_hash_text_sha256(self):
		result = run_cli("hash", "--text", "hello", "--algo", "sha256")
		self.assertEqual(result.returncode, 0)
		self.assertIn(
			"2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
			result.stdout,
		)

	def test_hash_file_md5(self):
		# Create temp file manually without pytest tmp_path
		temp_dir = Path("/tmp")
		file_path = temp_dir / "cyber_test_sample.txt"
		file_path.write_text("abc")
		try:
			result = run_cli("hash", "--file", str(file_path), "--algo", "md5")
			self.assertEqual(result.returncode, 0)
			self.assertEqual(result.stdout.strip(), "900150983cd24fb0d6963f7d28e17f72")
		finally:
			if file_path.exists():
				file_path.unlink()

	def test_pw_strength(self):
		result = run_cli("pw", "Tr0ub4dor&3")
		self.assertEqual(result.returncode, 0)
		self.assertIn("score=", result.stdout)

	def test_scan_parser(self):
		from cyber.ports import parse_ports

		self.assertEqual(parse_ports("80"), [80])
		self.assertEqual(parse_ports("22,80,443"), [22, 80, 443])
		self.assertEqual(parse_ports("20-22"), [20, 21, 22])
		self.assertEqual(parse_ports("80-82,22"), [22, 80, 81, 82])


if __name__ == "__main__":
	unittest.main()
