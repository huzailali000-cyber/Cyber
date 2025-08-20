# Cyber

Small Python CLI with:

- Hashing of strings and files (md5/sha1/sha2)
- TCP port scanner
- Password strength estimator

Install for development:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e .
pytest -q
```

Usage examples:

```bash
cyber hash --text "hello" --algo sha256
cyber hash --file ./README.md --algo md5
cyber scan example.com --ports 22,80-82 --timeout 0.5 --workers 200
cyber pw "CorrectHorseBatteryStaple!123"
```