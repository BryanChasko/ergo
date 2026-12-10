# friend twist cap, 2026-12-04

author: lead (core/build-lead), not an ergo agent. count it as manual work in the ergo comparison.
change: friend end wr and lwr = slerp(start, end, 0.5) = (0.2705, -0.6345, 0.6157), 88 deg from start instead of 176.
source: signs-wt-friend-twist, scripts/blender/render_host_shots.py friend SIGNS_END row.
export: blender-aws.sh friend-twist, CMD_EXIT 0. site build-sign-demo.sh exit 0. capture exit 0, pageErrors [] on 4 hosts. sheet exit 0.
not run: four-host gate, two-hand metrics. eye review pending (bryan).
