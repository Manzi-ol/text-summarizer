#!/usr/bin/env python3
"""Extractive text summarizer based on word frequency.

Project #42 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

STOPWORDS = set(
    """
    a about above after again against all am an and any are aren't as at be
    because been before being below between both but by can cannot could
    couldn't did didn't do does doesn't doing don't down during each few for
    from further had hadn't has hasn't have haven't having he he'd he'll he's
    her here here's hers herself him himself his how how's i i'd i'll i'm
    i've if in into is isn't it it's its itself let's me more most mustn't my
    myself no nor not of off on once only or other ought our ours ourselves
    out over own same shan't she she'd she'll she's should shouldn't so some
    such than that that's the their theirs them themselves then there there's
    these they they'd they'll they're they've this those through to too under
    until up very was wasn't we we'd we'll we're we've were weren't what
    what's when when's where where's which while who who's whom why why's with
    won't would wouldn't you you'd you'll you're you've your yours yourself
    yourselves also may might must shall will just one two new use used using
    """.split()
)

WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


def split_sentences(text: str) -> list[str]:
    """Split text into trimmed, non-empty sentences."""
    normalized = re.sub(r"\s+", " ", text.strip())
    if not normalized:
        return []
    parts = SENTENCE_RE.split(normalized)
    return [part.strip() for part in parts if part.strip()]


def content_words(sentence: str) -> list[str]:
    words = [word.lower().strip("'-") for word in WORD_RE.findall(sentence)]
    return [word for word in words if len(word) > 2 and word not in STOPWORDS]


def word_frequencies(sentences: list[str]) -> Counter:
    counts: Counter = Counter()
    for sentence in sentences:
        counts.update(content_words(sentence))
    return counts


def score_sentences(sentences: list[str]) -> list[float]:
    """Score sentences by frequency, length-normalized, with a small lead bonus."""
    if not sentences:
        return []
    frequencies = word_frequencies(sentences)
    scores: list[float] = []
    for index, sentence in enumerate(sentences):
        words = content_words(sentence)
        if not words:
            score = 0.0
        else:
            total = sum(frequencies[word] for word in words)
            score = total / (len(words) ** 0.5)
        if index == 0:
            score *= 1.15
        scores.append(score)
    return scores


def summarize(text: str, sentence_count: int | None = None, ratio: float = 0.3) -> str:
    """Return the top sentences, in original order."""
    sentences = split_sentences(text)
    if len(sentences) <= 1:
        return sentences[0] if sentences else ""

    if sentence_count is None:
        sentence_count = max(1, round(len(sentences) * ratio))
    sentence_count = min(max(1, sentence_count), len(sentences))

    scores = score_sentences(sentences)
    ranked = sorted(range(len(sentences)), key=lambda i: (-scores[i], i))
    chosen = sorted(ranked[:sentence_count])
    return " ".join(sentences[index] for index in chosen)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Summarize text with sentence scoring.")
    parser.add_argument("input", nargs="?", default="-", help="Text file, or - for stdin")
    parser.add_argument("-n", "--sentences", type=int, help="Number of sentences to keep")
    parser.add_argument("-r", "--ratio", type=float, default=0.3, help="Fraction to keep (default 0.3)")
    parser.add_argument("-o", "--output", help="Write the summary to this file")
    parser.add_argument("--stats", action="store_true", help="Print input statistics to stderr")
    return parser


def read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8-sig")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.sentences is not None and args.sentences < 1:
        print("--sentences must be at least 1", file=sys.stderr)
        return 2
    if not 0 < args.ratio <= 1:
        print("--ratio must be between 0 and 1", file=sys.stderr)
        return 2

    text = read_input(args.input)
    summary = summarize(text, sentence_count=args.sentences, ratio=args.ratio)

    if args.stats:
        sentences = split_sentences(text)
        words = len(re.findall(r"\S+", text))
        print(f"input: {len(sentences)} sentence(s), {words} word(s)", file=sys.stderr)

    if args.output:
        Path(args.output).write_text(summary + "\n", encoding="utf-8")
        print(f"Summary written to {args.output}", file=sys.stderr)
    else:
        print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())