#!/bin/sh
# qualify.sh: command record for shard "mixed" (base 899cc22), run from mixed/.
# The steps below were run by hand in this order, one task at a time. This file
# has not been re-run end to end. Each verifier run is wrapped in unshare -rn
# (new network namespace, loopback only).
set -eu
SRC=~/code/chasko-labs/cloudcroft-disc-golf
BASE=899cc22
TASKS="mixed-plays-like mixed-scorecard-range mixed-hole-math mixed-survey-parse"
VERIFY="unshare -rn"
PY="env PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider"

# 1. scratch clones at base (work/ is the scratch root)
for t in $TASKS; do
	git clone --no-local --quiet "$SRC" "work/$t"
	git -C "work/$t" checkout --detach --quiet "$BASE"
done
(cd work/mixed-plays-like/backend && cargo fetch --locked) # setup, network allowed

# 2. test patch: edit the named test in the clone (no implementation edits), save diff
#    plays-like:      backend/plays-like/src/main.rs   add tests::non_finite_query_param_rejected
#    scorecard-range: backend/scorecard/src/main.rs    add tests::hole_zero_rejected
#    hole-math:       dataset/scripts/tests/test_build_holes.py   add import pytest + raises assertion
#    survey-parse:    dataset/scripts/tests/test_validate_survey.py   add comma-thousands assertion
for t in $TASKS; do
	git -C "work/$t" diff >"patches/$t.test.patch"
done

# 3. base: test patch applied, implementation at base. verifier must fail.
#    (cd work/mixed-plays-like/backend && $VERIFY env CARGO_NET_OFFLINE=true cargo test -p plays-like --offline)
#    (cd work/mixed-scorecard-range/backend && $VERIFY env CARGO_NET_OFFLINE=true cargo test -p scorecard --offline)
#    (cd work/mixed-hole-math && $VERIFY $PY dataset/scripts/tests/test_build_holes.py::test_plays_like_branches -q)
#    (cd work/mixed-survey-parse && $VERIFY $PY dataset/scripts/tests/test_validate_survey.py::test_parse_note_variants -q)
#    base exits recorded in manifest.json: 101, 101, 1, 1

# 4. reference: revert the clone to base, edit the implementation only, save diff
for t in $TASKS; do
	git -C "work/$t" checkout -- .
	# manual edit of the implementation file(s) listed in manifest.json ref_files
	git -C "work/$t" diff >"patches/$t.reference.patch"
	git -C "work/$t" checkout -- .
	git -C "work/$t" apply "$PWD/patches/$t.test.patch"
	git -C "work/$t" apply "$PWD/patches/$t.reference.patch"
done

# 5. reference: run each verifier twice under $VERIFY; logs in logs/<task>.reference.{1,2}.log
#    expected exits: 0, 0, 0, 0 for both runs

# 6. hashes
sha256sum patches/*.patch
