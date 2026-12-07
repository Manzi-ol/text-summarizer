# Text Summarizer

> Project #42 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A dependency-free extractive summarizer. It scores every sentence by the
frequency of its meaningful words, then returns the top sentences in their
original order, so the summary still reads naturally.

## How it works

1. Split the text into sentences on `.`, `!` and `?`.
2. Count content words, ignoring stopwords and very short tokens.
3. Score each sentence by the sum of its word frequencies, normalized by
   sentence length so long sentences do not automatically win.
4. Keep the best N sentences, then restore the original order.

## Use it

```bash
python text_summarizer.py article.txt
python text_summarizer.py article.txt --sentences 3
python text_summarizer.py article.txt --ratio 0.25
cat article.txt | python text_summarizer.py --sentences 2
python text_summarizer.py article.txt --sentences 3 -o summary.txt
```

| Flag | Meaning |
|------|---------|
| `input` | File to summarize, or `-` for stdin (default: stdin) |
| `-n, --sentences` | Number of sentences to keep |
| `-r, --ratio` | Fraction of sentences to keep (default 0.3) |
| `-o, --output` | Write the summary to a file |
| `--stats` | Print sentence and word counts to stderr |

`--sentences` wins when both flags are given. The result is always at least
one sentence and never longer than the input.

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `text_summarizer.py` | Scoring functions and CLI |
| `test_text_summarizer.py` | Unit tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 3: AI-Powered.

## Install

```bash
pip install manzi-text-summarizer
text-summarizer --help
```

Prebuilt wheels and sdists are attached to every GitHub Release. `publish.yml` ships the package to PyPI via Trusted Publishing (no API token).
