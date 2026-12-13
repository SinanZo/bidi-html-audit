# Contributing

Use [Discussions](https://github.com/SinanZo/bidi-html-audit/discussions) for questions and ideas. For reproducible defects use the issue template. Do not include confidential pages, customer information or credentials; construct a minimal synthetic HTML example.

## Local development

Use Python 3.10 or newer. Clone the repository, create a virtual environment, and run `python -m unittest discover -s tests -v` from its root. The source tests do not require third-party packages or network access. For packaging changes, install `build` and `twine` in the environment and run `python -m build` and `python -m twine check --strict dist/*`.

## Pull requests

Describe the problem, expected behavior, actual changes and regression evidence. Keep changes focused and respect the MIT license and third-party rights. Attribute genuine contributions accurately. Request review and wait for checks; passing tests do not establish full accessibility conformance. Do not create artificial activity or publish private information.
