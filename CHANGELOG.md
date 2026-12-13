# Changelog

## 0.3.0 — Unreleased candidate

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
