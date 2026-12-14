"""Byte-boundary and reusable bilingual fixture tests."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from bidi_audit import main, read_html

ROOT = Path(__file__).resolve().parents[1]


class BoundedInputTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "fixture.html"

    def run_cli(self, paths, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = main([*map(str, paths), "--json", *args])
        return code, json.loads(out.getvalue())

    def test_exact_byte_limit_accepts_utf8_with_bom(self):
        raw = b"\xef\xbb\xbf" + '<html lang="ar" dir="rtl">مرحبا</html>'.encode()
        self.path.write_bytes(raw)
        code, rows = self.run_cli([self.path], "--strict", "--max-file-bytes", str(len(raw)))
        self.assertEqual((code, rows[0]["findings"]), (0, []))
        self.assertTrue(read_html(self.path, len(raw)).startswith("<html"))

    def test_one_byte_over_is_mandatory_io_failure(self):
        raw = '<html lang="en">Example</html>'.encode()
        self.path.write_bytes(raw)
        code, rows = self.run_cli([self.path], "--max-file-bytes", str(len(raw)-1))
        self.assertEqual(code, 2)
        self.assertEqual(rows[0]["findings"][0]["code"], "IO001")
        self.assertNotIn("Example", rows[0]["findings"][0]["message"])

    def test_zero_preserves_unlimited_behavior(self):
        self.path.write_text('<html lang="en">Example</html>', encoding="utf-8")
        self.assertEqual(self.run_cli([self.path], "--max-file-bytes", "0")[0], 0)

    def test_negative_and_invalid_limits_rejected(self):
        for value in ("-1", "not-a-number", "9"*40):
            with self.subTest(value=value), self.assertRaises(SystemExit) as cm:
                with contextlib.redirect_stderr(io.StringIO()):
                    main([str(self.path), "--max-file-bytes", value])
            self.assertEqual(cm.exception.code, 2)

    def test_invalid_utf8_is_io_failure(self):
        self.path.write_bytes(b"\xff\xfe")
        code, rows = self.run_cli([self.path], "--max-file-bytes", "100")
        self.assertEqual(code, 2)
        self.assertEqual(rows[0]["findings"][0]["code"], "IO001")

    def test_mixed_files_continue_after_limit(self):
        self.path.write_bytes(b"x"*100)
        good = self.path.with_name("good.html")
        good.write_text('<html lang="en">OK</html>', encoding="utf-8")
        code, rows = self.run_cli([self.path, good], "--max-file-bytes", "50")
        self.assertEqual(code, 2)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["findings"], [])

    def test_universal_newlines_preserve_diagnostic_location(self):
        for separator in (b"\r", b"\r\n", b"\n"):
            raw = separator.join((b'<html lang="en">', b'<p lang="ar">x</p>', b'</html>'))
            self.path.write_bytes(raw)
            code, rows = self.run_cli([self.path], "--strict", "--max-file-bytes", str(len(raw)))
            self.assertEqual(code, 1)
            self.assertEqual(rows[0]["findings"][0]["line"], 2)

    def test_limit_crosses_read_chunk_boundary(self):
        raw = b'<html lang="en">' + b"x"*65536 + b"</html>"
        self.path.write_bytes(raw)
        self.assertEqual(self.run_cli([self.path], "--max-file-bytes", str(len(raw)))[0], 0)
        self.assertEqual(self.run_cli([self.path], "--max-file-bytes", str(len(raw)-1))[0], 2)

    def test_bilingual_product_example_strict(self):
        code, rows = self.run_cli([ROOT/"examples/bilingual-product.html"], "--strict", "--max-file-bytes", "65536")
        self.assertEqual((code, rows[0]["findings"]), (0, []))


if __name__ == "__main__":
    unittest.main()
