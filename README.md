# Bidi HTML Audit

Offline, dependency-free HTML linter for language and direction metadata in Arabic/English and other bidirectional interfaces. Intended for rendered HTML and static templates, not JSX source. No uploads, tokens, telemetry or network calls.

## Quick start

Requires Python 3.10+. From the repository root:

```sh
python bidi_audit.py examples/valid.html --strict
python bidi_audit.py examples/needs-review.html --json --strict
python -m unittest discover -s tests -v
```

The first example returns 0; the second returns 1. Use `--fragment` for snippets without a root. Exit codes: 0 no blocking findings, 1 lint failure, 2 file-read failure. Warnings only fail with `--strict`.

## Rules

| Code | Check |
|---|---|
| BIDI000 | Missing explicit HTML root in document mode |
| BIDI001 | Empty/missing root language |
| BIDI002 | Unexpected language-tag syntax |
| BIDI003 | Invalid direction value |
| BIDI004 | Language/script and direction mismatch (warning) |
| BIDI005 | Duplicate lang or dir attributes |
| BIDI006 | Multiple HTML elements |

## Limitations

Static heuristic only. Does not implement the HTML5 parsing algorithm, validate the full BCP 47 registry, inspect CSS or JavaScript, calculate Unicode bidi rendering, or certify WCAG compliance. Malformed/implicitly closed HTML can affect inheritance results. Direction mismatches are warnings for manual review. Test browser rendering, keyboard access and assistive technology separately.

## Contributing

Submit reproducible cases with expected and actual output and regression tests. Keep changes focused on real user needs. Use synthetic examples rather than customer content, secrets or private data.

## License

[MIT](LICENSE).
