#!/usr/bin/env bash
# Offline repository checks. Needs bash and python3. No network, no external data.
# Confirms the generator is deterministic and the analyzer ranks the seeded-noisy
# rules to the top, that the low-volume guard suppresses a tiny 100%-false rule,
# that the source document matches its recorded hash, and that every local
# Markdown link resolves.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
pass=0; fail=0
ok()  { echo "PASS  $1"; pass=$((pass+1)); }
bad() { echo "FAIL  $1"; fail=$((fail+1)); }
check(){ if eval "$2"; then ok "$1"; else bad "$1"; fi; }

# 1. Every Python module imports/compiles and every shell script parses
for p in "$ROOT"/code/*.py; do
  check "python compiles: ${p#$ROOT/}" "python3 -m py_compile '$p'"
done
for s in "$ROOT"/validation/*.sh; do
  check "bash syntax: ${s#$ROOT/}" "bash -n '$s'"
done

# 2. The generator is deterministic: a fresh run matches the committed alerts.csv
( cd "$TMP" && python3 "$ROOT/code/make_alerts.py" >/dev/null )
check "generator writes 400 alerts"   "[ \"\$(tail -n +2 '$TMP/alerts.csv' | wc -l | tr -d ' ')\" = 400 ]"
check "generator is deterministic"     "diff -q '$TMP/alerts.csv' '$ROOT/data/alerts.csv' >/dev/null"

# 3. The analyzer ranks the three seeded-noisy rules into the top three
RANK="$(python3 "$ROOT/code/analyze.py" --input "$ROOT/data/alerts.csv" --output "$TMP/report.md")"
# Skip the header and separator rows; the first data row is the noisiest rule.
FIRST="$(awk '/^\| /{n++; if(n==3){print; exit}}' "$TMP/report.md")"
TOP3="$(awk '/^\| /{n++; if(n>=3 && n<=5) print}' "$TMP/report.md")"
check "noisiest rule is the curl rule"  "grep -q 'curl downloaded and executed script' <<<\"\$FIRST\""
check "seeded 'Impossible travel' in top 3" "grep -q 'Impossible travel sign-in' <<<\"\$TOP3\""
check "seeded 'New MFA device' in top 3"     "grep -q 'New MFA device added' <<<\"\$TOP3\""
check "exactly three tuning candidates"      "[ \"\$(grep -c '^- \\*\\*' '$TMP/report.md')\" = 3 ]"

# 4. The low-volume guard: a 2-alert, 100%-false rule must NOT be a candidate by
#    default, but a 11-alert 91%-false rule must be. Lowering the floor surfaces it.
GUARD="$(python3 "$ROOT/code/analyze.py" --input "$ROOT/validation/fixtures/tiny-rule.csv" --output "$TMP/guard.md")"
check "tiny rule suppressed by default"  "! grep -q '\\*\\*Rare login anomaly\\*\\*' '$TMP/guard.md'"
check "high-volume noisy rule flagged"   "grep -q '\\*\\*Noisy script rule\\*\\*' '$TMP/guard.md'"
LOW="$(python3 "$ROOT/code/analyze.py" --input "$ROOT/validation/fixtures/tiny-rule.csv" --min-alerts 1 --output "$TMP/low.md")"
check "lowering the floor surfaces it"   "grep -q '\\*\\*Rare login anomaly\\*\\*' '$TMP/low.md'"

# 5. Source document unchanged
python3 - "$ROOT" <<'PY' && ok "source document matches manifest" || bad "source document matches manifest"
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
for name, meta in json.loads((root / "evidence/source-manifest.json").read_text()).items():
    data = (root / "docs" / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == meta["sha256"] and len(data) == meta["bytes"], name
PY

# 6. Local Markdown links resolve
python3 - "$ROOT" <<'PY' && ok "all local Markdown links resolve" || bad "all local Markdown links resolve"
import pathlib, re, sys
root = pathlib.Path(sys.argv[1]); missing = []
for md in root.rglob("*.md"):
    for target in re.findall(r"\]\(([^)#\s]+)", md.read_text()):
        if not re.match(r"[a-z]+:", target) and not (md.parent / target).exists():
            missing.append(f"{md.relative_to(root)} -> {target}")
print(*missing, sep="\n") if missing else None
sys.exit(1 if missing else 0)
PY

echo; echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
