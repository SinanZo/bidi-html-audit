"""Configuration and reporting regressions."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from bidi_audit import main, load_options, validate_options, sarif_report

class ReportingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.page = self.root / 'page space.html'
        self.page.write_text('<html lang="ar">', encoding='utf-8')

    def cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            code = main([str(self.page), *args])
        return code, out.getvalue(), err.getvalue()

    def config(self, value):
        path = self.root / 'config.json'
        path.write_text(json.dumps(value), encoding='utf-8')
        return str(path)

    def test_strict_config(self):
        code, out, _ = self.cli('--config', self.config({'strict': True}), '--json')
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)[0]['findings'][0]['code'], 'BIDI004')

    def test_disable_rule(self):
        code, out, _ = self.cli('--strict', '--disable', 'BIDI004', '--json')
        self.assertEqual((code, json.loads(out)[0]['findings']), (0, []))

    def test_invalid_rules_and_types(self):
        for data in ({'disable':['IO001']}, {'disable':['BAD']}, {'strict':1},
                     {'exclude':'x'}, {'unknown':True}, []):
            with self.subTest(data=data), self.assertRaises(ValueError):
                validate_options(data)

    def test_config_parse_error(self):
        path = self.root / 'invalid.json'
        path.write_text('{', encoding='utf-8')
        with self.assertRaises(SystemExit) as cm, contextlib.redirect_stderr(io.StringIO()):
            main([str(self.page), '--config', str(path)])
        self.assertEqual(cm.exception.code, 2)

    def test_toml(self):
        path = self.root / 'config.toml'
        path.write_text('strict = true\n', encoding='utf-8')
        if sys.version_info >= (3, 11):
            self.assertTrue(load_options(path)['strict'])
        else:
            with self.assertRaisesRegex(ValueError, '3.11'):
                load_options(path)

    def test_exclusion_all_is_error(self):
        code, out, _ = self.cli('--exclude', '*page space.html', '--json')
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out)[0]['findings'][0]['code'], 'IO001')

    def test_directory_pruning(self):
        sub = self.root / 'vendor'
        sub.mkdir()
        (sub / 'bad.html').write_text('<html>', encoding='utf-8')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = main([str(self.root), '--exclude', '*vendor', '--json'])
        self.assertEqual(code, 0)
        self.assertEqual([r['file'] for r in json.loads(out.getvalue())], [str(self.page)])

    def test_filter_does_not_hide_failure(self):
        code, out, err = self.cli('--strict', '--severity', 'error', '--summary', '--json')
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)[0]['findings'], [])
        self.assertIn('1 warning(s)', err)

    def test_sarif_rule_and_location(self):
        code, out, _ = self.cli('--sarif')
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data['version'], '2.1.0')
        run = data['runs'][0]
        self.assertEqual(len(run['tool']['driver']['rules']), 8)
        result = run['results'][0]
        self.assertEqual(result['ruleId'], 'BIDI004')
        loc = result['locations'][0]['physicalLocation']
        self.assertIn('page%20space.html', loc['artifactLocation']['uri'])
        self.assertEqual(loc['region']['startLine'], 1)

    def test_sarif_io_error_no_fake_line(self):
        data = sarif_report([{'file':'missing.html', 'findings':[{'code':'IO001','severity':'error','message':'missing','line':1,'column':1}]}])
        loc = data['runs'][0]['results'][0]['locations'][0]['physicalLocation']
        self.assertNotIn('region', loc)

    def test_formats_mutually_exclusive(self):
        with self.assertRaises(SystemExit) as cm, contextlib.redirect_stderr(io.StringIO()):
            main([str(self.page), '--sarif', '--json'])
        self.assertEqual(cm.exception.code, 2)

if __name__ == '__main__':
    unittest.main()
