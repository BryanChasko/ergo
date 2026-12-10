#!/usr/bin/env bash
# qualify 4 python tasks for the ergo study. scratch clones only; source repo is read via git clone.
set -u
O=~/code/bryanchasko/ergo/runs/qualification-20261202/python
S=$O/scratch
P=$O/patches
R=$O/results
LOG=$O/qualification.log
mkdir -p "$P" "$R"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=""

log() { printf '%s\n' "$*" >>"$LOG"; }

# reset scratch clone to base, drop untracked files
reset_to() {
	git -C "$S/$1" checkout -q -f "$2" && git -C "$S/$1" clean -fdxq
}

# run a verifier command in a clone; append output to log; echo exit code
verify() {
	local dir=$1
	shift
	log "--- [$(date -u +%FT%TZ)] cwd=$S/$dir cmd=$*"
	(cd "$S/$dir" && timeout 180 "$@") >>"$LOG" 2>&1
	local rc=$?
	log "--- exit=$rc"
	echo "$rc"
}

# qualify TASK BASE REF TESTFILE NODEID FIXTURE_KIND(ref|ref+assert_default|ref+assert_branch|ref+assert_default_only)
qualify() {
	local t=$1 base=$2 ref=$3 tfile=$4 node=$5 kind=$6
	local attempt rb rr rp
	for attempt in 1 2 3; do
		log "===== task=$t attempt=$attempt base=$base ref=$ref"
		reset_to "$t" "$base"
		# build test fixture in the scratch clone
		git -C "$S/$t" checkout -q "$ref" -- "$tfile"
		case "$kind" in
		ref) : ;;
		ref+assert_default) python3 "$O/fixtures/near_default.py" "$S/$t/$tfile" || {
			log "fixture failed"
			continue
		} ;;
		ref+assert_branch) python3 "$O/fixtures/daymaps_branch.py" "$S/$t/$tfile" || {
			log "fixture failed"
			continue
		} ;;
		esac
		git -C "$S/$t" diff "$base" -- tests/ >"$P/$t.test.patch"
		reset_to "$t" "$base"
		git -C "$S/$t" apply "$P/$t.test.patch" || {
			log "test patch failed to apply"
			continue
		}
		local tsha
		tsha=$(sha256sum "$P/$t.test.patch" | cut -d' ' -f1)
		rb=$(verify "$t" python3 -m pytest -q "$node")
		# reference source patch: everything outside tests/
		git -C "$S/$t" diff "$base" "$ref" -- . ':(exclude)tests' >"$P/$t.reference.patch"
		git -C "$S/$t" apply "$P/$t.reference.patch" || {
			log "reference patch failed to apply"
			continue
		}
		rr=$(verify "$t" python3 -m pytest -q "$node")
		rp=$(verify "$t" python3 -m pytest -q "$node")
		local q=no
		if [ "$rb" -ne 0 ] && [ "$rr" -eq 0 ] && [ "$rp" -eq 0 ]; then q=yes; fi
		printf 'task=%s attempt=%s base_exit=%s reference_exit=%s repeat_exit=%s test_patch_sha256=%s qualified=%s\n' \
			"$t" "$attempt" "$rb" "$rr" "$rp" "$tsha" "$q" >"$R/$t.env"
		if [ "$q" = yes ]; then return 0; fi
	done
	return 1
}

log "qualification start $(date -u +%FT%TZ)"
qualify py-shortlist-type 20cfd3f d264fa5 tests/test_cache.py tests/test_cache.py::test_type_keeps_only_that_format ref
qualify py-catalog-fallback 426f65d 804e837 tests/test_fill.py tests/test_fill.py::test_resolve_catalog_path_prefers_catalog_json ref
qualify py-near-venue-gap 4a2565b ed0d921 tests/test_mapper.py tests/test_mapper.py::test_venue_gap_compatibility ref+assert_default
qualify py-daymaps-label 629f852 4a2565b tests/test_daymaps.py tests/test_daymaps.py::test_single_venue_dot_label_collapses_to_count ref+assert_branch
log "qualification end $(date -u +%FT%TZ)"
