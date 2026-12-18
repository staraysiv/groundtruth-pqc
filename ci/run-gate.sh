#!/usr/bin/env bash
# Turns the action's inputs (IN_* environment variables) into gate arguments. Values are only ever passed as
# separate arguments, never evaluated, so an input can't run commands.
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
args=()
read -r -a scan <<< "$(printf '%s' "${IN_SCAN:-}" | tr '\n' ' ')"
[ "${#scan[@]}" -gt 0 ] || { echo "::error::the scan input names no files"; exit 2; }
args+=("${scan[@]}")
[ -n "${IN_OVERLAY:-}" ] && args+=(--overlay "$IN_OVERLAY")
[ -n "${IN_MIN_PRECISION:-}" ] && args+=(--min-precision "$IN_MIN_PRECISION")
[ -n "${IN_MIN_RECALL:-}" ] && args+=(--min-recall "$IN_MIN_RECALL")
[ -n "${IN_MIN_F1:-}" ] && args+=(--min-f1 "$IN_MIN_F1")
while IFS= read -r line; do
  line="$(printf '%s' "$line" | tr -d '[:space:]')"
  [ -n "$line" ] && args+=(--min-recall-for "$line")
done <<< "${IN_MIN_RECALL_FOR:-}"
[ -n "${IN_MAX_FALSE_ALARMS:-}" ] && args+=(--max-false-alarms "$IN_MAX_FALSE_ALARMS")
[ "${IN_REQUIRE_VALID_CBOM:-false}" = "true" ] && args+=(--require-valid-cbom)
[ -n "${IN_BASELINE:-}" ] && args+=(--baseline "$IN_BASELINE")
[ -n "${IN_MAX_DROP:-}" ] && args+=(--max-drop "$IN_MAX_DROP")
[ "${IN_ALLOW_NEW_MISSES:-false}" = "true" ] && args+=(--allow-new-misses)
[ "${IN_ALLOW_NEW_FALSE_ALARMS:-false}" = "true" ] && args+=(--allow-new-false-alarms)
[ -n "${IN_HISTORY:-}" ] && args+=(--history "$IN_HISTORY")
[ -n "${IN_NAME:-}" ] && args+=(--name "$IN_NAME")
[ -n "${IN_SCANNER_VERSION:-}" ] && args+=(--scanner-version "$IN_SCANNER_VERSION")
[ -n "${IN_WRITE_BASELINE:-}" ] && args+=(--write-baseline "$IN_WRITE_BASELINE")
report="${IN_REPORT:-groundtruth-gate.json}"
args+=(--junit "${IN_JUNIT:-groundtruth-gate.xml}" --json "$report")

python3 "$here/scoring/gate.py" "${args[@]}"
code=$?
if [ -n "${GITHUB_OUTPUT:-}" ]; then
  { [ "$code" -eq 0 ] && echo "result=pass" || echo "result=fail"; echo "report=$report"; } >> "$GITHUB_OUTPUT"
fi
[ "$code" -eq 1 ] && echo "::error title=groundtruth-pqc gate::the scanner failed the gate; see the job summary"
exit "$code"
