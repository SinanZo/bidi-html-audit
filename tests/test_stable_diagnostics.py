"""Focused regression tests for direction heuristics and HTML attribute handling."""
import unittest
from bidi_audit import audit, expected_direction

class StableDiagnosticTests(unittest.TestCase):
    def codes(self, markup):
        return [f.code for f in audit(markup)]

    def test_english_inherits_rtl(self):
        self.assertEqual(self.codes('<html lang="ar" dir="rtl"><p lang="en">Hello</p>'), ['BIDI004'])

    def test_explicit_ltr(self):
        self.assertEqual(self.codes('<html lang="ar" dir="rtl"><p lang="en" dir="ltr">Hello</p>'), [])

    def test_ltr_root_rtl_warning(self):
        self.assertEqual(self.codes('<html lang="en" dir="rtl">'), ['BIDI004'])

    def test_duplicate_lang_first_wins(self):
        self.assertEqual(self.codes('<html lang="ar" lang="en" dir="rtl">'), ['BIDI005'])

    def test_duplicate_dir_first_wins(self):
        self.assertEqual(self.codes('<html lang="ar" dir="rtl" dir="ltr">'), ['BIDI005'])

    def test_direction_whitespace_invalid(self):
        self.assertEqual(self.codes('<html lang="en" dir=" ltr ">'), ['BIDI003'])

    def test_language_whitespace_invalid(self):
        self.assertEqual(self.codes('<html lang=" en ">'), ['BIDI002'])

    def test_empty_root_language(self):
        self.assertEqual(self.codes('<html lang=" ">'), ['BIDI001'])

    def test_private_use(self):
        self.assertEqual(self.codes('<html lang="x-example" dir="rtl">'), [])

    def test_extensions_not_scripts(self):
        self.assertEqual(expected_direction('ar-x-latn'), 'rtl')
        self.assertEqual(expected_direction('en-US-x-arab'), 'ltr')

    def test_positional_script(self):
        self.assertEqual(expected_direction('zh-yue-Latn'), 'ltr')
        self.assertEqual(expected_direction('az-Arab'), 'rtl')

    def test_unknown_script_does_not_guess(self):
        self.assertIsNone(expected_direction('ar-Zzzz'))

    def test_unknown_language_does_not_guess(self):
        self.assertIsNone(expected_direction('und'))

    def test_case_insensitive_metadata(self):
        self.assertEqual(self.codes('<HTML LANG="AR" DIR="RTL">'), [])

if __name__ == '__main__':
    unittest.main()
