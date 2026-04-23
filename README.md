# Gematriaculator

Ordinal-gematria toolkit (A=1, B=2, …, Z=26). Three related tools:

- **`gematriaculator.html`** — browser UI. Enter a target number; lists German and English words whose letters sum to it, ranked by frequency. Dual-purpose file: open directly via VS Code "Go Live", or paste the `WP-PASTE-START`/`WP-PASTE-END` block into a WordPress Custom HTML block.
- **`gematriculator.py`** — CLI counterpart. Given a target integer, prints matching words from the bundled frequency lists.
  ```
  python gematriculator.py 32 --lang b --limit 50
  ```
- **`autogem.py`** — hunts *autogematrical numbers* (integers `N` whose spelled-out name sums to `N` itself) across English, German, French, Spanish, and reports the autogematrical limit λ per language.
  ```
  python autogem.py 1000
  ```

## Wordlists

`words_en_freq.txt` and `words_de_freq.txt` are top-50k frequency lists from [hermitdave/FrequencyWords](https://github.com/hermitdave/FrequencyWords) (OpenSubtitles 2018). Diacritics stripped, `ß` → `SS`, umlauts decomposed (`Ä` → `A`, etc.) before scoring.

## Origin

Written alongside the essay [*A Technology of Everything 5: Musical, Math and Mystical Vectors*](https://www.aiui.cloud/2026/04/23/a-technology-of-everything-5-musical-math-and-mystical-vectors/).
