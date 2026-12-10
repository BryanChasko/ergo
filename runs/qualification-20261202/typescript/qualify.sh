#!/usr/bin/env bash
# qualification gate for the four ts tasks of the ergo study.
# offline only: npm ci --offline from the local npm cache, verifiers run in a
# network namespace (unshare -rn), no aws calls, no writes outside OUT.
# usage: bash qualify.sh
set -uo pipefail

SRC=~/code/chasko-labs/bryan-chasko-com
OUT=~/code/bryanchasko/ergo/runs/qualification-20261202/typescript
RUN=qualification-20261202
export npm_config_offline=true npm_config_audit=false npm_config_update_notifier=false
export CI=1 NO_UPDATE_NOTIFIER=1

LOG="$OUT/qualification.log"
EMPTY_SHA=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mkdir -p "$OUT/scratch" "$OUT/patches" "$OUT/logs" "$OUT/results" "$OUT/fixtures"
: >"$LOG"

# log goes to stderr so run_verifier can return its exit code through stdout
log() { printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" | tee -a "$LOG" >&2; }

# id | base | reference | verifier | test mode (none = verifier already fails at base, test patch empty)
TASKS=(
	"ts-editorial-format|985d4d1221e2|0aaeeffb|npx biome check data/reinvent26/editorial.json|none"
	"ts-s3-prefix|96bd229e4468|0e6bc297|npm run check:registry|none"
	"ts-writing-auth|517acaa4d5df|cacd396b|node --test tests/writing-data-auth/handler.test.mjs|auth"
	"ts-week-json|fb3e889a86d1|cf5b5984|npx biome check data/reinvent26/week.json|none"
)

# source tree fingerprint, to show the source repo was not touched
src_fp() {
	printf '%s %s\n' "$(git -C "$SRC" rev-parse HEAD)" \
		"$(git -C "$SRC" status --porcelain --untracked-files=all | sha256sum | cut -d' ' -f1)"
}
SRC_BEFORE=$(src_fp)
log "source fingerprint before: $SRC_BEFORE"

# run the verifier from the scratch clone with no network. $1 id, $2 phase label, $3 verifier
run_verifier() {
	local id=$1 phase=$2 cmd=$3
	local dir="$OUT/scratch/$id"
	(cd "$dir" && unshare -rn bash -c "$cmd") >"$OUT/logs/$id.$phase.log" 2>&1
	local rc=$?
	log "$id $phase exit=$rc :: $cmd"
	echo "$rc"
}

# write the writing-auth test patch: only the new test block, not the allowlist config line
make_auth_test_patch() {
	local dir=$1 ref=$2
	python3 - "$dir" "$ref" <<'PY'
import subprocess, sys
d, ref = sys.argv[1], sys.argv[2]
ref_text = subprocess.run(["git", "-C", d, "show", f"{ref}:tests/writing-data-auth/handler.test.mjs"],
                          capture_output=True, text=True, check=True).stdout
lines = ref_text.split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith('test("/writing/issues.json'))
end = next(i for i in range(start, len(lines)) if lines[i] == "});")
block = lines[start:end + 1] + [""]
path = f"{d}/tests/writing-data-auth/handler.test.mjs"
base_lines = open(path).read().split("\n")
at = next(i for i, l in enumerate(base_lines) if l.startswith('test("fetchJwks accepts'))
base_lines[at:at] = block
open(path, "w").write("\n".join(base_lines))
PY
}

# write the writing-auth allowlist config line (test fixture config, part of the reference change)
make_auth_config_part() {
	local dir=$1
	python3 - "$dir" <<'PY'
import sys
path = f"{sys.argv[1]}/tests/writing-data-auth/handler.test.mjs"
lines = open(path).read().split("\n")
i = next(i for i, l in enumerate(lines) if l == '\t\t"/writing/references.json",')
lines.insert(i + 1, '\t\t"/writing/issues.json",')
open(path, "w").write("\n".join(lines))
PY
}

for row in "${TASKS[@]}"; do
	IFS='|' read -r id base ref verifier mode <<<"$row"
	dir="$OUT/scratch/$id"
	res="$OUT/results/$id.kv"
	: >"$res"
	kv() { printf '%s=%s\n' "$1" "$2" >>"$res"; }

	log "== $id base=$base reference=$ref"
	rm -rf "$dir"
	git clone --no-local -q "$SRC" "$dir" || {
		log "$id clone failed"
		continue
	}
	git -C "$dir" checkout -q --detach "$base"
	kv base_sha "$(git -C "$dir" rev-parse HEAD)"
	kv reference_sha "$(git -C "$SRC" rev-parse "$ref")"
	kv verifier "$verifier"
	(cd "$dir" && npm ci --offline --ignore-scripts --no-audit --no-fund >"$OUT/logs/$id.npmci.log" 2>&1)
	kv npm_ci_exit "$?"

	# 1. test patch (base side)
	test_patch="$OUT/patches/$id.test.patch"
	if [[ "$mode" == "auth" ]]; then
		make_auth_test_patch "$dir" "$(git -C "$SRC" rev-parse "$ref")"
		git -C "$dir" diff -- tests >"$test_patch"
		git -C "$dir" checkout -q -- .
	else
		: >"$test_patch"
	fi
	kv test_patch_sha256 "$(sha256sum "$test_patch" | cut -d' ' -f1)"
	kv test_patch_bytes "$(wc -c <"$test_patch")"

	# 2. base run: apply test patch, verifier must fail
	if [[ -s "$test_patch" ]]; then git -C "$dir" apply "$test_patch" || log "$id test patch did not apply"; fi
	base_rc=$(run_verifier "$id" base "$verifier")
	kv base_exit "$base_rc"
	if [[ "$base_rc" == "0" ]]; then
		kv qualified false
		kv blocked_reason "base verifier passed; the gate needs it to fail"
		log "$id BLOCKED at base: verifier passed without the reference change"
		continue
	fi

	# 3. reference patch: reset scratch to base, apply test patch then reference patch
	git -C "$dir" checkout -q -- . && git -C "$dir" clean -fdq
	ref_patch="$OUT/patches/$id.reference.patch"
	git -C "$SRC" diff "$base" "$ref" -- . ':(exclude)tests/writing-data-auth/handler.test.mjs' >"$ref_patch"
	if [[ "$mode" == "auth" ]]; then
		make_auth_config_part "$dir"
		git -C "$dir" diff -- tests >>"$ref_patch"
		git -C "$dir" checkout -q -- .
	fi
	kv reference_patch_sha256 "$(sha256sum "$ref_patch" | cut -d' ' -f1)"
	kv reference_patch_bytes "$(wc -c <"$ref_patch")"

	if [[ -s "$test_patch" ]]; then git -C "$dir" apply "$test_patch"; fi
	git -C "$dir" apply "$ref_patch" || log "$id reference patch did not apply"
	# the working tree after both patches must equal the reference commit (tracked files) with no untracked files
	if git -C "$dir" diff --quiet "$ref" -- && [[ -z "$(git -C "$dir" ls-files --others --exclude-standard)" ]]; then
		kv tree_equals_reference true
	else
		kv tree_equals_reference false
		git -C "$dir" diff --stat "$ref" -- >"$OUT/logs/$id.tree-diff.log"
	fi
	ref_rc1=$(run_verifier "$id" reference-run1 "$verifier")
	ref_rc2=$(run_verifier "$id" reference-run2 "$verifier")
	kv reference_exit "$ref_rc1"
	kv repeat_exit "$ref_rc2"
	# identical repeat: exit codes match and the logs match after timing values are removed
	norm() { sed -E 's/[0-9]+(\.[0-9]+)?ms//g; s/duration_ms [0-9.]+//g' "$1"; }
	if [[ "$ref_rc1" == "$ref_rc2" ]] && cmp -s <(norm "$OUT/logs/$id.reference-run1.log") <(norm "$OUT/logs/$id.reference-run2.log"); then
		kv repeat_log_identical_ignoring_timings true
	else
		kv repeat_log_identical_ignoring_timings false
	fi
	kv repeat_log_bytes_identical "$(cmp -s "$OUT/logs/$id.reference-run1.log" "$OUT/logs/$id.reference-run2.log" && echo true || echo false)"
	kv attempts 1
	log "$id done"
done

SRC_AFTER=$(src_fp)
log "source fingerprint after:  $SRC_AFTER"
if [[ "$SRC_BEFORE" == "$SRC_AFTER" ]]; then
	log "source repo unchanged"
else
	log "SOURCE REPO CHANGED"
fi
