"""Offline static HTML language/direction checks; Python 3.10+, standard library."""
import argparse
from dataclasses import dataclass, asdict
from html.parser import HTMLParser
import json
from fnmatch import fnmatchcase
from urllib.parse import quote
import os
import stat
from pathlib import Path
import re
import sys

RTL_LANGS = {'ar','fa','he','ur','ps','sd','yi','dv','ug','ckb'}
LTR_LANGS = {'en','fr','de','es','it','pt','nl','sv','da','no','fi','pl','cs','sk','ro','hu','tr','id','ms','vi','ru','uk','el','ja','ko','zh'}
RTL_SCRIPTS = {'arab','hebr','thaa','nkoo','adlm','rohg','syrc','samr','mand'}
LTR_SCRIPTS = {'latn','cyrl','grek','deva','hans','hant'}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
LANG_SHAPE = re.compile(r'(?:[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*|[xX](?:-[a-zA-Z0-9]{1,8})+)\Z')

@dataclass(frozen=True)
class Finding:
    code: str
    line: int
    column: int
    message: str
    severity: str = 'error'


def expected_direction(lang):
    parts = lang.lower().split('-')
    # A script is positional: after the primary language and optional extlangs.
    # Private-use and extension subtags are not script declarations.
    if parts[0] == 'x':
        return None
    index = 1
    while index < len(parts) and index <= 3 and len(parts[0]) <= 3 and len(parts[index]) == 3 and parts[index].isalpha():
        index += 1
    if index < len(parts):
        script = parts[index]
        if script in RTL_SCRIPTS:
            return 'rtl'
        if script in LTR_SCRIPTS:
            return 'ltr'
        if len(script) == 4 and script.isalpha():
            return None
    if parts[0] in RTL_LANGS:
        return 'rtl'
    if parts[0] in LTR_LANGS:
        return 'ltr'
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
        # HTML tokenization keeps the first occurrence of duplicate attributes.
        values = {}
        for key, value in attrs:
            values.setdefault(key, value)
        for key in ('lang','dir'):
            if sum(k == key for k, _ in attrs) > 1:
                self.report('BIDI005', f'Duplicate {key} attribute.')
        parent_lang, parent_dir = self.stack[-1][1:] if self.stack else ('','ltr')
        lang = values.get('lang') or ''
        direction = (values.get('dir') or '').lower()
        if tag == 'html':
            self.roots += 1
            if self.roots > 1:
                self.report('BIDI006','Multiple html elements.')
            if not lang.strip():
                self.report('BIDI001','Document html element needs a non-empty lang attribute.')
        if 'lang' in values and lang.strip() and not LANG_SHAPE.fullmatch(lang):
            self.report('BIDI002','Language tag has an unexpected syntax; verify BCP 47.')
        if 'dir' in values and direction not in ('ltr','rtl','auto'):
            self.report('BIDI003','dir must be ltr, rtl or auto.')
        effective_lang = lang if 'lang' in values else parent_lang
        effective_dir = direction if direction in ('ltr','rtl','auto') else parent_dir
        if tag == 'bdi' and 'dir' not in values:
            effective_dir = 'auto'
        if tag == 'html' or 'lang' in values or 'dir' in values:
            expected = expected_direction(effective_lang) if LANG_SHAPE.fullmatch(effective_lang) else None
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


def expand_inputs(paths, patterns=()):
    """Yield (path, error) in deterministic order without following discovered links."""
    seen = set()

    def unique(path):
        key = os.path.normcase(os.path.abspath(path))
        if key in seen:
            return False
        seen.add(key)
        return True

    for path in paths:
        if excluded(path, patterns):
            continue
        try:
            mode = path.lstat().st_mode
        except OSError as exc:
            if unique(path):
                yield path, f'Could not inspect input ({type(exc).__name__}).'
            continue
        if stat.S_ISLNK(mode):
            if unique(path):
                yield path, 'Symbolic link inputs are not supported.'
            continue
        if stat.S_ISREG(mode):
            if unique(path):
                yield path, None
            continue
        if not stat.S_ISDIR(mode):
            if unique(path):
                yield path, 'Input is not a regular file or directory.'
            continue

        errors = []
        found = False
        def on_error(exc):
            errors.append((Path(exc.filename or path), type(exc).__name__))

        for root, dirs, files in os.walk(path, topdown=True, onerror=on_error,
                                         followlinks=False):
            dirs[:] = sorted(d for d in dirs if not (Path(root) / d).is_symlink()
                             and not excluded(Path(root) / d, patterns))
            for name in sorted(files):
                candidate = Path(root) / name
                if candidate.suffix.lower() not in ('.html', '.htm') or excluded(candidate, patterns):
                    continue
                try:
                    mode = candidate.lstat().st_mode
                except OSError as exc:
                    errors.append((candidate, type(exc).__name__))
                    continue
                if not stat.S_ISREG(mode):
                    continue
                found = True
                if unique(candidate):
                    yield candidate, None
        for failed_path, kind in errors:
            yield failed_path, f'Could not scan directory entry ({kind}).'
        if not found and not errors and unique(path):
            yield path, 'No regular .html or .htm files found in directory.'


RULES = {
    'BIDI000': 'Missing explicit HTML root',
    'BIDI001': 'Missing document language',
    'BIDI002': 'Unexpected language tag syntax',
    'BIDI003': 'Invalid direction value',
    'BIDI004': 'Language and direction mismatch',
    'BIDI005': 'Duplicate metadata attribute',
    'BIDI006': 'Multiple HTML roots',
    'IO001': 'Input or scan failure',
}


def validate_options(raw):
    if not isinstance(raw, dict) or set(raw) - {'disable', 'exclude', 'strict', 'fragment'}:
        raise ValueError('Expected configuration object with disable, exclude, strict or fragment keys.')
    result = {}
    for key in ('strict', 'fragment'):
        value = raw.get(key, False)
        if type(value) is not bool:
            raise ValueError(f'{key} must be a boolean.')
        result[key] = value
    for key in ('disable', 'exclude'):
        value = raw.get(key, [])
        if not isinstance(value, list) or any(not isinstance(v, str) or not v.strip() for v in value):
            raise ValueError(f'{key} must be an array of non-empty strings.')
        result[key] = value
    if set(result['disable']) - (set(RULES) - {'IO001'}):
        raise ValueError('disable contains an unknown or non-disableable rule.')
    return result


def load_options(path):
    if path is None:
        return validate_options({})
    text = path.read_text(encoding='utf-8-sig')
    if path.suffix.lower() == '.json':
        raw = json.loads(text)
    elif path.suffix.lower() == '.toml':
        try:
            import tomllib
        except ImportError as exc:
            raise ValueError('TOML requires Python 3.11+; use JSON on Python 3.10.') from exc
        raw = tomllib.loads(text)
    else:
        raise ValueError('Configuration must have a .json or .toml extension.')
    return validate_options(raw)


def excluded(path, patterns):
    """Match POSIX-style globs against cwd-relative paths and their ancestors."""
    try:
        relative = Path(os.path.relpath(path))
    except ValueError:  # Different drive on Windows.
        relative = path.absolute()
    return any(fnmatchcase(p.as_posix(), pattern)
               for p in (relative, *relative.parents)
               for pattern in patterns)


def sarif_report(rows):
    results = []
    for row in rows:
        path = Path(os.path.abspath(row['file']))
        try:
            uri = quote(path.relative_to(Path.cwd()).as_posix(), safe='/')
        except ValueError:
            uri = path.as_uri()
        for finding in row['findings']:
            location = {'artifactLocation': {'uri': uri}}
            if finding['code'] != 'IO001':
                location['region'] = {'startLine': finding['line'],
                                      'startColumn': finding['column']}
            results.append({
                'ruleId': finding['code'],
                'level': finding['severity'],
                'message': {'text': finding['message']},
                'locations': [{'physicalLocation': location}],
            })
    return {
        '$schema': 'https://json.schemastore.org/sarif-2.1.0.json',
        'version': '2.1.0',
        'runs': [{
            'tool': {'driver': {
                'name': 'Bidi HTML Audit',
                'informationUri': 'https://github.com/SinanZo/bidi-html-audit',
                'rules': [{'id': code, 'shortDescription': {'text': description}}
                          for code, description in RULES.items()],
            }},
            'results': results,
        }],
    }


def nonnegative_bytes(value):
    """CLI limit, in bytes. Zero preserves the existing unlimited behavior."""
    try:
        limit = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected a nonnegative byte count") from exc
    if not 0 <= limit <= sys.maxsize - 1:
        raise argparse.ArgumentTypeError("expected a supported nonnegative byte count")
    return limit


class InputLimitError(ValueError):
    """A file exceeds the caller's explicit byte limit."""


def read_html(path, max_file_bytes=0):
    """Read at most limit + 1 bytes; never trust file size metadata alone."""
    with path.open("rb") as stream:
        if max_file_bytes:
            raw = bytearray()
            while len(raw) <= max_file_bytes:
                chunk = stream.read(min(65536, max_file_bytes + 1 - len(raw)))
                if not chunk:
                    break
                raw.extend(chunk)
                if len(raw) > max_file_bytes:
                    raise InputLimitError("HTML input exceeds configured byte limit")
        else:
            raw = stream.read()
    # Match the universal-newline semantics of the previous Path.read_text.
    return raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('files', nargs='+', type=Path, metavar='PATH',
                     help='Files or directories (recursively scan .html/.htm)')
    cli.add_argument('--fragment', action='store_true', help='Allow HTML snippets without an html root')
    formats = cli.add_mutually_exclusive_group()
    formats.add_argument('--json', action='store_true', help='Emit machine-readable results')
    formats.add_argument('--sarif', action='store_true', help='Emit SARIF 2.1.0 results')
    cli.add_argument('--config', type=Path, help='Explicit JSON or TOML configuration')
    cli.add_argument('--disable', action='append', default=[], metavar='RULE', help='Disable a diagnostic rule (repeatable)')
    cli.add_argument('--exclude', action='append', default=[], metavar='GLOB', help='Exclude a path pattern (repeatable)')
    cli.add_argument('--severity', choices=('all', 'error'), default='all', help='Filter displayed warnings only')
    cli.add_argument('--summary', action='store_true', help='Write unfiltered finding totals to stderr')
    cli.add_argument('--strict', action='store_true', help='Fail on warnings as well as errors')
    cli.add_argument('--max-file-bytes', type=nonnegative_bytes, default=0,
                     help='Reject HTML inputs over this byte count (0: unlimited; default)')
    args = cli.parse_args(argv)
    try:
        options = load_options(args.config)
        options['disable'].extend(args.disable)
        options['exclude'].extend(args.exclude)
        options = validate_options(options)
    except (OSError, ValueError) as exc:
        cli.error(f'Invalid configuration: {exc}')
    strict = args.strict or options['strict']
    fragment = args.fragment or options['fragment']
    disabled = set(options['disable'])
    results, failed, io_failed = [], False, False
    errors = warnings = 0
    for path, scan_error in expand_inputs(args.files, options['exclude']):
        if scan_error:
            findings = [Finding('IO001',1,1,scan_error)]
            io_failed = True
        else:
            try:
                findings = audit(read_html(path, args.max_file_bytes), fragment)
            except (OSError, UnicodeError) as exc:
                findings = [Finding('IO001',1,1,f'Could not read UTF-8 file ({type(exc).__name__}).')]
                io_failed = True
            except InputLimitError:
                findings = [Finding('IO001',1,1,'HTML input exceeds configured byte limit.')]
                io_failed = True
        findings = [f for f in findings if f.code not in disabled]
        errors += sum(f.severity == 'error' for f in findings)
        warnings += sum(f.severity == 'warning' for f in findings)
        failed |= any(f.severity == 'error' or strict for f in findings)
        visible = [f for f in findings if args.severity == 'all' or f.severity == 'error']
        results.append({'file':str(path),'findings':[asdict(f) for f in visible]})
    if not results:
        io_failed = True
        errors += 1
        results.append({'file': str(args.files[0]), 'findings': [asdict(
            Finding('IO001', 1, 1, 'No inputs remain after exclusions.'))]})
    if args.summary:
        print(f'{len(results)} path result(s); {errors} error(s); {warnings} warning(s).', file=sys.stderr)
    if args.sarif:
        print(json.dumps(sarif_report(results), ensure_ascii=False, indent=2))
    elif args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for result in results:
            for f in result['findings']:
                print(f"{result['file']}:{f['line']}:{f['column']}: {f['severity']} {f['code']} {f['message']}")
        print(f"Checked {len(results)} file(s); {sum(len(r['findings']) for r in results)} finding(s).")
    return 2 if io_failed else int(failed)


if __name__ == '__main__':
    sys.exit(main())
