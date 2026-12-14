# Release verification

Before a stable release, review the exact candidate and confirm all required CI jobs pass, including Linux Python 3.10–3.14, Windows/macOS endpoint tests, wheel and source distribution validation and Linux composite-action integration. Review the changed diagnostic behavior and obtain independent maintainer approval.

Build from the approved revision in a clean environment:

```sh
python -m pip install build twine
python -m build
python -m twine check --strict dist/*
python -m unittest discover -s tests -v
```

Record SHA-256 checksums using `hashlib.sha256(path.read_bytes()).hexdigest()` in a local Python script. Inspect wheel and source archive contents, install the wheel in a fresh virtual environment outside the source checkout, and exercise valid, invalid and missing-file CLI cases. Preserve the license and package metadata. Do not publish credentials or private build paths.

Create the release tag at the exact approved merge commit and confirm the package version matches. PyPI requires a maintainer-controlled account, available project name and approved publishing configuration; prefer trusted publishing if configured. No publishing workflow or credential is provisioned here. Marketplace listing requires the maintainer to review GitHub terms and publish the eligible action release. Neither service is claimed as published by CI.

After publication, verify the actual tag, release assets and installation from the intended distribution source. Record any external blockers separately. Do not claim WCAG conformance or complete HTML parsing.

## Manual v1.0.0 distribution workflow

The proposed `pypi-v1.yml` workflow builds only the existing v1.0.0 tag and checks the exact approved commit. It is manually dispatched from main and does not publish by default. After merge, run with publish unchecked and inspect downloadable distributions and SHA256SUMS. This build does not alter the release tag or source. Before enabling publication, confirm PyPI name availability and ownership, create a `pypi` GitHub environment with appropriate protection, and register a pending PyPI trusted publisher using repository owner `SinanZo`, repository `bidi-html-audit`, workflow `pypi-v1.yml`, environment `pypi`, and project `bidi-html-audit`. Only the maintainer may approve publication. Then explicitly dispatch with publish enabled. PyPI versions are immutable; do not retry a successfully published version. No API token is needed. Validate the actual PyPI page and install from PyPI afterward. Update the README only after publication is confirmed. This is a one-time v1.0.0 workflow, not a general release trigger.
