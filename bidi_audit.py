"""Offline static HTML language/direction checks; Python 3.10+, standard library."""
import argparse
from dataclasses import dataclass, asdict
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

RTL_LANGS = {'ar','fa','he','ur','ps','sd','yi','dv','ug','ckb'}
RTL_SCRIPTS = {'arab','hebr','thaa','nkoo','adlm','rohg','syrc','samr','mand'}
LTR_SCRIPTS = {'latn','cyrl','grek','deva','hans','hant'}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
LANG_SHAPE = re.compile(r'[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*\Z')

@dataclass(frozen=True)
class Finding:
    code: str
    line: int
    column: int
    message: str
    severity: str = 'error'


def expected_direction(lang):
    parts = lang.lower().split('-')
    # Explicit script overrides a language-level heuristic.
    for part in parts[1:]:
        if len(part) == 1:
            break
        if part in RTL_SCRIPTS:
            return 'rtl'
        if part in LTR_SCRIPTS:
            return 'ltr'
    if parts[0] in RTL_LANGS:
        return 'rtl'
    return None


class Auditor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.findings = []
        self.stack = []
        self.roots = 0

    def report(self, code, message, severity='error'):
        line, col = self.getpos()
        self.findings.append(Finding(code, line, col+1, message, severity))

    def handle_starttag(self, tag, attrs):
        self.inspect(tag, attrs, tag not in VOID)

    def handle_startendtag(self, tag, attrs):
        self.inspect(tag, attrs, False)

    def inspect(self, tag, attrs, push):
        values = dict(attrs)
        for key in ('lang','dir'):
            if sum(k == key for k, _ in attrs) > 1:
                self.report('BIDI005', f'Duplicate {key} attribute.')
        parent_lang, parent_dir = self.stack[-1][1:] if self.stack else ('','ltr')
        lang = (values.get('lang') or '').strip()
        direction = (values.get('dir') or '').strip().lower()
        if tag == 'html':
            self.roots += 1
            if self.roots > 1:
                self.report('BIDI006','Multiple html elements.')
            if not lang:
                self.report('BIDI001','Document html element needs a non-empty lang attribute.')
        if 'lang' in values and lang and not LANG_SHAPE.fullmatch(lang):
            self.report('BIDI002','Language tag has an unexpected syntax; verify BCP 47.')
        if 'dir' in values and direction not in ('ltr','rtl','auto'):
            self.report('BIDI003','dir must be ltr, rtl or auto.')
        effective_lang = lang if 'lang' in values else parent_lang
        effective_dir = direction if direction in ('ltr','rtl','auto') else parent_dir
        if tag == 'bdi' and 'dir' not in values:
            effective_dir = 'auto'
        if tag == 'html' or 'lang' in values or 'dir' in values:
            expected = expected_direction(effective_lang)
            if expected and effective_dir not in (expected,'auto'):
                self.report('BIDI004',f'Language/script suggests {expected}, but inherited or declared direction is {effective_dir}; review this context.','warning')
        if push:
            self.stack.append((tag, effective_lang, effective_dir))

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def audit(text, fragment=False):
    parser = Auditor()
    parser.feed(text)
    parser.close()
    if not fragment and not parser.roots:
        parser.findings.insert(0, Finding('BIDI000',1,1,'No explicit html element found; use --fragment for snippets.'))
    return parser.findings


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('files', nargs='+', type=Path)
    cli.add_argument('--fragment', action='store_true', help='Allow HTML snippets without an html root')
    cli.add_argument('--json', action='store_true', help='Emit machine-readable results')
    cli.add_argument('--strict', action='store_true', help='Fail on warnings as well as errors')
    args = cli.parse_args(argv)
    results, failed, io_failed = [], False, False
    for path in args.files:
        try:
            findings = audit(path.read_text(encoding='utf-8-sig'), args.fragment)
        except (OSError, UnicodeError) as exc:
            findings = [Finding('IO001',1,1,f'Could not read UTF-8 file ({type(exc).__name__}).')]
            io_failed = True
        failed |= any(f.severity == 'error' or args.strict for f in findings)
        results.append({'file':str(path),'findings':[asdict(f) for f in findings]})
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for result in results:
            for f in result['findings']:
                print(f"{result['file']}:{f['line']}:{f['column']}: {f['severity']} {f['code']} {f['message']}")
        print(f"Checked {len(results)} file(s); {sum(len(r['findings']) for r in results)} finding(s).")
    return 2 if io_failed else int(failed)


if __name__ == '__main__':
    sys.exit(main())
