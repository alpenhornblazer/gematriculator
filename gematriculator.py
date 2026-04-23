#!/usr/bin/env python3
"""Inverse word calculator.

Given a target number, list German and English words whose letter-position
sum (A=1 .. Z=26) equals that number.

Example: 32 -> PECH = 16+5+3+8

Wordlists are fetched on first run and cached next to this script. Sources are
frequency-ranked wordlists derived from OpenS3232ubtitles (top 50k per language) so
results are actual in-use words, not dictionary cruft:
  - words_en_freq.txt  from hermitdave/FrequencyWords (en_50k)
  - words_de_freq.txt  from hermitdave/FrequencyWords (de_50k)

File format: "word frequency" per line. Results are presented in frequency
order (most common first).

Umlauts/diacritics are stripped before scoring (AE -> A+E, OE -> O+E, UE -> U+E,
SS -> S+S). Words containing non-letter characters are skipped.
"""

from __future__ import annotations

import sys
import unicodedata
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
WORDLIST_EN = SCRIPT_DIR / "words_en_freq.txt"
WORDLIST_DE = SCRIPT_DIR / "words_de_freq.txt"

EN_URL = "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/en/en_50k.txt"
DE_URL = "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/de/de_50k.txt"


def strip_diacritics(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )


def normalize(word: str) -> str:
    return strip_diacritics(word).upper().replace("ß", "SS")


def word_sum(word: str) -> int:
    total = 0
    for ch in normalize(word):
        if "A" <= ch <= "Z":
            total += ord(ch) - ord("A") + 1
        else:
            return -1
    return total


def breakdown(word: str) -> str:
    parts = [
        str(ord(ch) - ord("A") + 1)
        for ch in normalize(word)
        if "A" <= ch <= "Z"
    ]
    return "+".join(parts)


def ensure_wordlist(path: Path, url: str, label: str) -> bool:
    if path.exists() and path.stat().st_size > 0:
        return True
    print(f"[{label}] downloading {url} -> {path.name} ...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "inverse-word-calc/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp, open(path, "wb") as f:
            f.write(resp.read())
        print(f"[{label}] saved {path.stat().st_size} bytes.")
        return True
    except Exception as e:
        print(f"[{label}] download failed: {e}")
        print(f"[{label}] place a plain-text wordlist (one word per line) at {path}.")
        return False


def load_words(path: Path) -> list[str]:
    """Load words in frequency order (most common first).

    Input format: "word freq\\n" per line. Only the word column is kept.
    """
    if not path.exists():
        return []
    with open(path, "rb") as f:
        raw = f.read().replace(b"\x00", b"")
    out: list[str] = []
    for line in raw.decode("utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        token = line.split()[0]
        out.append(token)
    return out


def find_matches(
    words: list[str],
    target: int,
    min_len: int,
    max_len: int,
) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for w in words:
        if not (min_len <= len(w) <= max_len):
            continue
        if word_sum(w) != target:
            continue
        key = w.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(w)
    return out


def print_group(label: str, words: list[str], target: int, limit: int) -> None:
    print(f"\n--- {label} ({len(words)} Treffer) ---")
    shown = words if limit < 0 else words[:limit]
    for w in shown:
        print(f"{w.upper()} = {breakdown(w)} = {target}")
    if limit >= 0 and len(words) > limit:
        print(f"... {len(words) - limit} weitere")


def _parse_limit(raw: str) -> int:
    """Parse a limit string. Empty -> 50. 'a'/'alle'/'all'/'-1' -> -1 (unlimited).
    Any non-negative int -> as given.
    """
    s = raw.strip().lower()
    if not s:
        return 50
    if s in ("a", "alle", "all", "-1"):
        return -1
    n = int(s)
    return -1 if n < 0 else n


def _parse_lang(raw: str) -> str:
    """Return 'd', 'e', or 'b' (both). Default/empty -> 'b'."""
    s = raw.strip().lower()
    if not s or s in ("b", "beide", "both"):
        return "b"
    if s in ("d", "de", "deutsch", "german", "g"):
        return "d"
    if s in ("e", "en", "english", "englisch"):
        return "e"
    raise ValueError(f"Unknown language: {raw!r}")


def parse_args(argv: list[str]) -> tuple[int, int, int, int, str]:
    target: int | None = None
    limit: int | None = None
    min_len = 3
    max_len = 20
    lang: str | None = None

    positional: list[str] = []
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print(__doc__)
            print("Usage: python inverse_word_calc.py <target> [--limit N] [--min N] [--max N] [--lang d|e|b]")
            print("  --limit -1 / a / alle  ->  show all matches")
            print("  --lang d=Deutsch, e=English, b=beide (default)")
            sys.exit(0)
        elif a == "--limit" and i + 1 < len(argv):
            limit = _parse_limit(argv[i + 1]); i += 2; continue
        elif a == "--min" and i + 1 < len(argv):
            min_len = int(argv[i + 1]); i += 2; continue
        elif a == "--max" and i + 1 < len(argv):
            max_len = int(argv[i + 1]); i += 2; continue
        elif a == "--lang" and i + 1 < len(argv):
            lang = _parse_lang(argv[i + 1]); i += 2; continue
        else:
            positional.append(a)
            i += 1

    if positional:
        target = int(positional[0])
    else:
        raw = input("Zahl / Number: ").strip()
        target = int(raw)

    if lang is None:
        raw = input("Sprache [d=Deutsch, e=English, b=beide] (leer = b): ")
        lang = _parse_lang(raw)

    if limit is None:
        raw = input("Max. Anzahl Treffer pro Sprache [-1 oder a = alle, leer = 50]: ")
        limit = _parse_limit(raw)

    return target, limit, min_len, max_len, lang


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    try:
        target, limit, min_len, max_len, lang = parse_args(argv)
    except (ValueError, EOFError) as e:
        print(f"Invalid input: {e}", file=sys.stderr)
        return 2

    if target < 1:
        print("Target must be >= 1.", file=sys.stderr)
        return 2

    if lang in ("e", "b"):
        ensure_wordlist(WORDLIST_EN, EN_URL, "EN")
    if lang in ("d", "b"):
        ensure_wordlist(WORDLIST_DE, DE_URL, "DE")

    print(f"\n=== Zielsumme / Target: {target} ===")

    if lang in ("d", "b"):
        de_words = load_words(WORDLIST_DE)
        de_matches = find_matches(de_words, target, min_len, max_len)
        print_group("Deutsch", de_matches, target, limit)

    if lang in ("e", "b"):
        en_words = load_words(WORDLIST_EN)
        en_matches = find_matches(en_words, target, min_len, max_len)
        print_group("English", en_matches, target, limit)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
