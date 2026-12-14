#!/usr/bin/env bash
set -euo pipefail
case "$BIDI_STRICT" in true|false) ;; *) echo 'strict must be true or false' >&2; exit 2;; esac
case "$BIDI_FAIL" in true|false) ;; *) echo 'fail-on-findings must be true or false' >&2; exit 2;; esac
case "$BIDI_FORMAT" in json|sarif) ;; *) echo 'format must be json or sarif' >&2; exit 2;; esac
if [[ -z "$BIDI_INPUT_PATH" ]]; then
  echo 'path is required' >&2
  exit 2
fi
# Inputs are data, never shell source.
python3 - "$BIDI_INPUT_PATH" "$BIDI_CONFIG" <<'PY'
from pathlib import Path
import sys
root = Path.cwd().resolve()
for value in sys.argv[1:]:
    if value and not (root / value).resolve().is_relative_to(root):
        print("Input and configuration must resolve within the workspace.", file=sys.stderr)
        sys.exit(2)
PY
report_dir="$(mktemp -d "$RUNNER_TEMP/bidi-audit.XXXXXX")"
report="$report_dir/report.$BIDI_FORMAT"
args=( "--$BIDI_FORMAT" --summary --max-file-bytes "${BIDI_MAX_FILE_BYTES:-0}" )
if [[ "$BIDI_STRICT" == true ]]; then args+=(--strict); fi
if [[ -n "$BIDI_CONFIG" ]]; then args+=(--config "$BIDI_CONFIG"); fi
status=0
python3 "$BIDI_ACTION_DIR/bidi_audit.py" "${args[@]}" -- "$BIDI_INPUT_PATH" > "$report" || status=$?
if [[ -s "$report" ]]; then
  printf 'report-path=%s\n' "$report" >> "$GITHUB_OUTPUT"
fi
printf 'exit-code=%s\n' "$status" >> "$GITHUB_OUTPUT"
if [[ "$status" == 1 && "$BIDI_FAIL" == false ]]; then exit 0; fi
exit "$status"
