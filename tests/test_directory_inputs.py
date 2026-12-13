"""Directory scan and CLI regression tests."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bidi_audit import main, expand_inputs

VALID = '<html lang="en"><p>Hello</p></html>'
WARNING = '<html lang="ar"><p>مرحبا</p></html>'

class DirectoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, relative, text=VALID):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def run_cli(self, *paths, strict=False):
        args = [str(p) for p in paths] + ['--json']
        if strict:
            args.append('--strict')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = main(args)
        return code, json.loads(out.getvalue())

    def test_recursive_and_case_insensitive(self):
        a = self.write('z.HTML')
        b = self.write('nested/a.htm')
        self.write('nested/ignore.txt')
        code, rows = self.run_cli(self.root)
        self.assertEqual(code, 0)
        self.assertEqual([r['file'] for r in rows], [str(a), str(b)])

    def test_sorted_files(self):
        b = self.write('b.html')
        a = self.write('a.html')
        self.assertEqual([p for p, err in expand_inputs([self.root])], [a, b])

    def test_overlapping_inputs_deduplicated(self):
        a = self.write('nested/a.html')
        code, rows = self.run_cli(a, self.root, self.root / 'nested', a)
        self.assertEqual(code, 0)
        self.assertEqual(len(rows), 1)

    def test_explicit_non_html_file_preserved(self):
        a = self.write('snippet.txt')
        code, rows = self.run_cli(a)
        self.assertEqual(code, 0)
        self.assertEqual(rows[0]['file'], str(a))

    def test_empty_directory_is_error(self):
        self.write('ignored.txt')
        code, rows = self.run_cli(self.root)
        self.assertEqual(code, 2)
        self.assertEqual(rows[0]['findings'][0]['code'], 'IO001')

    def test_warning_strict_behavior(self):
        self.write('nested/a.html', WARNING)
        self.assertEqual(self.run_cli(self.root)[0], 0)
        self.assertEqual(self.run_cli(self.root, strict=True)[0], 1)

    def test_missing_input_takes_precedence(self):
        self.write('a.html', WARNING)
        code, rows = self.run_cli(self.root, self.root / 'missing', strict=True)
        self.assertEqual(code, 2)
        self.assertEqual(len(rows), 2)

    def test_unreadable_utf8(self):
        (self.root / 'bad.html').write_bytes(b'\xff')
        code, rows = self.run_cli(self.root)
        self.assertEqual(code, 2)
        self.assertEqual(rows[0]['findings'][0]['code'], 'IO001')

    def test_walk_error_is_reported(self):
        def broken_walk(path, *, topdown, onerror, followlinks):
            onerror(PermissionError(13, 'denied', str(path)))
            return iter(())
        with patch('bidi_audit.os.walk', side_effect=broken_walk):
            code, rows = self.run_cli(self.root)
        self.assertEqual(code, 2)
        self.assertEqual(rows[0]['findings'][0]['code'], 'IO001')

    def test_links_skipped_and_explicit_link_rejected(self):
        a = self.write('nested/a.html')
        link = self.root / 'link.html'
        try:
            link.symlink_to(a)
            (self.root / 'loop').symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('Symbolic links unavailable')
        code, rows = self.run_cli(self.root)
        self.assertEqual(code, 0)
        self.assertEqual([r['file'] for r in rows], [str(a)])
        self.assertEqual(self.run_cli(link)[0], 2)

    @unittest.skipUnless(hasattr(os, 'mkfifo'), 'FIFO unavailable')
    def test_special_file_not_read(self):
        fifo = self.root / 'pipe.html'
        os.mkfifo(fifo)
        a = self.write('a.html')
        code, rows = self.run_cli(self.root)
        self.assertEqual(code, 0)
        self.assertEqual([r['file'] for r in rows], [str(a)])
        self.assertEqual(self.run_cli(fifo)[0], 2)


if __name__ == '__main__':
    unittest.main()
