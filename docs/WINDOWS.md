# Windows installation and troubleshooting

Use PowerShell with Python 3.10 or newer. The CLI works without administrator privileges. Prefer a virtual environment in your own project directory (not System32):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install bidi-html-audit==1.0.0
.\.venv\Scripts\bidi-html-audit.exe --help
```

If you installed with your usual Python interpreter, run:

```powershell
python -m pip show bidi-html-audit
python -m bidi_audit --help
```

If pip reports that the executable was installed in a Scripts directory not on PATH, the package can still work via the module command. To enable the short command for a user installation, use the exact Scripts directory printed by pip. You can also obtain the user Scripts directory for the selected interpreter:

```powershell
$scripts = python -c "import sysconfig; print(sysconfig.get_path('scripts', 'nt_user'))"
Test-Path (Join-Path $scripts "bidi-html-audit.exe")
```

If the result is True, add that directory to your user PATH via Windows Environment Variables (edit the user Path, add a new entry; keep all existing entries), then open a new terminal. For the current PowerShell session only:

```powershell
if (($env:Path -split ';') -notcontains $scripts) {
    $env:Path += ";$scripts"
}
bidi-html-audit --help
```

If Test-Path returns False, confirm that pip and python refer to the same installation; use `python -m pip install bidi-html-audit==1.0.0` with the intended interpreter. Do not add arbitrary folders to PATH or disable security policies.

## Functional smoke test

Run on synthetic HTML in a uniquely named temporary directory:

```powershell
$testDir = Join-Path $env:TEMP ("bidi-audit-" + [guid]::NewGuid())
New-Item -ItemType Directory $testDir | Out-Null
'<html lang="ar" dir="rtl"><body>مرحبا</body></html>' | Set-Content (Join-Path $testDir "valid.html") -Encoding utf8
'<html lang="ar" dir="ltr"><body>مرحبا</body></html>' | Set-Content (Join-Path $testDir "invalid.html") -Encoding utf8
python -m bidi_audit (Join-Path $testDir "valid.html") --strict
Write-Host "Valid exit code: $LASTEXITCODE"
python -m bidi_audit (Join-Path $testDir "invalid.html") --strict
Write-Host "Invalid exit code: $LASTEXITCODE"
python -m bidi_audit $testDir --json --summary --strict
```

Expected: valid exit 0; incorrect direction BIDI004 warning and strict exit 1; two path results, zero errors and one warning in the directory summary. JSON goes to stdout; the summary goes to stderr. Review paths before sharing reports. The temporary directory contains only your synthetic fixtures and can be removed when no longer needed.
