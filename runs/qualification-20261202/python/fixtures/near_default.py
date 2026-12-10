# scratch fixture only: add a default-value assertion to test_venue_gap_compatibility.
# with no near_venue_gap key in config, the cluster gap must use the module default.
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()
anchor = "\n\n\ndef test_anchor_wins_over_heavier_non_anchor"
if src.count(anchor) != 1:
    sys.exit("anchor not found once")
added = '''
    # scratch fixture: default near-venue gap when config omits near_venue_gap
    default_config = {
        "same_venue_gap": 0,
        "far_venue_gap": 60,
        "cluster_venues": ["Venetian", "Wynn/Encore", "Caesars Palace", "Caesars Forum"],
    }
    session_a = {"venue": "Venetian", "_end": datetime.fromisoformat("2026-12-01T10:00:00")}
    session_b = {"venue": "Wynn/Encore", "_start": datetime.fromisoformat("2026-12-01T10:40:00")}
    assert mapper._gap_needed(session_a, session_b, default_config) == 45
    assert mapper.NEAR_VENUE_GAP == 45'''
src = src.replace(anchor, added + anchor, 1)
open(path, "w", encoding="utf-8").write(src)
print("fixture written")
