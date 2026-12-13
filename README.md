# Bidi HTML Audit

Offline, dependency-free HTML linter for language and direction metadata in Arabic/English and other bidirectional interfaces. Intended for rendered HTML and static templates, not JSX source. No uploads, tokens, telemetry or network calls.

## Install from source

The distribution is not yet published on PyPI. Clone this repository, then from its root run:

```sh
python -m pip install .
bidi-html-audit examples/valid.html --strict
python -m bidi_audit examples/valid.html --strict
```

Installation may download build tools; the installed auditor itself has no runtime dependencies and makes no network requests. Use a virtual environment for installation.

## Quick start

Requires Python 3.10+. From the repository root:

```sh
python bidi_audit.py examples/valid.html --strict
python bidi_audit.py examples/needs-review.html --json --strict
python -m unittest discover -s tests -v
```

The first example returns 0; the second returns 1. Use `--fragment` for snippets without a root. Exit codes: 0 no blocking findings, 1 lint failure, 2 input, scan or file-read failure. Warnings only fail with `--strict`.

## Audit a directory

```sh
bidi-html-audit ./dist --json --strict
bidi-html-audit ./public ./landing.html
```

Directory inputs are scanned recursively for regular `.html` and `.htm` files (case-insensitive). Explicit regular file inputs may use any extension. Entries are visited in sorted order within each directory, and duplicate absolute paths are reported once. Discovered symbolic links and non-regular files are skipped; explicit symbolic link inputs are rejected. An empty directory, missing input or unreadable entry is reported as IO001 with exit code 2, even when other files have lint findings. JSON remains a list of per-path results. Scan only intended build or content directories; this is not a filesystem sandbox.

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

See [CONTRIBUTING.md](CONTRIBUTING.md) for development, testing and reporting instructions. Ask questions in [Discussions](https://github.com/SinanZo/bidi-html-audit/discussions). Submit reproducible cases with synthetic examples; never include customer content or secrets.

## License

[MIT](LICENSE).
