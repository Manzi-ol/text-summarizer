import tempfile
import unittest
from pathlib import Path

from text_summarizer import (
    content_words,
    main,
    score_sentences,
    split_sentences,
    summarize,
    word_frequencies,
)

ARTICLE = (
    "The city council approved a new budget on Monday. "
    "The budget funds three new parks and a library renovation. "
    "Residents had asked for parks for many years. "
    "The library renovation will start in spring. "
    "Council members said the budget keeps taxes flat. "
    "A public meeting will explain the budget next week."
)


class SentenceTests(unittest.TestCase):
    def test_split_sentences(self):
        self.assertEqual(split_sentences("One. Two! Three?"), ["One.", "Two!", "Three?"])

    def test_empty_text(self):
        self.assertEqual(split_sentences("   "), [])
        self.assertEqual(summarize(""), "")

    def test_content_words_drop_stopwords(self):
        words = content_words("The budget is for the new parks")
        self.assertIn("budget", words)
        self.assertIn("parks", words)
        self.assertNotIn("the", words)
        self.assertNotIn("is", words)


class ScoringTests(unittest.TestCase):
    def test_frequencies_count_repeats(self):
        counts = word_frequencies(["parks and budget", "parks again"])
        self.assertEqual(counts["parks"], 2)
        self.assertEqual(counts["budget"], 1)

    def test_scores_match_sentence_count(self):
        sentences = split_sentences(ARTICLE)
        scores = score_sentences(sentences)
        self.assertEqual(len(scores), len(sentences))
        self.assertTrue(all(score >= 0 for score in scores))


class SummaryTests(unittest.TestCase):
    def test_respects_sentence_count(self):
        summary = summarize(ARTICLE, sentence_count=2)
        self.assertEqual(len(split_sentences(summary)), 2)

    def test_keeps_original_order(self):
        summary = summarize(ARTICLE, sentence_count=3)
        sentences = split_sentences(ARTICLE)
        positions = [sentences.index(sentence) for sentence in split_sentences(summary)]
        self.assertEqual(positions, sorted(positions))

    def test_ratio(self):
        summary = summarize(ARTICLE, ratio=0.5)
        self.assertEqual(len(split_sentences(summary)), 3)

    def test_short_text_is_returned_whole(self):
        self.assertEqual(summarize("Only one sentence here."), "Only one sentence here.")

    def test_count_cannot_exceed_input(self):
        summary = summarize("One. Two.", sentence_count=99)
        self.assertEqual(len(split_sentences(summary)), 2)


class CliTests(unittest.TestCase):
    def test_reads_file_and_writes_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "article.txt"
            target = Path(tmp) / "summary.txt"
            source.write_text(ARTICLE, encoding="utf-8")
            code = main([str(source), "--sentences", "2", "-o", str(target)])
            self.assertEqual(code, 0)
            summary = target.read_text(encoding="utf-8").strip()
            self.assertEqual(len(split_sentences(summary)), 2)

    def test_rejects_bad_ratio(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "article.txt"
            source.write_text(ARTICLE, encoding="utf-8")
            self.assertEqual(main([str(source), "--ratio", "0"]), 2)


if __name__ == "__main__":
    unittest.main()