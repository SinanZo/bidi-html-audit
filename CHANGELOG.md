# Changelog

## 0.5.0 — Unreleased candidate

- Add reusable composite GitHub Action for Linux runners with Python 3.10+.
- Support JSON/SARIF outputs, strict checks, configuration and controlled lint failure behavior.
- Validate action inputs, workspace path containment and integration behavior.
- Preserve CLI behavior and zero runtime dependencies.

## 0.4.0 — Pending release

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
