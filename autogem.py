#!/usr/bin/env python3
"""autogem.py — hunt for Autogematrical Numbers ("autogems").

Definition:
  An AUTOGEM of language L is a positive integer N whose spelled-out form
  in L, scored by ordinal gematria (A=1..Z=26 after stripping diacritics
  and punctuation), sums to N itself.

    autogem(N, L)  iff  gem_sum(spell_out(N, L)) == N

For each language we also compute the AUTOGEMATRICAL LIMIT over 1..1000:

    λ(L) = (1/N) * Σ_{n=1..N}  n / gem_sum(spell_out(n, L))

A language whose λ approaches 1 is "autogematrical-friendly" — the average
number is close to its own name's letter-sum. λ < 1 means names are heavier
than the number; λ > 1 means names are lighter.

Usage:  python autogem.py               # default N=1000
        python autogem.py 2000          # custom range
"""

from __future__ import annotations

import sys
import unicodedata
from num2words import num2words

LANGS = [
    ("en", "English"),
    ("de", "German"),
    ("fr", "French"),
    ("es", "Spanish"),
]


def strip_diacritics(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )


def normalize(s: str) -> str:
    s = strip_diacritics(s).upper().replace("ß", "SS")
    return "".join(c for c in s if "A" <= c <= "Z")


def gem_sum(text: str) -> int:
    return sum(ord(c) - 64 for c in normalize(text))


def analyze(lang: str, label: str, limit: int) -> tuple[list[tuple[int, str, int]], float]:
    autogems: list[tuple[int, str, int]] = []
    ratio_sum = 0.0
    ratio_count = 0
    for n in range(1, limit + 1):
        try:
            spelled = num2words(n, lang=lang)
        except NotImplementedError:
            print(f"[{label}] num2words has no support at n={n}; stopping.")
            break
        g = gem_sum(spelled)
        if g > 0:
            ratio_sum += n / g
            ratio_count += 1
        if g == n:
            autogems.append((n, spelled, g))
    avg = ratio_sum / ratio_count if ratio_count else 0.0
    return autogems, avg


def main(argv: list[str]) -> int:
    limit = int(argv[1]) if len(argv) > 1 else 1000

    print(f"=== Autogematrical analysis, N = 1..{limit} ===\n")
    print(f"{'Language':<10} {'λ (autogem. limit)':>22} {'autogems found':>18}")
    print("-" * 54)

    all_results: list[tuple[str, list[tuple[int, str, int]], float]] = []
    for lang, label in LANGS:
        gems, avg = analyze(lang, label, limit)
        all_results.append((label, gems, avg))
        print(f"{label:<10} {avg:>22.5f} {len(gems):>18}")

    print()
    for label, gems, _ in all_results:
        if gems:
            print(f"--- {label} autogems ---")
            for n, spelled, g in gems:
                print(f"  {n:>4}  {spelled!r}  (normalized: {normalize(spelled)}, sum={g})")
        else:
            print(f"--- {label}: no autogems in 1..{limit} ---")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main(sys.argv))
