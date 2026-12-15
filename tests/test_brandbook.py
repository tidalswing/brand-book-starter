import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
import brandbook as book


class BrandBookTests(unittest.TestCase):
    def setUp(self):
        self.data = book.load(Path(__file__).resolve().parents[1] / "example/brand.json")

    def test_wcag_extremes(self):
        self.assertAlmostEqual(book.contrast("#FFFFFF", "#000000"), 21)
        self.assertEqual(book.contrast("#333333", "#333333"), 1)

    def test_example_and_low_contrast(self):
        with redirect_stdout(io.StringIO()):
            self.assertTrue(book.report(self.data))
            self.data["colors"]["on_accent"] = self.data["colors"]["accent"]
            self.assertFalse(book.report(self.data))

    def test_invalid_hex_cannot_enter_css(self):
        bad = copy.deepcopy(self.data)
        bad["colors"]["ink"] = "#fff;color:red"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                book.load(path)

    def test_text_escaped_and_no_external_references(self):
        self.data["name"] = "<tag>"
        output = book.preview(self.data)
        self.assertIn("&lt;tag&gt;", output)
        self.assertNotIn("<tag>", output)
        self.assertNotIn("https://", output)
        self.assertNotIn("<script", output)
