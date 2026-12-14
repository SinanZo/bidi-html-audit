# Bidi HTML Audit

[![PyPI version](https://img.shields.io/pypi/v/bidi-html-audit)](https://pypi.org/project/bidi-html-audit/) [![CI](https://github.com/SinanZo/bidi-html-audit/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/SinanZo/bidi-html-audit/actions/workflows/ci.yml) [![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[English](README.md) | [العربية](README.ar.md) | [PyPI](https://pypi.org/project/bidi-html-audit/) | [Releases](https://github.com/SinanZo/bidi-html-audit/releases)

Offline, dependency-free HTML linter for language and direction metadata in Arabic/English and other bidirectional interfaces. Intended for rendered HTML and static templates, not JSX source. No uploads, tokens, telemetry or network calls.

## Install from PyPI

Requires Python 3.10 or later. Install the published stable release in your Python environment:

```sh
python -m pip install bidi-html-audit==1.0.0
bidi-html-audit --help
```

If the console script is not on PATH, use the equivalent module command:

```sh
python -m bidi_audit --help
```

Point the tool at your own rendered HTML file or build directory, for example `bidi-html-audit ./dist --strict`. No runtime dependencies are required. See [Windows troubleshooting](docs/WINDOWS.md) for user-installation PATH warnings and virtual environments.

## Install from source

For development, clone this repository and run from its root:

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

## Configuration and reporting

Use explicit JSON configuration on Python 3.10+ or TOML on Python 3.11+ (no external parser dependency).

```sh
bidi-html-audit ./dist --config examples/audit-config.json --summary --sarif > audit.sarif
bidi-html-audit ./dist --exclude 'dist/vendor' --disable BIDI004 --json
```

Configuration accepts only `strict` and `fragment` booleans and `disable` and `exclude` arrays of strings. Command-line disable/exclude values are additive; CLI boolean flags enable settings but do not turn off configured flags. Only BIDI000–BIDI006 can be disabled; IO001 remains mandatory. Exclusions use case-sensitive shell-style matching against cwd-relative POSIX paths and their ancestors (a wildcard can span separators); matching directories are skipped. An entirely excluded input set fails with code 2.

Use `--severity error` to hide warnings in the report without changing the exit status. `--summary` writes enabled, unfiltered diagnostic totals to stderr. `--sarif` emits SARIF 2.1.0 JSON; paths outside the current directory use absolute file URIs, so review reports before sharing. GitHub upload and schema certification are not performed by this tool. Configuration errors exit 2 and are printed to stderr. Existing JSON output remains a per-path array.

## GitHub Actions integration

Use the published v1.0.0 tag to add this step to a Linux workflow after checkout and site build. Python 3.10+ must be available (3.11+ for TOML). Pin to the full reviewed release commit SHA in production; the tag below illustrates usage.

```yaml
- name: Audit generated HTML
  id: bidi
  uses: SinanZo/bidi-html-audit@v1.0.0
  with:
    path: dist
    strict: 'true'
    format: sarif
```

Inputs: path (required, one file or directory), config (optional), strict (default false), format (json or sarif, default json), fail-on-findings (default true). Input paths and configuration must resolve within the workspace. No token, package installation, upload or repository write is performed by the action. It is not a filesystem sandbox; use trusted runners and appropriate permissions.

Outputs: report-path is an absolute runner-local path when a report exists; exit-code is the auditor status when the auditor ran. Access the report in subsequent steps using `${{ steps.bidi.outputs.report-path }}`. Invalid settings can fail before outputs exist. Setting fail-on-findings to false permits lint failures (exit 1) only, not input errors (exit 2). Review reports before sharing. The action does not upload SARIF or manage Marketplace listings.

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

## Compatibility and stability

The CLI targets Python 3.10–3.14 on Linux, Windows and macOS. TOML requires Python 3.11+. The composite action targets Linux only. The v1 interface preserves the diagnostic codes, JSON array format and exit codes; heuristic improvements can expose new findings. BIDI004 is advisory unless strict mode is enabled. Supported LTR/RTL languages and scripts are conservative heuristics, not a complete language registry.

See [release verification](docs/RELEASE.md) and [security policy](SECURITY.md).

## Limitations

Static heuristic only. Does not implement the HTML5 parsing algorithm, validate the full BCP 47 registry, inspect CSS or JavaScript, calculate Unicode bidi rendering, or certify WCAG compliance. Malformed/implicitly closed HTML can affect inheritance results. Direction mismatches are warnings for manual review. Test browser rendering, keyboard access and assistive technology separately.

## Development candidate — bounded HTML and bilingual example

From the reviewed source checkout (not the installed v1.0.0 release):

    python bidi_audit.py examples/bilingual-product.html --strict --max-file-bytes 65536

The optional candidate flag rejects an HTML input larger than the configured number of bytes with IO001 and exit status 2, without reading beyond limit + 1 bytes. Zero is the backwards-compatible unlimited default. Other files are still processed. The composite action candidate accepts max-file-bytes as an optional string input; it never overrides a mandatory IO failure with fail-on-findings. This is a per-file limit, not a total scan budget or sandbox.

The synthetic example shows explicit language/direction, bidirectional isolation and CSS logical properties. Inspect actual browser reflow, focus and assistive-technology behavior independently. See [support](SUPPORT.md) for minimal reproducible reports. These candidate changes do not claim a new release or adoption.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development, testing and reporting instructions. Ask questions in [Discussions](https://github.com/SinanZo/bidi-html-audit/discussions). Submit reproducible cases with synthetic examples; never include customer content or secrets.

## License

[MIT](LICENSE).
