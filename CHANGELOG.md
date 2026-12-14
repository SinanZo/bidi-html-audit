# Changelog

## Unreleased — P15 candidate

- Optional per-file HTML byte limit for CLI and composite action; mandatory IO001 failures retain exit code 2.
- Original bilingual reference fixture and reproducible support guidance; portable regression coverage.
- Existing MIT license and published v1.0.0 version unchanged.

## 1.0.0 — Release candidate

- Improve direction heuristics for common LTR languages and positional script subtags.
- Respect the first duplicate HTML attribute and flag invalid surrounding whitespace.
- Accept syntactically shaped private-use language tags without inferring their direction.
- Add cross-platform regression coverage, security policy and release verification instructions.
- Preserve diagnostic identifiers, report formats, exit codes and zero runtime dependencies.

## 0.5.0

- Add reusable composite GitHub Action for Linux runners with Python 3.10+.
- Support JSON/SARIF outputs, strict checks, configuration and controlled lint failure behavior.
- Validate action inputs, workspace path containment and integration behavior.
- Preserve CLI behavior and zero runtime dependencies.

## 0.4.0

- Add explicit JSON configuration and TOML configuration on Python 3.11+.
- Add rule disabling, exclusion patterns, severity filtering and stderr summaries.
- Add SARIF 2.1.0 output and regression coverage.
- Preserve default CLI behavior and zero runtime dependencies.

## 0.3.0

- Audit multiple files and recursively discover HTML files in directory inputs.
- Deduplicate repeated paths and report empty directories and scan errors.
- Skip discovered symbolic links and special files; reject explicit symbolic link inputs.
- Add directory and mixed-input regression coverage.

## 0.2.0

- Add standards-based Python package metadata and a console entry point.
- Add Python 3.10–3.14 test matrix and wheel/source distribution validation.
- Document source installation and contributor onboarding.
- Keep the seven diagnostic rules and existing CLI behavior unchanged.

## 0.1.0

- Initial static HTML language/direction auditor with seven diagnostics, JSON output and regression tests.
