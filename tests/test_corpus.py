import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("prepare_corpus", Path(__file__).parents[1] / "scripts" / "prepare_corpus.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PageChunkingTests(unittest.TestCase):
    def test_short_page_preserves_conditions_together(self):
        text = "Siyah baskı\nYalnız uygun kağıtta.\nYaklaşık beş gün."
        self.assertEqual(module.split_page(text), [text])

    def test_long_page_covers_all_non_whitespace_and_limits_length(self):
        text = "\n".join(f"Koşul {i:04d}: model kapsamı, kullanım sınırı ve kaynak sayfası." for i in range(140))
        chunks = module.split_page(text, 600, 80)
        self.assertTrue(all(len(c) <= 600 for c in chunks))
        for i in range(140):
            self.assertTrue(any(f"Koşul {i:04d}:" in c for c in chunks), i)
        self.assertIn("Koşul 0139:", chunks[-1])

    def test_invalid_configuration_does_not_loop(self):
        with self.assertRaises(ValueError):
            module.split_page("x" * 1000, 400, 250)

    def test_empty_page_creates_no_record(self):
        self.assertEqual(module.split_page(" \n\n"), [])


if __name__ == "__main__":
    unittest.main()
