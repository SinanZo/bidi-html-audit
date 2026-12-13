import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from bidi_audit import audit, main, expected_direction

class AuditTests(unittest.TestCase):
    def codes(self, text, fragment=False):
        return [f.code for f in audit(text, fragment)]
    def test_english(self):
        self.assertEqual(self.codes('<html lang="en"><p>Hello</p></html>'), [])
    def test_arabic(self):
        self.assertEqual(self.codes('<html lang="ar" dir="rtl"><p>مرحبا</p></html>'), [])
    def test_missing_dir(self):
        self.assertEqual(self.codes('<html lang="ar">'), ['BIDI004'])
    def test_persian(self):
        self.assertEqual(self.codes('<html lang="fa-IR" dir="ltr">'), ['BIDI004'])
    def test_nested_language(self):
        self.assertEqual(self.codes('<html lang="en"><p lang="ar">مرحبا</p></html>'), ['BIDI004'])
    def test_nested_direction(self):
        self.assertEqual(self.codes('<html lang="en"><p lang="ar" dir="rtl">مرحبا</p></html>'), [])
    def test_direction_inheritance(self):
        self.assertEqual(self.codes('<html lang="ar" dir="rtl"><div><p lang="fa">سلام</p></div>'), [])
    def test_auto(self):
        self.assertEqual(self.codes('<html lang="he" dir="auto">'), [])
    def test_bdi(self):
        self.assertEqual(self.codes('<html lang="en"><bdi lang="ar">اسم</bdi>'), [])
    def test_invalid_dir(self):
        self.assertEqual(self.codes('<html lang="en" dir="sideways">'), ['BIDI003'])
    def test_missing_lang(self):
        self.assertEqual(self.codes('<html dir="ltr">'), ['BIDI001'])
    def test_invalid_lang(self):
        self.assertEqual(self.codes('<html lang="en_US">'), ['BIDI002'])
    def test_duplicate(self):
        self.assertEqual(self.codes('<html lang="en" lang="en">'), ['BIDI005'])
    def test_multiple_roots(self):
        self.assertEqual(self.codes('<html lang="en"></html><html lang="en">'), ['BIDI006'])
    def test_fragment(self):
        self.assertEqual(self.codes('<p>Hello</p>', True), [])
        self.assertEqual(self.codes('<p>Hello</p>'), ['BIDI000'])
    def test_script_override(self):
        self.assertEqual(expected_direction('ar-Latn'), 'ltr')
        self.assertEqual(expected_direction('az-Arab'), 'rtl')
    def test_extension(self):
        self.assertEqual(expected_direction('en-x-arab'), 'ltr')
    def test_comment_not_markup(self):
        self.assertEqual(self.codes('<html lang="en"><!-- <p lang="ar"> --></html>'), [])
    def test_void_does_not_leak(self):
        self.assertEqual(self.codes('<html lang="ar" dir="rtl"><input dir="ltr" lang="en"><p lang="fa">'), [])
    def test_cli_warning_and_strict(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'page.html';p.write_text('<html lang="ar">')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([str(p),'--json']),0)
                self.assertEqual(json.loads(out.getvalue())[0]['findings'][0]['severity'],'warning')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(p),'--strict']),1)
    def test_cli_missing_file(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main([str(Path(d)/'missing.html')]),2)
    def test_location(self):
        f=audit('<html lang="en">\n  <p lang="ar">')[0]
        self.assertEqual((f.line,f.column),(2,3))

if __name__ == '__main__': unittest.main()
