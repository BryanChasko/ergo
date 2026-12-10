# ergo harness facts (from the private ergo repo, 2026-12-04)

- model: amazon ergo, bedrock model id us.amazon.ergo-1.0, region us-west-2, called through the bedrock runtime converse api with tool use.
- harness: ergo_lab/agent.py. one python process runs a manifest of tasks (jsonl), --workers N runs N agents in parallel threads, each in its own git worktree of the signs repo.
- each agent gets tools: list_files, read_file, search_text, write_file, edit_file, merge_reference_map, add_sign_row, set_layout, run_fit (ik or fit_pose solver, side r or l), apply_fit, run_tests, run_checks, run_gate (four-host blender gate), export_clip, verify_clip, measure_two_hand, finish.
- finish refuses until tests, checks, the four-host gate, export and bake verification pass on the final source (and the two-hand metric for two-handed signs). the agent cannot claim done without evidence.
- blender runs on one shared spot gpu instance (g6.4xlarge). a file lock serializes gpu calls, so agents run model turns in parallel but queue for blender.
- budget guard: a shared token and cost budget stops the fleet when crossed.
- ergo never judges images. acceptance is a human eye review of playback sheets next to the reference stills.
- the lead agent (kiro) writes briefs and manifests, merges worktrees, runs the gates again, and builds the site. it does not author poses.
- where parallelism worked: run r5 ran 5 signs at once (goodbye, no, thank-you, yes done; question blocked). run r4 ran 2 (friend done, hello blocked).
- where it did not: friend left-arm repair ran serially (r11 to r15), one agent per run, and each fit_pose_left call took about 19 minutes of gpu time. that was slow and is the lesson: batch candidates in one blender pass and fan out agents on independent parts instead.
- a docs mode (added 2026-12-04) runs ergo agents on text tasks with writes limited to named files; this doc was drafted by one of three parallel docs agents (readme audit, asset provenance audit, this doc).
- runs-summary.json covers runs that wrote report.json; runs r2, r3, r7, r9, r12, r13 have no report.json and are not counted.

## corrections from the lead review (2026-12-04)

- the sign worktrees and harness live in private repos. this public repo shows the results (clips, sheets, docs), not the harness code.
- measure_two_hand measures wrist distance, index-tip distance and left-right asymmetry against the reference, in shoulder widths. it is not a contact score.
- the r4 friend "done" had a left arm that copied the right arm. eye review later found the mirror and the r11 to r15 runs tried to repair it.
- the lead did author one pose: the friend twist cap (end wrist set halfway between start and end orientation, 88 degrees from start instead of 176) after the owner saw the wrist wrung on fiona at frame 66. it is logged as manual work, not ergo work.
- the slow part of r11 to r15 was the serial loop: one agent, one four-host fit per turn, about 19 minutes per fit_pose_left call. the gpu lock was not the cause for a single agent; it matters when several agents queue.
- this doc, the readme audits and the asset provenance audit were written by ergo agents in docs mode, run as parallel fleets (3 agents, then 2, then 3).
