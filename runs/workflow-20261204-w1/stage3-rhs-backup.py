"""Host shots for README and docs. Reusable rig utility, not a one-off.

Runs headless on rocmaibox (Blender 4.4.0) against the sibling
sumerian-hosts fixtures. Renders go to the given output dir
(docs/assets/ or the asset pipeline), never /tmp.

Usage (rocmaibox, from a checkout of this repo or a copy of this file):

    blender -b --factory-startup --python-exit-code 1 \\
        -P scripts/blender/render_host_shots.py -- \\
        --out-dir docs/assets --shot full-body,signing-torso
    blender -b --factory-startup --python-exit-code 1 \\
        -P scripts/blender/render_host_shots.py -- \\
        --out-dir docs/assets --shot number-2,number-3,number-4

Shots: full-body (full body, true rest), signing-neutral (both
arms in the signing-ready stance), signing-torso (right arm
raised, flat hand, torso frame), face-neutral (110mm frontal
face framing, HEAD_NECK zeroed, bind face -- the brow-calibration
baseline), number-2/number-3/number-4 (ASL
number handshape close-ups, v0 drafts for reviewer tuning, NOT
reviewed), torso-{a,b,f,n1,n5,n2,n3,n4} (per-shape in-situ
torso framing: the location/tab witness for each chereme).

Rig facts baked in (see ADR 0003): imported hosts carry a
bindpose_offset Non-Linear Animation (NLA) strip that overrides pose
bones — the script clears animation data first. Finger flexion is
local Z negative (X is the bone roll axis). Amounts are 0.0 extended
to 1.0 full flex.
"""

import argparse
import importlib.util
import os
import sys
from pathlib import Path


def _load_handshapes():
    """Pose dicts for a/b/f/n1/n5/h live in pose_handshapes.py (single
    source of truth, shared with check 2); n2/n3/n4 live in NUMBERS
    below. Merged here so clips and torso shots resolve every
    handshape key. Import by path so this script stays runnable
    standalone."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "..", "spike-finger-articulation",
                       "pose_handshapes.py")
    spec = importlib.util.spec_from_file_location("pose_handshapes", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    shapes = dict(mod.SHAPES)
    shapes.update(NUMBERS)
    return shapes


HOST_NAME = os.environ.get("HOST_NAME", "cristine")

# Fixture root for host rigs. RIG_DIR overrides the default sibling
# blender-asl-cheremes (site) checkout so the pipeline runs on any
# workstation. The site repo sits next to this signs repo under
# ~/code/chasko-labs/ on rocm-aibox.
def _default_rig_base():
    if "RIG_DIR" in os.environ:
        return os.environ["RIG_DIR"]
    # Default: sibling site checkout (blender-asl-cheremes/fixtures/hosts)
    here = Path(__file__).resolve()
    site_hosts = here.parents[3] / "blender-asl-cheremes" / "fixtures" / "hosts"
    if site_hosts.is_dir():
        return str(site_hosts)
    # Fallback: explicit RIG_DIR required
    return None

RIG_BASE = _default_rig_base()


def rig_glb(host):
    """Fixture path for a host rig (cristine, fiona)."""
    if RIG_BASE is None:
        raise RuntimeError(
            "RIG_DIR not set and sibling site checkout not found. "
            "Set RIG_DIR to a rig folder (e.g. "
            "~/code/chasko-labs/blender-asl-cheremes/fixtures/hosts)"
        )
    return os.path.join(RIG_BASE, host, host + ".glb")


def _all_fcurves(action):
    """All fcurves on an action, Blender 4.x and 5.x compatible.

    Blender 5.x uses layered actions where fcurves live under
    layers[*].strips[*].channelbags[*] instead of action.fcurves.
    """
    try:
        return list(action.fcurves)
    except AttributeError:
        pass
    out = []
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for channelbag in getattr(strip, "channelbags", []):
                out.extend(channelbag.fcurves)
    return out


P = {
    "cristine_glb": rig_glb("cristine"),
    # Second-host trial (THANK-YOU chin-contact fix): HOST_NAME=fiona
    # swaps every shot to the Fiona fixture. Bone names are the shared
    # char:def_* set; proportions differ, so citation arms re-derive.
    "host_glb": rig_glb(HOST_NAME),
    "hand_res": (640, 360),
    "body_res": (960, 540),
    # Telephoto close-ups (110mm at 1.4m): excludes the face from
    # level addressee views; flattens finger perspective.
    "lens_hand": 110,
    "lens_face": 110,
    "lens_body": 50,
    "lens_full": 35,
    "lights": [("Key", (-0.4, -0.6, 0.6), 150, 0.5),
               ("Fill", (0.5, -0.3, 0.2), 60, 0.5),
               ("Rim", (0.0, 0.5, 0.4), 80, 0.5)],
    # Neutral chereme light for number close-ups: big soft frontal
    # sources, gentle rim for edge separation only (same rig as
    # pose_handshapes.py). Body shots keep the standard rig.
    "lights_soft": [("Key", (-0.3, -0.9, 0.4), 120, 1.0),
                    ("Fill", (0.5, -0.5, 0.0), 70, 1.0),
                    ("Rim", (0.0, 0.6, 0.5), 25, 0.5)],
}

FINGERS = ["fngThumb", "fngIndex", "fngMid", "fngRing", "fngPinky"]

# Chereme presets for number close-ups (mirrored in
# pose_handshapes.py -- keep the two dicts identical):
# cardinal numerals 1-5 cite PALM-IN (Vicars: isolated 1-5 are
# palm-back; the addressee sees the dorsal side), letters and
# digit-strings cite PALM-OUT. Cardinal pronation lives at the
# ELBOW (X roll is rigid distal rotation: zero mesh deformation)
# with a ZERO-twist wrist (bend only: flex + slight deviation).
# A 2.79 wrist-twist trial knotted the wrist mesh into a visible
# pinch/fold (verified damage, reverted same day) — never move
# the big rotation back to the wrist. Measured 2026-10-29,
# verified against Vicars number03 ground truth (frontality
# -0.94, knuckles out, thumb frame-left, smooth wrist).
# Letter arm is the long-standing presentation baseline from
# the cookbook (hand ~29cm forward, neutral wrist, palms flat).
# --chereme / CHEREME selects; IDLE_*/WRIST_* envs override.
CHEREMES = {
    "cardinal_numeral": {"sh": (0.0, -0.4, -0.2), "el": (-2.5, -0.5, 0.0),
                         "roll": 0.0, "flex": -1.0, "dev": 0.1},
    "letter_or_digit": {"sh": (0.0, -0.8, 0.15), "el": (0.0, -0.7, 0.0),
                        "roll": 0.0, "flex": 0.0, "dev": 0.0},
}

# Point hand (Batch-5): n1 fingers with the thumb tucked tighter
# against the palm -- in forward-point arms the n1 thumb reads as
# a dangling second digit (side-view verified). Numbers keep n1.
# Tuck values eye-verified on the YOU side view (Batch-5).
POINT_HAND = {"fngThumb": (1.1, 1.0, 0.8),
              "fngIndex": (0.05, 0.05, 0.05),
              "fngMid": (1.0, 1.0, 0.8), "fngRing": (1.0, 1.0, 0.8),
              "fngPinky": (1.0, 1.0, 0.8)}
# v0 number drafts: flexion per finger (A, B, C). Unreviewed.
# A joint may be an explicit Euler triple (thumb base needs an
# off-axis term to project laterally — see cookbook).
NUMBERS = {"p1": dict(POINT_HAND),
    "n2": {"fngThumb": (0.9, 0.7, 0.5), "fngIndex": (0.05, 0.05, 0.05),
           "fngMid": (0.05, 0.05, 0.05), "fngRing": (1.0, 1.0, 0.8),
           "fngPinky": (1.0, 1.0, 0.8)},
    "n3": {"fngThumb": ((0.35, 0.0, -0.05), 0.05, 0.05),
           "fngIndex": (0.05, 0.05, 0.05),
           "fngMid": (0.05, 0.05, 0.05), "fngRing": (1.0, 1.0, 0.8),
           "fngPinky": (1.0, 1.0, 0.8)},
    "n4": {"fngThumb": (0.9, 0.7, 0.5), "fngIndex": (0.05, 0.05, 0.05),
           "fngMid": (0.05, 0.05, 0.05), "fngRing": (0.05, 0.05, 0.05),
           "fngPinky": (0.05, 0.05, 0.05)},
    # v0 number drafts, palm-forward family: 6-9 touch one digit to
    # the thumb, palm out (Lifeprint numbers1-10; wikihow/quizlet
    # cross-check). Unreviewed.
    # 6: index+middle+ring up, pinky folded to the thumb
    # (Lifeprint 6: thumb tip touches pinky tip). Thumb curl alone
    # floors at an 11.3mm skin gap (108d73c probe); certified contact
    # needs the thumb-base euler term too: base (0.3,0,-0.55) swings
    # the tip ulnar, B/C (0.8,0.1) lands it, pinky (0.8,0.7,0.6)
    # meets it. Skin probe: 0.2mm target gap, 11.2mm margin.
    "n6": {"fngThumb": ((0.3, 0.0, -0.55), 0.8, 0.1),
           "fngIndex": (0.05, 0.05, 0.05),
           "fngMid": (0.05, 0.05, 0.05),
           "fngRing": (0.05, 0.05, 0.05),
           "fngPinky": (0.8, 0.7, 0.6)},
    # 7: pinky+middle+index up, ring folded to the thumb.
    # Thumb-contact validated 2026-11-06: dorsal + profile close-ups show
    # thumb tip on ring tip (skin record 2.2mm, commit 108d73c).
    "n7": {"fngThumb": ((0.3, 0.0, -0.2), 0.6, 0.5),
           "fngIndex": (0.05, 0.05, 0.05),
           "fngMid": (0.05, 0.05, 0.05),
           "fngRing": (0.8, 0.7, 0.6),
           "fngPinky": (0.05, 0.05, 0.05)},
    # 8: index+ring+pinky up, middle folded to the thumb.
    "n8": {"fngThumb": ((0.3, 0.0, -0.2), 0.5, 0.4),
           "fngIndex": (0.05, 0.05, 0.05),
           "fngMid": (0.8, 0.7, 0.6),
           "fngRing": (0.05, 0.05, 0.05),
           "fngPinky": (0.05, 0.05, 0.05)},
    # 9: thumb-index circle (ASLLVD labels this token F) plus
    # middle+ring+pinky up.
    "n9": {"fngThumb": ((-0.7, 0.0, -0.4), 0.5, 0.3),
           "fngIndex": ((0.0, -0.1, -0.8), 0.5, 0.3),
           "fngMid": (0.05, 0.05, 0.05),
           "fngRing": (0.05, 0.05, 0.05),
           "fngPinky": (0.05, 0.05, 0.05)},
}

FLAT_HAND = {"fngThumb": (0.08, 0.04, 0.02),
             "fngIndex": (0.01, 0.01, 0.01),
             "fngMid": (0.02, 0.015, 0.01), "fngRing": (0.035, 0.02, 0.01),
             "fngPinky": (0.05, 0.03, 0.02)}

# Relaxed hand for rest / ready / non-dominant staging: fingers
# slightly flexed with the natural cascade (curl increasing
# index -> pinky; uniform curl reads as a claw on a mannequin),
# wrists straight. Never a citation handshape. Per-hand split:
# the right hand's cascade is phase-shifted by one finger (its
# index takes the left mid value, mid takes ring, ring takes
# pinky, pinky stays at the band ceiling) so the two hands are
# no longer mirror-identical. All A values stay in 0.02-0.14.
RELAXED_HAND_L = {"fngThumb": (0.20, 0.12, 0.05),
                  "fngIndex": (0.06, 0.04, 0.02),
                  "fngMid": (0.08, 0.06, 0.03), "fngRing": (0.11, 0.08, 0.04),
                  "fngPinky": (0.14, 0.10, 0.05)}
RELAXED_HAND_R = {"fngThumb": (0.20, 0.12, 0.05),
                  "fngIndex": (0.08, 0.06, 0.03),
                  "fngMid": (0.11, 0.08, 0.04), "fngRing": (0.14, 0.10, 0.05),
                  "fngPinky": (0.14, 0.11, 0.06)}
RELAXED_HAND = RELAXED_HAND_L

# Clasped hands for interpreter neutral: A-joint flexion
# alternates index->pinky between the hands (L high/low/high/
# low, R low/high/low/high) so the extended fingertips interleave
# along the centre seam instead of colliding tip-to-tip. The
# left thumb triple is more opposed (all three joints flexed
# further) so the thumbs cross rather than mirror.
CLASP_HAND_L = {"fngThumb": (0.45, 0.30, 0.18),
                "fngIndex": (0.35, 0.24, 0.12),
                "fngMid": (0.12, 0.08, 0.04), "fngRing": (0.35, 0.24, 0.12),
                "fngPinky": (0.12, 0.08, 0.04)}
CLASP_HAND_R = {"fngThumb": (0.20, 0.12, 0.05),
                "fngIndex": (0.12, 0.08, 0.04),
                "fngMid": (0.35, 0.24, 0.12), "fngRing": (0.12, 0.08, 0.04),
                "fngPinky": (0.35, 0.24, 0.12)}

# Non-dominant arm while the dominant hand signs (torso shots):
# upper arm near the torso, elbow tucked and moderately flexed,
# hand resting at the lower signing space -- not the stiff
# unposed bind diagonal. Shoulder Z takes the same sign as the
# right side on this rig (measured; +Z abducts both arms).
NONDOM_SHOULDER = (0.0, -0.18, -0.30)
NONDOM_ELBOW = (0.0, -1.10, 0.0)

# Slight natural head set on the neck, shared by the body
# stances: real signers hold the head a few degrees off level
# (reference frames: ear-line vs shoulder-line median ~10deg,
# p25 ~6deg; our unposed head measured 0.9deg -- the mannequin
# tell). Subtle pitch + roll, never a grammatical non-manual.
HEAD_NECK = ("char:def_c_neckB", (0.08, 0.0, 0.12))

# Standing stance: the bind pose sets the ankles ~0.49m apart
# (A-frame power stance). Thigh Y -0.14 measured on the rig
# brings the ankles to +-0.155m -- under the shoulders
# (+-0.145m), a relaxed shoulder-width stand.
STANCE_LEGS = [("char:def_l_thigh", (0.0, -0.14, 0.0)),
               ("char:def_r_thigh", (0.0, -0.14, 0.0))]

# Relaxed weight shift for rest / interpreter-neutral only (never
# the active signing torso): pelvis translated toward the
# character's left (+X) foot, spine tilting back so the shoulders
# stay near centre, neck counter-tilting by the full spine total
# so the head keeps the HEAD_NECK set. Measured on the rig
# (survey_joints.py): hip centre +16mm, shoulders +2mm, so
# hip_center_shift_m = +0.014 and shoulder_height_delta_m =
# +0.013 (right shoulder lower); ankles stay within 1mm of the
# STANCE_LEGS positions because the thigh Y offsets below swing
# both ankles back -16mm against the pelvis translation (left
# leg near vertical under the shifted hip, right leg trailing).
# Spine local Z is the lateral-tilt axis; thigh local Y is the
# frontal swing axis and takes opposite signs per side.
WEIGHT_SHIFT_HIP = ("char:def_c_hip", (1.6, 0.0, 0.0))  # 1.6 local = 16mm world (0.01 rig scale)
WEIGHT_SHIFT = [("char:def_c_spineA", (0.0, 0.0, 0.032)),
                ("char:def_c_spineB", (0.0, 0.0, 0.009)),
                ("char:def_c_spineC", (0.0, 0.0, 0.003)),
                ("char:def_c_neckA", (0.0, 0.0, -0.022))]
# HEAD_NECK with the other half of the neck counter-tilt
# (-0.022 total across neckA + neckB cancels the +0.044 spine).
WEIGHT_SHIFT_HEAD_NECK = ("char:def_c_neckB", (0.08, 0.0, 0.098))
WEIGHT_SHIFT_LEGS = [("char:def_l_thigh", (0.0, -0.157, 0.0)),
                     ("char:def_r_thigh", (0.0, -0.123, 0.0))]

# Face: NO neutral face set is applied. Probe of cristine.glb
# (2026-10-30): no shape keys on any mesh (shape_keys is None
# everywhere); the face is driven by DEF bones (brow A/B/C,
# lids, jaw, lips). A symmetric bone-location set (brows/lids
# -0.30/-0.22 local Y, jaw -0.02) was tried and REVERTED the
# same day: at torso scale the brows sat asymmetric (one flat,
# one arched) and the mouth pursed -- the mirrored face bones
# do not take the same local offset symmetrically.
#
# Per-side brow calibration was measured and REVERTED (bind
# face ships, no brow constant is applied): on the face-neutral
# shot (HEAD_NECK zeroed, scripts/qa/measure_brows.py, 3x crop)
# the bind brow-peak-to-eye-line distances are char-R 177.9px /
# char-L 173.0px (gap 4.9px; character-left renders image-right,
# marker-verified via scripts/qa/sweep_brows.py). Brow location
# local-Y is vertical (+Y up, same world sign both sides: +0.5
# local = +5mm world Z per bone; the old symmetric set failed
# on skin response, not axes), and char-L +0.05 / char-R -0.05
# (A/B/C together, 0.05 steps) levels the level face to
# 176.3px / 176.1px (gap 0.2px, mouth/lid pixels unchanged).
# It does NOT ship: at signing-torso scale those offsets move
# the brow peak <1px (measured gap 7.8px -> 8.0px, visually
# indistinguishable), because the torso brow gap has the
# opposite sign and is HEAD_NECK tilt + three-quarter camera
# geometry, not brow skin. Leveling the torso image via brow
# bones would need ~0.3+ local Y and would wreck the level
# face. Revisit only with a head-set/camera change in scope.


def load_host(glb_path):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    # Pick the newly imported rig from the current scene: stale
    # datablocks from earlier shots in the same process linger in
    # bpy.data and must not be posed instead.
    fresh = [o for o in bpy.context.scene.objects
             if o.type == "ARMATURE" and o not in before]
    rig = fresh[0] if fresh else next(
        o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    if rig.animation_data is not None:
        rig.animation_data_clear()
    return rig


def pose_bones(rig, specs):
    """specs: list of (bone_name, (x, y, z)). Returns posed count."""
    import bpy
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    posed_count = 0
    for bone_name, joint_rot in specs:
        pose_bone = rig.pose.bones.get(bone_name)
        if pose_bone is None:
            continue
        pose_bone.rotation_mode = "XYZ"
        pose_bone.rotation_euler = joint_rot
        posed_count += 1
    bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")
    return posed_count


def pose_locations(rig, specs):
    """specs: list of (bone_name, (x, y, z)) pose-bone locations.
    Returns posed count. Location units are rig-local (0.01 world
    scale, so 1.0 = 10mm world)."""
    import bpy
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    posed_count = 0
    for bone_name, location in specs:
        pose_bone = rig.pose.bones.get(bone_name)
        if pose_bone is None:
            continue
        pose_bone.location = location
        posed_count += 1
    bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")
    return posed_count


def hand_specs(side, angles):
    # A joint value is a flexion scalar (applied as (0, 0, -v)) or
    # an explicit Euler triple for joints like the thumb base that
    # need off-axis components (see cookbook "How to read a pose").
    out = []
    for finger, (curl_a, curl_b, curl_c) in angles.items():
        for joint, joint_value in (("A", curl_a), ("B", curl_b),
                                   ("C", curl_c)):
            if isinstance(joint_value, tuple):
                joint_rot = tuple(joint_value)
            else:
                joint_rot = (0, 0, -joint_value)
            out.append(("char:def_%s_%s%s" % (side, finger, joint),
                        joint_rot))
    return out


def aim_camera(target, offset, lens):
    import bpy
    camd = bpy.data.cameras.new("ShotCam")
    camd.lens = lens
    cam = bpy.data.objects.new("ShotCam", camd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.location = (target[0] + offset[0], target[1] + offset[1],
                    target[2] + offset[2])
    emp = bpy.data.objects.new("ShotTgt", None)
    bpy.context.scene.collection.objects.link(emp)
    emp.location = target
    con = cam.constraints.new("TRACK_TO")
    con.target = emp
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"


def three_point_lights(target, rig=None):
    import bpy
    for nm, off, energy, size in (rig if rig is not None
                                 else P["lights"]):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(nm, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = (target[0] + off[0], target[1] + off[1],
                       target[2] + off[2])


def render_still(path, resolution):
    import bpy
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception:
        scene.render.engine = "BLENDER_EEVEE"
    # High temporal samples: neutral light exposes EEVEE noise as
    # speckle on skin. See pose_handshapes.py.
    try:
        scene.eevee.taa_render_samples = 64
    except Exception:
        pass
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def world_of(rig, bone):
    import bpy
    bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones[bone].head


def shot_full_body(out):
    import bpy
    rig = load_host(P["host_glb"])
    specs = hand_specs("l", RELAXED_HAND_L) + hand_specs("r", RELAXED_HAND_R)
    # True rest stance (research doc section 5): tall spine, upper
    # arms hanging at the sides with abduction under 20 deg, elbows
    # only slightly bent, wrists straight, loose fingers. Hands rest
    # at the thighs -- this is the between-signs rest a native
    # signer returns to, not a raised ready pose. Shoulder Z is
    # mirrored per side (same-sign Z abducted one arm and adducted
    # the other, the old asymmetric stance).
    # FULL_ARM="shy,shz,el" overrides for posing trials (true axes:
    # shoulder Y- = forward flexion, elbow Y- = flexion).
    import os
    try:
        shoulder_y, shoulder_z, elbow_flex = (
            float(value) for value in os.environ["FULL_ARM"].split(","))
    except KeyError:
        shoulder_y, shoulder_z, elbow_flex = (-0.08, -0.35, -0.30)
    # NOTE: shoulder Z carries the SAME sign on both sides of
    # this rig (measured: +Z abducts both arms); do not mirror it.
    specs += [("char:def_l_shoulder", (0, shoulder_y, shoulder_z)),
              ("char:def_r_shoulder", (0, shoulder_y, shoulder_z)),
              ("char:def_l_elbow", (0, elbow_flex, 0)),
              ("char:def_r_elbow", (0, elbow_flex, 0)),
              WEIGHT_SHIFT_HEAD_NECK] + WEIGHT_SHIFT + WEIGHT_SHIFT_LEGS
    posed_count = pose_bones(rig, specs)
    posed_count += pose_locations(rig, [WEIGHT_SHIFT_HIP])
    aim_target = (0.0, 0.0, 1.05)
    aim_camera(aim_target, (0.0, -5.2, 0.6), P["lens_full"])
    three_point_lights(aim_target)
    render_still(out, P["body_res"])
    print("RENDER_OK %s posed=%d" % (out, posed_count))


def shot_signing_neutral(out):
    """Interpreter neutral: the between-signs stance a working
    interpreter actually holds -- hands gently clasped at the
    waist in front of the torso, upper arms hanging relaxed,
    elbows soft, feet shoulder-width. NOT raised forearms: a
    frozen guard stance is a gaming idle, and reference photos
    of interpreters at rest show hands low, central, and loose
    (reference-images/interpreter/, Wikimedia Commons)."""
    rig = load_host(P["host_glb"])
    specs = hand_specs("l", CLASP_HAND_L) + hand_specs("r", CLASP_HAND_R)
    # Measured on the rig (joint sweep): shoulder X twist turns
    # the flexed forearm medially; X ~1.0-1.15 with elbow
    # -0.82/-0.90 lands the wrists at (+-0.10, -0.11, 1.13) --
    # meeting at the waist, ~11cm in front of the body, right
    # hand a touch higher (a loose clasp, not a mirror pose).
    specs += [("char:def_l_shoulder", READY_POSE["l_shoulder"]),
              ("char:def_r_shoulder", READY_POSE["r_shoulder"]),
              ("char:def_l_elbow", READY_POSE["l_elbow"]),
              ("char:def_r_elbow", READY_POSE["r_elbow"]),
              WEIGHT_SHIFT_HEAD_NECK] + WEIGHT_SHIFT + WEIGHT_SHIFT_LEGS
    posed_count = pose_bones(rig, specs)
    posed_count += pose_locations(rig, [WEIGHT_SHIFT_HIP])
    aim_target = (0.0, 0.0, 1.05)
    aim_camera(aim_target, (0.0, -5.2, 0.6), P["lens_full"])
    three_point_lights(aim_target)
    render_still(out, P["body_res"])
    print("RENDER_OK %s posed=%d" % (out, posed_count))


# Rest / ready stances shared by the stills and the transition
# animation (single source of truth, values as measured in
# shot_full_body / shot_signing_neutral).
REST_POSE = {"l_shoulder": (0.0, -0.08, -0.35),
             "r_shoulder": (0.0, -0.08, -0.35),
             "l_elbow": (0.0, -0.30, 0.0),
             "r_elbow": (0.0, -0.30, 0.0),
             "r_wrist": (0.0, 0.0, 0.0)}
READY_POSE = {"l_shoulder": (1.05, -0.15, -0.30),
              "r_shoulder": (1.15, -0.15, -0.30),
              "l_elbow": (0.0, -0.82, 0.0),
              "r_elbow": (0.0, -0.90, 0.0),
              "r_wrist": (0.0, 0.0, 0.0)}

# Natural signing pose: right arm raised forward into signing space,
# both hands flat. True axes (measured 2026-10-29): shoulder Y-
# flexes forward, elbow Y- flexes. All pre-fix X-twist/Z-deviation
# values parked the hand BEHIND the body (side-view verified).
# See CHANGELOG and docs/cookbook.md for details.
SIGNING_TORSO_POSE = [(0.0, -0.6, -0.18), (0, -1.45, 0)]
# Wrist roll presenting the palm to the front camera (neutral wrist
# faces the palm down with the arm forward; calibrated by render).
TORSO_WRIST_ROLL = 1.5


def shot_signing_torso(out, hand_angles=None, arm=None, left=None,
                       focus="torso"):
    """Torso framing with the right arm raised. hand_angles selects
    the handshape (default FLAT_HAND demo): per-shape in-situ
    renders carry the location/tab witness that close-ups lack.
    arm=(shoulder, elbow, wrist) overrides the demo arm -- sign
    poses (SIGNS) pass their citation location arm. left=(angles,
    arm) stages the non-dominant side for two-handed signs
    (default: relaxed hand, tucked elbow).
    focus="hand" re-aims at the posed R wrist with a closer camera
    for deck-card legibility at 192px (issue #124: torso framing
    wastes pixels on hair/torso, hands unreadable). Two-handed
    signs frame the dominant (R) articulator."""
    rig = load_host(P["host_glb"])
    hand = hand_angles if hand_angles is not None else FLAT_HAND
    if left is None:
        specs = hand_specs("l", RELAXED_HAND_L) + hand_specs("r", hand)
    else:
        specs = hand_specs("l", left[0]) + hand_specs("r", hand)
    if arm is None:
        sh, el = SIGNING_TORSO_POSE
        arm = (sh, el, (TORSO_WRIST_ROLL, 0, 0))
    specs += [("char:def_r_shoulder", arm[0]),
              ("char:def_r_elbow", arm[1]),
              ("char:def_r_wrist", arm[2])]
    if left is None:
        specs += [("char:def_l_shoulder", NONDOM_SHOULDER),
                  ("char:def_l_elbow", NONDOM_ELBOW)]
    else:
        specs += [("char:def_l_shoulder", left[1][0]),
                  ("char:def_l_elbow", left[1][1]),
                  ("char:def_l_wrist", left[1][2])]
    specs += [HEAD_NECK]
    posed_count = pose_bones(rig, specs)
    neck = world_of(rig, "char:def_c_neckB")
    wrist = world_of(rig, "char:def_r_wrist")
    if focus == "hand":
        aim_target = (wrist[0], wrist[1], wrist[2] + 0.03)
        # Issue #191: -1.0 clipped fingertips at the frame edge on
        # wonderful/hosts/log/js and borderline cards; -1.15 pulls
        # the camera back ~15% so the full hand stays in frame.
        cam_offset = (0.18, -1.15, 0.22)
    else:
        aim_target = ((neck[0] + wrist[0]) / 2, (neck[1] + wrist[1]) / 2,
               (neck[2] + wrist[2]) / 2 + 0.10)
        cam_offset = (0.35, -2.0, 0.45)
    print("TARGET: (%.3f, %.3f, %.3f)" % aim_target)
    aim_camera(aim_target, cam_offset, P["lens_body"])
    three_point_lights(aim_target)
    render_still(out, P["body_res"])
    print("RENDER_OK %s posed=%d" % (out, posed_count))


def brow_location_specs(l_y, r_y):
    """Pose-bone location specs for the six brow bones (local Y is
    vertical on this rig: +Y raises the brow, measured; 1.0 local
    = 10mm at the bone, ~8mm at the brow skin peak for A/B/C
    together). One Y per side, applied to A/B/C together so the
    brow moves as a unit and keeps its arch."""
    out = []
    for side, y in (("l", l_y), ("r", r_y)):
        for joint in ("A", "B", "C"):
            out.append(("char:def_%s_brow%s" % (side, joint),
                        (0.0, y, 0.0)))
    return out


def shot_face_neutral(out, brow_y=None):
    """Frontal face framing for brow calibration: 110mm telephoto
    on the face centre (brow/eye band measured on the rig: brows
    z~1.66, eyes z~1.63, chin z~1.54), HEAD_NECK zeroed so head
    tilt cannot confound brow height, standard three-point lights.
    brow_y is an (l_y, r_y) pair of brow location offsets for
    calibration sweeps; the shipped shot renders the bind face
    (brow_y=None)."""
    rig = load_host(P["host_glb"])
    posed_count = pose_bones(rig, [(HEAD_NECK[0], (0.0, 0.0, 0.0))])
    if brow_y is not None:
        posed_count += pose_locations(
            rig, brow_location_specs(*brow_y))
    aim_target = (0.0, -0.05, 1.615)
    aim_camera(aim_target, (0.0, -1.25, 0.02), P["lens_face"])
    three_point_lights(aim_target)
    render_still(out, P["body_res"])
    print("RENDER_OK %s posed=%d" % (out, posed_count))


def shot_number(name, out, profile=False):
    rig = load_host(P["host_glb"])
    # Right side only: close-ups frame the right hand (see
    # pose_handshapes.py — a posed left arm intrudes at rest).
    specs = hand_specs("r", NUMBERS[name])
    # Signing Idle baseline: both arms raised into the chest signing
    # box BEFORE handshape values (shoulder + elbow), so the hand
    # presents palm-forward with fingers up instead of dangling at
    # the hip. Same stance as the full-body shot.
    # True axis map, measured 2026-10-29 (see pose_handshapes.py):
    # shoulder Y- = forward flexion, elbow Y- = flexion.
    # Presentation arms (see pose_handshapes.py): supinated so the
    # palm faces the addressee at eye level. Left arm parked behind
    # the back (hanging left grazes profiles).
    chereme = os.environ.get("CHEREME", "cardinal_numeral")
    if chereme not in CHEREMES:
        raise SystemExit("unknown CHEREME %r, want one of %s"
                         % (chereme, sorted(CHEREMES)))
    preset = CHEREMES[chereme]
    try:
        shoulder_rot = tuple(float(v)
                             for v in os.environ["IDLE_SH"].split(","))
    except KeyError:
        shoulder_rot = preset["sh"]
    try:
        elbow_rot = tuple(float(v)
                          for v in os.environ["IDLE_EL"].split(","))
    except KeyError:
        elbow_rot = preset["el"]
    for side in ("r",):
        specs += [("char:def_%s_shoulder" % side, shoulder_rot),
                  ("char:def_%s_elbow" % side, elbow_rot)]
    specs += [("char:def_l_shoulder", (0.0, 0.35, -0.1)),
              ("char:def_l_elbow", (0.0, -0.1, 0.0))]
    # Preset wrist (roll about X = twist, Y = deviation,
    # flex about Z) with env overrides for trials.
    wrist_roll = float(os.environ.get("WRIST_ROLL", str(preset["roll"])))
    wrist_flex = float(os.environ.get("WRIST_FLEX", str(preset["flex"])))
    wrist_dev = float(os.environ.get("WRIST_DEV", str(preset["dev"])))
    if wrist_roll or wrist_flex or wrist_dev:
        specs += [("char:def_r_wrist",
                   (wrist_roll, wrist_dev, wrist_flex))]
    posed_count = pose_bones(rig, specs)
    import bpy
    bpy.context.view_layer.update()
    # NOTE: def-bone tails are unusable for aiming (centimeter-unit
    # rig at 0.01 object scale; rest tails sit meters from their
    # heads). Aim with joint heads only; skinning cancels rest length
    # so rotation posing is unaffected.
    #
    # Number-shot camera: bone-derived viewpoint so every
    # still reads fingers-up; palm vs dorsal follows the chereme
    # preset (cardinal = dorsal, see cookbook).
    from mathutils import Matrix, Vector
    rig_matrix = rig.matrix_world
    wrist_head = rig_matrix @ rig.pose.bones["char:def_r_wrist"].head
    # Frame from the METACARPAL row (see pose_handshapes.py): the
    # fingertip joint sits inside the curl on fists and lands the
    # camera inside the body.
    middle_knuckle_head = (rig_matrix
                           @ rig.pose.bones["char:def_r_fngMidA"].head)
    middle_tip_head = (rig_matrix
                       @ rig.pose.bones["char:def_r_fngMidC"].head)
    index_knuckle_head = (rig_matrix
                          @ rig.pose.bones["char:def_r_fngIndexA"].head)
    pinky_knuckle_head = (rig_matrix
                          @ rig.pose.bones["char:def_r_fngPinkyA"].head)
    finger_dir = (middle_knuckle_head - wrist_head).normalized()
    # Bone-derived viewpoint: the camera sits on the palm normal
    # (knuckle-row cross finger-direction, facing the front) with
    # finger direction mapped to frame-up. A fixed-viewpoint trial
    # 2026-10-24 clipped fingertips and sprawled the forearm
    # (evidence kept in the PR); per-pose derivation keeps every
    # plate readable while the identical lens, distance, and idle
    # stance keep the set comparable.
    palm_normal = (finger_dir.cross(
        pinky_knuckle_head - index_knuckle_head)).normalized()
    if palm_normal.dot(Vector((0, -1, 0))) < 0:
        palm_normal = -palm_normal
    # The camera always stays on the addressee side; dorsal vs
    # palm follows the chereme preset (cardinal = dorsal). A
    # behind-signer trial knob (FLIP_SIDE) was removed 2026-10-29:
    # it photographed the signer's view of a palm-out hand, which
    # is not the palm-in citation (see scorecard).
    hand_len = (middle_tip_head - wrist_head).length
    cam_target = wrist_head + finger_dir * (hand_len * 0.55)
    if profile:
        # Profile: orbit 90 deg about finger direction (same math
        # as pose_handshapes.py): re-aimed at the fingers (0.75,
        # not the 0.55 front target), leveled, outward from the
        # midline, elevation per chereme (cardinals look UP ~20deg
        # from below: the hand sits at chin height and a level
        # sightline hits the face dead-center; letters look down
        # ~8deg).
        view_dir = finger_dir.cross(palm_normal)
        view_dir = Vector((view_dir.x, view_dir.y, 0.0))
        if view_dir.length < 1e-6:
            view_dir = Vector((1.0, 0.0, 0.0))
        view_dir = view_dir.normalized()
        if view_dir.x * cam_target.x < 0:
            view_dir = -view_dir
        if chereme == "cardinal_numeral":
            # Cardinals bias the orbit toward the back (+Y): the
            # palm normal's lateral tilt keeps this near edge-on
            # (~7deg), and the behind-side camera drifts the
            # past-hand sightline forward of the face (verified).
            # Letters keep the unbiased outward side.
            view_dir = (view_dir + Vector((0.0, 0.4, 0.0))).normalized()
            elev = 0.0
        else:
            elev = 0.15
        view_dir = (view_dir + Vector((0.0, 0.0, elev))).normalized()
    else:
        view_dir = palm_normal
        if chereme == "cardinal_numeral":
            # Cardinals shoot 10deg medial-of-straight: the tucked
            # elbow and shoulder sit medial-behind the hand, and a
            # dead-frontal camera frames them beside it (verified
            # clutter) while the medial angle hides the elbow
            # behind the hand mass and pushes the shoulder past
            # the frame edge. Dorsal still dominates (98%
            # frontal); letters keep the straight front.
            import math
            medial = -math.copysign(0.18, cam_target.x)
            view_dir = (view_dir
                        + Vector((medial, 0.0, 0.0))).normalized()
    cam_distance = float(os.environ.get("PALM_DIST", "1.4"))
    cam_loc = cam_target + view_dir * cam_distance
    print("CAM: loc=(%.3f, %.3f, %.3f) tgt=(%.3f, %.3f, %.3f) %s" % (
        cam_loc[0], cam_loc[1], cam_loc[2],
        cam_target[0], cam_target[1], cam_target[2],
        "ADDRESSEE-SIDE" if cam_loc[1] < cam_target[1]
        else "BEHIND-SIGNER"))
    cam_forward = (cam_loc - cam_target).normalized()
    cam_up = (finger_dir
              - cam_forward * finger_dir.dot(cam_forward)).normalized()
    cam_right = cam_up.cross(cam_forward).normalized()
    cam_up = cam_forward.cross(cam_right).normalized()
    cam_data = bpy.data.cameras.new("ShotCam")
    cam_data.lens = 150 if profile else P["lens_hand"]
    cam = bpy.data.objects.new("ShotCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam_matrix = Matrix.Identity(4)
    cam_matrix.col[0].xyz = cam_right
    cam_matrix.col[1].xyz = cam_up
    cam_matrix.col[2].xyz = cam_forward
    cam_matrix.col[3].xyz = cam_loc
    cam.matrix_world = cam_matrix
    bpy.context.scene.camera = cam
    three_point_lights(cam_target, P["lights_soft"])
    render_still(out, P["hand_res"])
    print("RENDER_OK %s posed=%d" % (out, posed_count))


def shot_posture_transition(out):
    """Rest -> ready -> active -> ready -> rest over 96f @ 24fps.

    Reuses REST_POSE / READY_POSE and the active pose from
    shot_signing_torso (SIGNING_TORSO_POSE + NONDOM_* + wrist roll
    + HEAD_NECK). Keys shoulder/elbow/wrist/neck bones with bezier
    interpolation; fingers are keyed too -- relaxed at rest/ready,
    FLAT_HAND on the active (right) hand so the active hold
    matches the shipped signing-torso still instead of arriving
    as a claw. The neck set drifts a few degrees between holds
    (no locked mannequin head). Renders every 2nd frame plus the
    exact hold frames at body resolution into out/ (a directory),
    plus side-view stills of the three holds for elbow/mesh QA.
    """
    import bpy
    rig = load_host(P["host_glb"])
    pose_bones(rig, STANCE_LEGS)
    sh, el = SIGNING_TORSO_POSE
    active = {"l_shoulder": NONDOM_SHOULDER, "r_shoulder": sh,
              "l_elbow": NONDOM_ELBOW, "r_elbow": el,
              "r_wrist": (TORSO_WRIST_ROLL, 0.0, 0.0)}
    bone_map = {"l_shoulder": "char:def_l_shoulder",
                "r_shoulder": "char:def_r_shoulder",
                "l_elbow": "char:def_l_elbow",
                "r_elbow": "char:def_r_elbow",
                "r_wrist": "char:def_r_wrist"}
    keys = [(1, REST_POSE), (20, REST_POSE), (38, READY_POSE),
            (60, active), (78, READY_POSE), (96, REST_POSE)]
    # Slight neck drift between holds (a few degrees of pitch /
    # turn / roll around the HEAD_NECK set, keyed with the arms).
    neck_drift = {1: (0.08, 0.0, 0.12), 20: (0.08, 0.0, 0.12),
                  38: (0.10, 0.05, 0.10), 60: (0.06, -0.04, 0.14),
                  78: (0.10, 0.05, 0.10), 96: (0.08, 0.0, 0.12)}
    # Weight shift keys with rest/ready only; the active hold is
    # centred (zero spine/neckA, STANCE_LEGS, no hip offset), so
    # the bezier keys ease the shift in and out with the arms.
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    neck_bone = HEAD_NECK[0]
    for frame, pose in keys:
        shifted = pose is not active
        for key, bone_name in bone_map.items():
            pb = rig.pose.bones.get(bone_name)
            if pb is None:
                continue
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = pose[key]
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        pb = rig.pose.bones.get(neck_bone)
        if pb is not None:
            pb.rotation_mode = "XYZ"
            drift = neck_drift[frame]
            if shifted:
                drift = (drift[0], drift[1], drift[2] - 0.022)
            pb.rotation_euler = drift
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        shift_specs = (WEIGHT_SHIFT + WEIGHT_SHIFT_LEGS if shifted
                       else [(bone, (0.0, 0.0, 0.0))
                             for bone, _ in WEIGHT_SHIFT]
                       + STANCE_LEGS)
        for bone_name, rot in shift_specs:
            pb = rig.pose.bones.get(bone_name)
            if pb is None:
                continue
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = rot
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        hip_bone, hip_loc = WEIGHT_SHIFT_HIP
        pb = rig.pose.bones.get(hip_bone)
        if pb is not None:
            pb.location = hip_loc if shifted else (0.0, 0.0, 0.0)
            pb.keyframe_insert(data_path="location", frame=frame)
        # Fingers: FLAT on the active right hand, CLASP at the
        # neutral (ready) holds, relaxed at rest; left mirrors
        # the same state with its own dict.
        if pose is active:
            right_angles, left_angles = FLAT_HAND, RELAXED_HAND_L
        elif pose is READY_POSE:
            right_angles, left_angles = CLASP_HAND_R, CLASP_HAND_L
        else:
            right_angles, left_angles = RELAXED_HAND_R, RELAXED_HAND_L
        for bone_name, rot in (hand_specs("r", right_angles)
                               + hand_specs("l", left_angles)):
            pb = rig.pose.bones.get(bone_name)
            if pb is None:
                continue
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = rot
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    bpy.ops.object.mode_set(mode="OBJECT")
    if rig.animation_data and rig.animation_data.action:
        for fc in _all_fcurves(rig.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 96
    try:
        scene.render.fps = 24
    except Exception:
        pass
    aim_target = (0.0, 0.0, 1.05)
    aim_camera(aim_target, (0.0, -5.2, 0.6), P["lens_full"])
    three_point_lights(aim_target)
    os.makedirs(out, exist_ok=True)
    count = 0
    for frame in sorted(set(range(1, 97, 2)) | {38, 60, 78}):
        scene.frame_set(frame)
        render_still(os.path.join(
            out, "frame_%04d.png" % frame), P["body_res"])
        count += 1
    # Side-view hold stills (same poses, camera orbited to +X).
    cam = bpy.context.scene.camera
    cam.location = (aim_target[0] + 5.2, aim_target[1],
                    aim_target[2] + 0.6)
    for label, frame in (("rest", 1), ("ready", 38), ("active", 60)):
        scene.frame_set(frame)
        render_still(os.path.join(out, "side-%s.png" % label),
                     P["body_res"])
    scene.frame_set(1)
    print("RENDER_OK %s frames=%d" % (out, count))


# Lexicon sign poses (working down docs/lexicon.md in order).
# Each entry: handshape key into pose_handshapes.SHAPES plus the
# citation location arm (shoulder, elbow, wrist), derived by
# joint sweep against the citation formation and verified on
# the torso render. Movement is NOT certified by a still (see
# docs/ai-review.md): these are authored key poses.
SIGNS = {
    "friend": {"hand": "X", "sh": (0.0168, -0.2896, -0.1153),
               "el": (0.7801, -0.7996, -1.6727), "wr": (-1.0091, 0.0125, 0.2773),
               "lhand": "X", "lsh": (0.0168, -0.2896, -0.1153),
               "lel": (0.7801, -0.7996, -1.6727), "lwr": (-1.0091, 0.0125, 0.2773)},
    # HELLO: flat hand beside the forehead, fingers up, palm
    # out (+0.86 frontality measured), then moves outward.
    "hello": {"hand": "b", "sh": (0.4892, -1.1138, -0.7625),
              "el": (1.0634, -1.1705, -0.8193), "wr": (-1.4702, -0.1367, 0.8966)},
    # THANK-YOU (start pose): flat hand at the chin, fingers
    # up, palm toward the signer (-0.69 frontality; pronation
    # shared between the elbow roll, shoulder twist (which also
    # swings the hand to the midline), and -0.45 wrist flexion),
    # then moves forward/down. Checked against Vicars
    # thank-you-01 (fingertips touching the lips): chin-contact
    # fix 2026-11-03, coordinate descent on fiona to gap_lips 13.7mm
    # (was 62.0mm: the hand sat ~55mm lateral of the midline).
    # probe: tip (-0.0128, -0.0508, 1.5505)
    # vs lips (0, -0.056, 1.555). contact verified on the zoomed
    # render, no mesh penetration.
    # Elbow and handshape fix 2026-11-28: the start above sank the
    # elbow 56-68 mm into the torso on fiona and cristine and used a
    # loose B. Re-solved by bounded coordinate descent on the deformed
    # mesh (torso cross-section test, chin gap from fingertip skin to
    # head skin), tuned on cristine and checked on fiona, maya and
    # grace: chin gap 5.3-10.2 mm, arm clear of the torso by 9.7 mm or
    # more on every rise and arc sample, palm toward the signer 0.80.
    # Elbow forward and out via shoulder flexion and abduction.
    # ASLLVD IK re-solve 2026-12-02 (scripts/reference/ik_pose.py on
    # cristine, lifted3 reference, four-host path check): gate PASS
    # fiona 16.4/3.6 cristine 8.7/1.2 maya 56.7/13.0 grace 48.0/7.5
    # (clear/contact mm). Ranked best in real playback by the Ember
    # fleet (scripts/qa/ember-thankyou) and eye review next to ASLLVD
    # cam1/cam2; ships on the site with base: idle. AI-reviewed only,
    # not final.
    # 2026-12-03 re-solve on fiona (target solve, elbow on its bind
    # hinge plus forearm twist, wrist flex and deviation only): the
    # 12-02 pose read as palm on the jaw with the fingers slanted
    # across the mouth next to the asllvd signer (Brady s113). Now the
    # middle fingertip sits at the lower lip (0.004, -0.067, 1.552),
    # fingers up and tipped forward (0.08, 0.60, 0.80), palm toward
    # the face (-0.58, 0.68, -0.45; index-pinky x fingers), elbow low
    # and forward of the torso (-0.191, -0.059, 1.236), thumb out.
    # Same day, second pass: that pose bent the wrist about 65 deg
    # (forearm to fingers), an L next to Brady's straight line from
    # forearm through hand. Re-solved with a forearm-alignment term:
    # forearm to fingers 14 deg (was 65), forearm to metacarpal 30 deg
    # (was 39; the fingers curve back the rest), forearm side tilt
    # 6 deg (was 22). Angles are 3d bone vectors at the start key; the
    # front still foreshortens them. Fingers tilted toward her left
    # (0.70, 0.16, 0.70) like cam3, palm to the mouth (0.08, 0.95,
    # -0.30), elbow out and low (-0.274, -0.038, 1.258), fingertip
    # at the lower lip (0.006, -0.068, 1.554).
    "thank-you": {"hand": "b-ty", "sh": (0.2042, -0.8557, -0.4419),
                  "el": (0.6855, -0.9142, -1.7112), "wr": (-1.4756, -0.5183, 0.4269)},
    # Numbers ONE-FIVE share the cardinal-numeral arm (palm-in,
    # dorsal to the addressee, hand in the chest signing box;
    # verified against the Vicars number03 ground truth): the
    # handshape alone distinguishes them. YES/NO/QUESTION stage
    # in the same box; their movement lives in SIGNS_END.
    "one": {"hand": "n1", "sh": (0.0, -0.6, -0.9),
            "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    "two": {"hand": "n2", "sh": (0.0, -0.6, -0.9),
            "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    "three": {"hand": "n3", "sh": (0.0, -0.6, -0.9),
              "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    "four": {"hand": "n4", "sh": (0.0, -0.6, -0.9),
             "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    "five": {"hand": "n5", "sh": (0.0, -0.6, -0.9),
             "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    # ZERO: O hand in the cardinal box, palm out (Lifeprint zero:
    # O handshape, forward with a firm stop). The thrust lives in
    # SIGNS_END; the hold there is the stop.
    "zero": {"hand": "O", "sh": (0.0, -0.6, -0.9),
             "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    # YES: S fist staged in the box, tipped up; the nod flexes
    # the wrist down in SIGNS_END (Lifeprint yes: knock the fist
    # up and down at the wrist).
    "yes": {"hand": "s", "sh": (0.3194, -0.9046, -0.6402),
            "el": (0.3019, -0.6676, -1.14), "wr": (-0.3745, 0.4002, 1.0192)},
    # NO: H hand staged in the box, fingers level; the snap
    # flexes the wrist down in SIGNS_END (Lifeprint no: snap the
    # index/middle down toward the thumb).
    "no": {"hand": "h", "sh": (0.1942, -0.7455, -0.4883),
           "el": (1.1094, -1.0679, -1.2817), "wr": (0.0683, 0.0721, 0.9448)},
    # QUESTION: index up staged in the box; the draw curves the
    # wrist sideways in SIGNS_END (Lifeprint question: trace a
    # question mark in the air).
    "question": {"hand": "n1", "sh": (1.911, -1.4762, -0.7111),
                 "el": (-2.1409, -0.6506, 0.5965), "wr": (1.7686, -1.274, 0.533)},
    # Numbers SIX-NINE cite palm-forward (Lifeprint numbers1-10;
    # the flexion arm stages them high, palm out, fingers up --
    # sweep mode palmar). FIRST/SECOND share the arm: index/V up,
    # palm forward, twist in SIGNS_END (Lifeprint first/second).
    "six": {"hand": "n6", "sh": (0.0, -0.9, 0.0),
            "el": (0.5, -1.5, 0.0), "wr": (0.5, 0.1, 0.2)},
    "seven": {"hand": "n7", "sh": (0.3079, -0.9574, -0.5812),
              "el": (0.0769, -0.6407, -1.241), "wr": (1.2862, -0.9962, 1.382)},
    "eight": {"hand": "n8", "sh": (0.2592, -0.7277, -0.6595),
              "el": (0.8961, -0.8144, -1.3199), "wr": (-0.0246, -0.1404, 1.3028)},
    "nine": {"hand": "n9", "sh": (0.2282, -0.6682, -0.6378),
             "el": (0.8851, -0.8593, -0.9556), "wr": (-0.2111, -0.2681, 1.0943)},
    "first": {"hand": "n1", "sh": (0.2141, -0.6437, -0.6235),
              "el": (0.7967, -0.754, -1.164), "wr": (-1.1923, 0.2162, 0.7923)},
    "second": {"hand": "n2", "sh": (0.1643, -0.554, -0.5638),
               "el": (0.9536, -0.8071, -1.3004), "wr": (-1.6826, 0.0483, 0.5041)},
    # HOW-MANY: two-handed (ASLLVD: dominant+non-dominant start S,
    # end 5). Both open hands face up, staged front-low (sweep mode
    # palms-up). Left side mirrors the right (same Z abducts both).
    "how-many": {"hand": "s", "sh": (0.0, -0.3, -0.9),
                 "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.1, -0.4),
                 "lhand": "s", "lsh": (0.0, -0.3, -0.9),
                 "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.1, -0.4)},
    # Batch-6 TRUST (Handspeak word/2270 + flashcards: bilateral open-5
    # palms-up front-low, squeeze to S fists while dropping ~6in).
    # Start reuses the HOW-MANY end staging (n5 palms-up front-low);
    # END keeps the arms, swaps to S, staged lower on the still.
    "trust": {"hand": "n5", "sh": (0.0, -0.3, -0.9),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "n5", "lsh": (0.0, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Batch-6 STORE-retail (Lifeprint store.htm: bilateral flattened-O,
    # fingertips down, pivot forward x2 = noun). Staged from the THIS
    # arm with the O hand; END carries the forward pivot. Pivot
    # oscillation itself uncertified.
    "store": {"hand": "O", "sh": (0.3, -0.3, -0.9),
              "el": (-1.0, -0.5, 0.0), "wr": (0.5, 0.1, 0.4),
              "lhand": "O", "lsh": (0.3, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (0.5, 0.1, 0.4)},
    # BOX: bilateral, flat hands show the sides then bent hands show
    # front and back (Lifeprint box: explicitly flat, NOT B-hands;
    # handedness free). STORE-like forward box; the flat->bent morph
    # carries the panel change (side-rotation nuance reduced, noted).
    "box": {"hand": "flat", "sh": (0.0, -0.6, -0.9),
            "el": (-1.2, -0.5, 0.0), "wr": (0.5, 0.1, 0.4),
            "lhand": "flat", "lsh": (0.0, -0.6, -0.9),
            "lel": (-1.2, -0.5, 0.0), "lwr": (0.5, 0.1, 0.4)},
    # CAR (Lifeprint car.htm: the classic steering-wheel version — the
    # page's spelling recommendation (lexicalized C-A-R) is blocked on
    # the raised-letter-arm wave (today's torso letters dangle at the
    # waist; C's opening doesn't read). Bilateral S fists grip the
    # wheel at chest height; start/end are wheel-left/wheel-right
    # phases of the small quick side-to-side (GOODBYE oscillation bar:
    # one tilt stands in for the multi-oscillation). Cut over to
    # spelling when the alphabet presentation lands (fs-p precedent).
    "car": {"hand": "s", "sh": (0.45, -0.6, -0.9),
            "el": (-1.2, -0.5, 0.0), "wr": (0.1, 0.3, -0.4),
            "lhand": "s", "lsh": (0.45, -0.6, -0.9),
            "lel": (-1.2, -0.5, 0.0), "lwr": (0.1, 0.3, -0.4)},
    # Batch-8 PACKAGE (Lifeprint package.htm: bilateral C, neutral;
    # movement video-only, staged as a front hold + settle, same box
    # as STORE). AUTHORIZE-tech (initialized PERMISSION, P = k config
    # + wrist flexion; ALLOW sense NOT staged — see lexicon notes).
    # Both movements uncertified, same bar as Batch-7.
    "package": {"hand": "C", "sh": (0.3, -0.3, -0.9),
                "el": (-1.0, -0.5, 0.0), "wr": (0.4, 0.1, 0.3),
                "lhand": "C", "lsh": (0.3, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (0.4, 0.1, 0.3)},
    "authorize": {"hand": "k", "sh": (0.2, -0.3, -0.9),
                  "el": (-0.9, -0.5, 0.0), "wr": (0.8, 0.1, 0.2)},
    # Batch-12 P1 parts (docs/p1-parts.md). ABLE: bilateral S + drop
    # (TRUST arms, S throughout). SERVICE: dom A on nondom flat palm,
    # both lift (HELP neutral citation). Movements per citations.
    "able": {"hand": "s", "sh": (0.0, -0.3, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "s", "lsh": (0.0, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    "service": {"hand": "a", "sh": (0.0, -0.3, -0.9),
                "el": (-0.9, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2),
                "lhand": "b", "lsh": (0.15, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Batch-14 SCALE (B-balance citation: B hands, backs up, fingers
    # out, alternating up/down): asymmetric start (R up / L down),
    # swapped end; the f12->f44 key interpolation IS the alternation.
    "scale": {"hand": "b", "sh": (0.1, -0.6, -0.9),
              "el": (-0.8, -0.5, 0.0), "wr": (-1.4, 0.1, 1.4),
              "lhand": "b", "lsh": (0.0, -0.2, -0.9),
              "lel": (-0.4, -0.5, 0.0), "lwr": (-1.0, 0.1, -1.4)},
    # FIRE-flame (Lifeprint fire.htm photos: bilateral 5-hands, palms
    # forward, alternating up/down with finger wiggle; the burn-up and
    # terminate homonyms are NOT staged — see lexicon notes). SCALE
    # pattern: asymmetric start (R up / L down), swapped end; the
    # f12->f44 interpolation IS one alternation (count + wiggle
    # uncertified, same bar as Batch-7 oscillations). Up-side wrists
    # from scripts/qa/sweep_palm_match.py vs the WELCOME reference
    # (palm-forward fingers-up); down-side raised into the signing
    # box so the amplitude matches the citation (~15cm, not hip).
    # n5 hands (HOW-MANY precedent). Palm-forward nuance reduced on
    # the up-hands (edge-on read) — flagged for fluent review.
    "fire": {"hand": "n5", "sh": (0.1, -0.6, -0.9),
             "el": (-0.8, -0.5, 0.0), "wr": (-0.5, -0.5, -0.45),
             "lhand": "n5", "lsh": (0.0, -0.45, -0.9),
             "lel": (-0.8, -0.5, 0.0), "lwr": (-0.5, -0.5, 0.45)},
    # WALL (Lifeprint wall.htm photos wall.h4-h7: bilateral flat B,
    # palms out, fingertips up, held together then slid apart showing
    # the smoothness). Start = together at center chest (sh-x 0.75:
    # 0.9 interpenetrates the hands), end = apart (~30cm, sh-x 0.4);
    # the f12->f44 interpolation IS the slide. B hands with palm-match
    # wrists solved by scripts/qa/sweep_palm_match.py vs the WELCOME
    # reference on the bent-elbow chest arm (el -1.0 then -0.6 for
    # height; wrist_z ~1.29-1.35).
    "wall": {"hand": "b", "sh": (0.1789, -0.6255, -0.5411),
             "el": (0.7815, -0.9399, -0.6545), "wr": (0.5348, -0.5026, 0.9141),
             "lhand": "b", "lsh": (0.75, -0.6, -0.9),
             "lel": (-0.6, -0.5, 0.0), "lwr": (-1.0, -0.5, -0.45)},
    # SIDE (no citable photo page — Lifeprint side.htm is a stub;
    # staged as a documented variant, same bar as the SCALE
    # B-balance staging, flagged for fluent review): dominant open-B
    # at the signer's right side, palm facing the midline, small
    # downward beat. Solved by scripts/qa/sweep_side_place.py:
    # wrist (-0.249,-0.200,1.160), palm normal (-0.97,-0.08,-0.24),
    # unilateral right (character faces -y so signer-right is -x).
    "side": {"hand": "b", "sh": (-0.15, -0.3, -0.9),
             "el": (-0.3, -0.5, 0.0), "wr": (-1.0, -1.0, -2.25)},
    # SPACE (no citable photo page — Lifeprint space.htm is a stub;
    # staged as a documented variant, PLEASE-circle bar, flagged for
    # fluent review): the area-outline for the NAMESPACE scope sense.
    # Unilateral open-B out front on the cardinal numbers-row arm;
    # start/end are circle phases (wrist-z arc, PLEASE deltas
    # transplanted); the f12->f44 interpolation stands in for the
    # area-tracing arc (full-circle path uncertified, same bar as
    # PLEASE/SORRY/WELCOME).
    "space": {"hand": "b", "sh": (0.0, -0.6, -0.9),
              "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.45)},
    # LOAD (burden mime, no citable photo page — documented variant,
    # SCALE bar, fluent flag): bilateral cupped hands gather the load
    # on the front-low TRUST arm; the wrist lift IS the heave.
    # Start/end bracket the TRUST hold; cupping carries the weight.
    "load": {"hand": "bent", "sh": (0.0, -0.3, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.1, -0.4),
             "lhand": "bent", "lsh": (0.0, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.1, -0.4)},
    # BALANCE (steadying mime, same variant bar): bilateral open
    # hands level, palms down (sweep_balance_rock.py: palms-down
    # level hold wr (-0.5,0.3,0.0)), rocked at the wrist.
    # Start R-down/L-up, end swapped; the interpolation IS the rock.
    # Distinct from SCALE: wrist tilt, arms static (no travel).
    "balance": {"hand": "b", "sh": (0.0, -0.3, -0.9),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.3),
                "lhand": "b", "lsh": (0.0, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, 0.3)},
    # TOGETHER (no citable photo page — documented variant,
    # NAME-contact bar, fluent flag): bilateral open-B gather to
    # MIDLINE CONTACT. Distinct from SMALL (close without touch):
    # the tips meet and hold. Solved by
    # scripts/qa/sweep_together_contact.py (meet mode: 27mm proxy
    # gap, fingers opposed). Asymmetric shoulders (R 0.7 / L 0.5)
    # are the measured contact; start opens both to sh-x 0.0.
    "together": {"hand": "b", "sh": (0.0, -0.6, -0.9),
                 "el": (-1.2, -0.5, 0.0), "wr": (0.0, 0.2, -0.6),
                 "lhand": "b", "lsh": (0.0, -0.6, -0.9),
                 "lel": (-1.2, -0.5, 0.0), "lwr": (0.0, 0.2, -0.6)},
    # SELF (David Bar-Tzur tech vocab, self #1: [A], PO > NDS, FO
    # up, taps thumb against chest): unilateral dominant A on the
    # ME chest arm (PLEASE contact precedent). Start off chest,
    # end thumb-side contact; the f12->f44 interpolation IS one tap
    # (tap count uncertified, NAME bar). HEAL still missing, so
    # SELF-HEAL stays proposed; SELF ships as an everyday sign.
    "self": {"hand": "a", "sh": (0.4, -0.3, -1.0),
             "el": (-1.9, -1.0, -0.1), "wr": (1.7, 0.0, 0.0)},
    # PIPE (Bar-Tzur pipe conduit: (2h)C-CL show pipe thickness and
    # shape): bilateral C tube-show on the PACKAGE arm (front hold +
    # settle, same bar). Start/end bracket the hold; the C openings
    # face each other across the tube (verified on the still).
    "pipe": {"hand": "C", "sh": (0.3, -0.3, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (0.4, 0.1, 0.3),
             "lhand": "C", "lsh": (0.3, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (0.4, 0.1, 0.3)},
    # LINE (Bar-Tzur pipeline: (2h)C-CL pipe + 1-CL goes forward):
    # unilateral n1 draws forward from the cardinal box to the
    # zero-thrust arm; the f12->f44 interpolation IS the through-line.
    "line": {"hand": "n1", "sh": (0.0, -0.6, -0.9),
             "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    # Batch-13 starts: SMALL wide, OBSERVE at eyes, DEPEND apart.
    "small": {"hand": "b", "sh": (0.05, -0.3, -0.9),
              "el": (-0.9, -0.5, 0.0), "wr": (0.0, 0.1, 0.4),
              "lhand": "b", "lsh": (0.05, -0.3, -0.9),
              "lel": (-0.9, -0.5, 0.0), "lwr": (0.0, 0.1, -0.4)},
    "observe": {"hand": "V", "sh": (0.0, -1.2, 0.0),
                "el": (-1.0, -0.5, 0.0), "wr": (1.25, 0.0, 0.25)},
    "depend": {"hand": "n1", "sh": (0.25, -0.3, -0.9),
               "el": (-0.9, -0.5, 0.0), "wr": (0.5, 0.1, 0.4),
               "lhand": "n1", "lsh": (0.25, -0.3, -0.9),
               "lel": (-0.9, -0.5, 0.0), "lwr": (0.5, 0.1, -0.4)},
    # NAME (Lifeprint name.htm photos: bilateral H, dominant middle
    # finger taps down onto the nondom middle, double movement, center
    # chest; noun/verb distinguished by tap count). Solved by
    # scripts/qa/sweep_name_contact.py: BOX arm adducted to sh-x 0.9
    # (only eye-verified chest-height base) with thank-you wrists,
    # then the dominant wrist laid across (roll-axis descent) and the
    # dominant shoulder raised one notch so the finger drapes DOWN
    # onto the post instead of hovering. Start is the apart wind-up
    # (sh-x 0.6); end is the contact hold; the f12->f44 interpolation
    # stands in for one tap (tap count uncertified, same bar as
    # Batch-7 oscillations).
    "name": {"hand": "h", "sh": (0.525, -0.395, -0.4089),
             "el": (-0.6501, -1.1485, -0.7348), "wr": (-0.7052, 0.1071, -0.3188),
             "lhand": "h", "lsh": (0.6, -0.6, -0.9),
             "lel": (-1.2, -0.5, 0.0), "lwr": (-0.2, 0.0, 0.45)},
    # Batch-16 greetings (v1 triage prose, Lifeprint citations).
    # GOODBYE: open B hand, palm forward at shoulder height, waves
    # side to side (goodbye.htm). Staged on the six-row flexion
    # arm with HELLO's shoulder-Z travel (-0.15 -> -0.45): the
    # f12->f44 interpolation is one lateral sweep standing in for
    # the multi-oscillation wave (oscillation count uncertified,
    # same bar as Batch-7).
    "goodbye": {"hand": "b", "sh": (0.1651, -0.5444, -0.5762),
                "el": (1.3233, -1.189, -0.9198), "wr": (-2.0495, -0.1971, 0.4741)},
    # PLEASE: flat open hand circling on the chest (please.htm).
    # First staging on the BOX arm rendered lateral-low (missed
    # the chest: eye-verify FAIL 2026-11-04). Restaged on the ME
    # arm verbatim (lowered thank-you arm, eye-verified upper-
    # chest contact) with the B hand; start/end are circle phases
    # (wrist-Z -0.45 -> -0.1). Full-circle path uncertified.
    "please": {"hand": "b", "sh": (0.4125, -0.5305, -0.3557),
               "el": (-0.3987, -1.21, -1.6109), "wr": (-0.609, 0.797, -0.7221)},
    # SORRY: fist circling on the chest with a remorseful face
    # (sorry.htm). Same ME-arm chest restage as PLEASE with the
    # fist hand. The remorseful face is NOT staged: the face rig
    # only carries brow-raise/headshake, so face stays [] and the
    # non-manual is flagged for fluent review (same bar as all
    # Batch-7 non-manuals).
    "sorry": {"hand": "s", "sh": (0.7, -0.3, -1.0),
              "el": (-1.9, -1.0, -0.1), "wr": (1.7, 0.0, -0.45)},
    # WELCOME: open hand starts at the chest and moves up and out
    # toward the addressee (welcome.htm). Start is the ME-arm
    # chest hold (same restage as PLEASE), end is the six-row
    # flexion arm verbatim (high, palm out); arc travel
    # uncertified.
    "welcome": {"hand": "b", "sh": (0.7, -0.3, -1.0),
                "el": (-1.9, -1.0, -0.1), "wr": (1.7, 0.0, -0.45)},
    # Batch-10 fingerspell letters (spec: engine docs/fingerspell-
    # player.md). Raised letter arm (sh 0.2,-0.4,-0.7 el 0.0,-0.6,0.0;
    # the close-up preset sh 0.0,-0.8,0.15 parks the hand at the waist
    # in torso framing — fs-a still verified the raise), neutral wrist;
    # P reuses k with flexion (AUTHORIZE-proven); Q reuses G with the
    # same down-pointing wrist. J/Z deferred (motion traces).
    # H (hero HOSTS restage 2026-11-04): same U handshape (index +
    # middle together, correct per the Lifeprint fingerspelling
    # chart) but staged sideways: fingers horizontal pointing out
    # to the signer's right, palm forward to the addressee. The
    # ~90deg turn is shared across the shoulder (X swing + Z
    # midline carry, thank-you-style) and the elbow X roll (rigid
    # distal rotation, zero mesh deformation per the cardinal
    # rule); the wrist keeps the neutral letter bend
    # (0.0, 0.1, -0.2) so it never creases. Verified on Fiona:
    # fingers 88deg from vertical, 9deg off pure sideways, palm
    # -0.94 forward; frontal close-up reads unambiguous H, side
    # close-up shows a smooth wrist, torso still reads H not U.
    # Staged 9 tries (h1-h9); single-joint wrist/elbow sweeps
    # (13 htrial tries, prior wave) could not get here.
    # 8: index+ring+pinky up, middle folded to the thumb (n8).
    # Only digit with a baked clip; other digits stay deferred.
    "fs-8": {"hand": "n8", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-a": {"hand": "a", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-b": {"hand": "b", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-c": {"hand": "C", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-d": {"hand": "D", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-e": {"hand": "E", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-f": {"hand": "f", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-g": {"hand": "G", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-h": {"hand": "h", "sh": (-0.9, -0.2, -1.2),
             "el": (-2.5, -0.5, 0.0), "wr": (0.0, 0.1, -0.2)},
    "fs-i": {"hand": "I", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    # J: static I-hand hold with hooked wrist; the J trace motion is
    # NOT staged (movement uncertified) — same bar as the Batch-10
    # static Z hold. Tune the hook on pixels.
    "fs-j": {"hand": "I", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.4, 0.9)},
    "fs-k": {"hand": "k", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-l": {"hand": "L", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-m": {"hand": "M", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-n": {"hand": "N", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-o": {"hand": "O", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-p": {"hand": "P", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.8, 0.1, 0.2)},
    "fs-q": {"hand": "G", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.8, 0.1, 0.2)},
    "fs-r": {"hand": "R", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-s": {"hand": "s", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-t": {"hand": "T", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-u": {"hand": "U", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-v": {"hand": "V", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-w": {"hand": "W", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-x": {"hand": "X", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-y": {"hand": "Y", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    # fs-z (hero AMAZON wave): static index-up hold on the raised
    # letter arm (hand n1, the Lifeprint Z index shape). The Z
    # motion trace itself is NOT staged -- movement uncertified,
    # same bar as the other Batch-10 static letter holds.
    "fs-z": {"hand": "n1", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    # Batch-5 point family (ME/YOU/THIS/WHERE/WHO/TRUE): dominant
    # index (n1) staged by the point sweep (align + proximity).
    # YOU/WHERE share the forward-point arm.
    "you": {"hand": "p1", "sh": (0.3, -0.6, -0.9),
            "el": (0.0, -0.5, 0.0), "wr": (0.0, 0.1, 0.4)},
    "where": {"hand": "p1", "sh": (0.1249, -0.406, -0.5898),
              "el": (1.0056, -0.8391, -1.0204), "wr": (-1.5116, 0.4099, 0.8261)},
    "this": {"hand": "p1", "sh": (0.3, -0.3, -0.9),
             "el": (0.0, -0.5, 0.0), "wr": (0.5, 0.1, 0.4)},
    # WHO: compromise staging (elbow-Y flexion brings the hand to
    # face height but biases the finger left; ely -0.7 keeps the
    # index near-level 30cm out, tip at mouth height; the circle
    # lives in the END offset, movement uncertified).
    "who": {"hand": "p1", "sh": (0.3, -1.2, 0.0),
            "el": (0.0, -0.7, 0.0), "wr": (0.0, 0.1, 0.2)},
    "true": {"hand": "p1", "sh": (0.3, -1.2, 0.0),
             "el": (0.0, -0.5, 0.0), "wr": (0.5, 0.1, 0.4)},
    # ME: lowered thank-you arm (palm-to-signer roll) with deep
    # wrist pitch: fingertip lands on the upper chest, finger
    # pointing back at the body (coordinate descent on stills:
    # sh x 1.1->0.7, wrist x ->1.7, elbow y -1.4->-1.0 to drop the
    # hand off the chin; eye-verified contact, no mesh pinch).
    "me": {"hand": "p1", "sh": (0.7, -0.3, -1.0),
           "el": (-1.9, -1.0, -0.1), "wr": (1.7, 0.0, -0.45)},
    # Batch-7 v2 shape batch (docs/v2-cheremes.md P2: rows whose
    # maps-to-render-key exists). Staging reuses the proven arms
    # (BOX = cardinal-numeral box, FLOW = how-many front-low
    # palms-up, THIS = point-family arm). Movement uncertified;
    # stills in docs/assets/v2bake/. P1 part-signs
    # (ABLE/SERVICE/SCALE/OPERATE): SCALE is cited (grow.htm
    # scale-out) but maps to TBD with no static key; ABLE /
    # SERVICE / OPERATE are uncited in v2-cheremes.md -- none of
    # the four bake, see docs/v2-bake.md.
    # SECURE (LP secure.htm [V] + STEM Security: 2h S, wrists
    # crossed at chest, single settle).
    "secure": {"hand": "s", "sh": (0.0, -0.5, -0.5),
               "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
               "lhand": "s", "lsh": (0.0, -0.5, -0.5),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # BUILD (LP build.htm [T] + STEM Compile: 2h bent hands,
    # alternately layer upward).
    "build": {"hand": "bent", "sh": (0.0, -0.3, -0.9),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "bent", "lsh": (0.0, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # STORE-V2 (v2 STORE row: LP store.htm [T] + STEM Storage,
    # bilateral flattened-O fingertips-down pivot 2x; same
    # staging as the v1 retail STORE, tech sense per chereme row).
    "store-v2": {"hand": "O", "sh": (0.3, -0.3, -0.9),
                 "el": (-1.0, -0.5, 0.0), "wr": (0.5, 0.1, 0.4),
                 "lhand": "O", "lsh": (0.3, -0.3, -0.9),
                 "lel": (-1.0, -0.5, 0.0), "lwr": (0.5, 0.1, 0.4)},
    # CONNECT (LP connect.htm [T]: open-F closes to F, bring
    # together into interlocking Fs; covers JOIN/LINK).
    "connect": {"hand": "f", "sh": (0.0, -0.3, -0.6),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                "lhand": "f", "lsh": (0.0, -0.3, -0.6),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # PROGRAM (LP program.htm [T]: 2h B sheet-of-paper, palms
    # opposed, small opposed movement).
    "program": {"hand": "b", "sh": (0.0, -0.3, -0.9),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                "lhand": "b", "lsh": (0.0, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # START (LP start.htm [T]: dom 1 twists at the non-dom hand
    # base; BEGIN variant same page).
    "start": {"hand": "n1", "sh": (0.1568, -0.5548, -0.5383),
              "el": (0.6225, -0.6124, -1.4034), "wr": (-2.622, -0.4673, -0.5908),
              "lhand": "b", "lsh": (0.0, -0.6, -0.6),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # STOP (LP stop.htm [T]: open B chops down onto the flat
    # palm-up non-dom).
    "stop": {"hand": "b", "sh": (0.2299, -0.516, -0.3748),
             "el": (0.6687, -0.7407, -1.4949), "wr": (-0.8004, -0.1865, 0.6919),
             "lhand": "b", "lsh": (0.0, -0.6, -0.6),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # SLOW (LP slow.htm [T] movement + video HS: dom open slides
    # up the non-dom forearm).
    "slow": {"hand": "b", "sh": (0.0, -0.6, -0.9),
             "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4),
             "lhand": "b", "lsh": (0.0, -0.5, -0.6),
             "lel": (-0.6, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # BREAK (LP break.htm [T]: 2h S snap-apart stick twist).
    "break": {"hand": "s", "sh": (0.0, -0.3, -0.9),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "s", "lsh": (0.0, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # QUEUE (LP queue.htm [V]: lineup family; finger count read
    # as 1 on the still at bake).
    "queue": {"hand": "n1", "sh": (0.0, -0.3, -0.6),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "n1", "lsh": (0.0, -0.3, -0.6),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # LOOP (LP loop.htm [V] + STEM Loop: cyclic circle, CYCLE
    # sense ~= loop construct).
    "loop": {"hand": "n1", "sh": (0.0, -0.3, -0.6),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n1", "lsh": (0.0, -0.3, -0.6),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # NODE (techdict N [D] + STEM Node [S]: 2h 1, fingers cross,
    # DH midfinger strikes NDH midfinger; cf INTERSECTION).
    "node": {"hand": "n1", "sh": (0.0, -0.3, -0.4),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n1", "lsh": (0.0, -0.3, -0.4),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # FUNCTION (LP function.htm [V] + STEM Function [S]:
    # initialized F; WHAT-DO related).
    "function": {"hand": "f", "sh": (0.0, -0.6, -0.9),
                 "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    # COMPONENT (techdict C PART [D] thin, LP part page empty:
    # F hand; verify PART against fluent review).
    "component": {"hand": "f", "sh": (0.0, -0.6, -0.9),
                  "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    # BRANCH (LP branch.htm [T-DIVERGE]: 2h 1 palm-down, dom
    # slides fwd then veers off; git sense).
    "branch": {"hand": "n1", "sh": (0.0, -0.3, -0.9),
               "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
               "lhand": "n1", "lsh": (0.0, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # PULL (LP pull.htm [T]: 2h S rope, pull toward signer; git
    # sense + context).
    "pull": {"hand": "s", "sh": (0.0, -0.3, -1.2),
             "el": (-0.6, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "s", "lsh": (0.0, -0.3, -1.2),
             "lel": (-0.6, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # PUSH (LP push.htm [V]: 2h B push forward; git sense +
    # context).
    "push": {"hand": "b", "sh": (0.0, -0.3, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "b", "lsh": (0.0, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # ENCRYPT (techdict E [D]: 2h 1, cross at midfinger, wiggle,
    # move together DS; STEM Encryption domain video).
    "encrypt": {"hand": "n1", "sh": (0.0, -0.3, -0.9),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                "lhand": "n1", "lsh": (0.0, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # AUTHENTICATE (techdict A-computers [D]: dom S stamps onto
    # the non-dom palm authority).
    "authenticate": {"hand": "s", "sh": (0.3, -0.7, -0.5),
                     "el": (0.0, -0.5, 0.0), "wr": (0.5, 0.1, 0.4),
                     "lhand": "b", "lsh": (0.0, -0.6, -0.6),
                     "lel": (-1.0, -0.5, 0.0),
                     "lwr": (-0.5, 0.3, -0.4)},
    # DEPENDENCY (techdict D [D] + LP depend.htm [T]: 2h 1, DH
    # FT pushes down NDH FT repeatedly; double movement = "it
    # depends").
    "dependency": {"hand": "n1", "sh": (0.0, -0.3, -0.5),
                   "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                   "lhand": "n1", "lsh": (0.0, -0.3, -0.5),
                   "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # ORCHESTRATE (LP manage.htm [T]: 2h S reins, alternate
    # slide fwd/back; horse-reins metaphor, tech sense
    # approximate).
    "orchestrate": {"hand": "s", "sh": (0.0, -0.3, -0.9),
                    "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                    "lhand": "s", "lsh": (0.0, -0.3, -0.9),
                    "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # CLOSE (LP close.htm [T]: cupboard-mime 2h B closed
    # together; tech CLOSE-file sense).
    "close": {"hand": "b", "sh": (0.0, -0.3, -0.6),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "b", "lsh": (0.0, -0.3, -0.6),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-10 HELP (Lifeprint help.htm: dom loose-thumb-A fist
    # lifted by the flat other hand; ASLLVD 1488: dh 10, ndh B-L).
    # Staged from SERVICE arms (HELP neutral citation). SWEEP
    # PENDING: spans + eye-verify before bake.
    "help": {"hand": "ten", "sh": (0.0, -0.3, -0.9),
             "el": (-0.9, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2),
             "lhand": "bl", "lsh": (0.15, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-10 FINISH (ASLLVD 1231: bilateral 5, palms to signer
    # fingers up, twist to palms-forward). Start guesses palms-in
    # from trust arms; sweep refines. SWEEP PENDING.
    "finish": {"hand": "n5", "sh": (0.0, -0.3, -0.9),
               "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -1.0),
               "lhand": "n5", "lsh": (0.0, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -1.0)},
    # Wave-10 REPEAT (AGAIN citation: dom bent-hand arcs to touch
    # the flat ndh palm; starts palm-up / 10-o'clock). SWEEP PENDING.
    "repeat": {"hand": "bent", "sh": (0.2, -0.5, -0.9),
               "el": (-1.6, -0.5, 0.0), "wr": (-0.5, 0.1, -0.4),
               "lhand": "b", "lsh": (0.15, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.6)},
    # Wave-10 FALSE (ASLLVD 1174: dom index sweeps past the nose,
    # wrist/elbow driven + headshake on the face layer). Anchored
    # on the thank-you chin arm; probe grid put the p1 tip 78mm
    # from the nose-bone (sh 1.1/-0.3/-1.0, el -1.9/-1.4/-0.1).
    # Start lateral, end medial: the f12->f44 key interpolation
    # IS the sweep-past. Eye-verified + re-swept 2026-11-05.
    "false": {"hand": "p1", "sh": (0.3346, -0.9239, -0.654),
              "el": (0.7299, -0.8947, -1.5099), "wr": (-1.1708, 0.2898, -0.0129)},
    # Wave-11 YOUR-TURN (Lifeprint TURN: dom L, neutral space at
    # the addressee, roll forward). Span-2 winner interior (0.067).
    "your-turn": {"hand": "L", "sh": (-0.1, -0.3, -0.9),
                  "el": (-1.1, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2)},
    # Wave-11 MY-TURN (mirror construction, ends on own chest).
    # Span-2 winner interior (0.067).
    "my-turn": {"hand": "L", "sh": (-0.1, -0.3, -0.9),
                "el": (-1.1, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2)},
    # Wave-11 HAPPY (Lifeprint happy.htm: bilateral flat hands
    # palms-back, circle forward-down-back-up, upswing at chest;
    # LOOP mid-cycle-offset convention carries the cyclic read).
    # Span-2 winner (0.039) both sides.
    "happy": {"hand": "b", "sh": (-0.1, -0.3, -0.9),
              "el": (-1.4, -0.5, 0.0), "wr": (-0.3, 0.3, -1.0),
              "lhand": "b", "lsh": (-0.1, -0.3, -0.9),
              "lel": (-1.4, -0.5, 0.0), "lwr": (-0.3, 0.3, -1.0)},
    # Wave-11 UNDERSTAND (Lifeprint understand.htm: bent index on
    # thumb pad near forehead, flick up; X-hook start, n1 end via
    # the HOW-MANY morph path). Placement fixed by 4-round probe
    # descent: knuckle 1.60 vs brow 1.657, n1 flick reaches brow.
    "understand": {"hand": "X", "sh": (0.7, -0.6, -1.3),
                   "el": (-1.9, -1.4, -0.1), "wr": (0.5, 0.1, -0.3)},
    # Wave-12 WHAT (Lifeprint what.htm huh-version: bilateral
    # relaxed-5 front, slight forward-out move; wh-q face layer).
    # SWEEP PENDING.
    "what": {"hand": "n5", "sh": (0.0, -0.3, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n5", "lsh": (0.0, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-12 FUN (Lifeprint fun1-4: dom index vertical touching
    # the nose, flick down-forward, both index tips TOUCH
    # center-front). Sweep winner: start span-4 0.031 vs nose mesh,
    # end sym-span2 gap 0.000 bilateral p1 restage. Eye-verified.
    "fun": {"hand": "p1", "sh": (0.2823, -0.8603, -0.6006),
            "el": (1.0255, -0.9934, -1.3817), "wr": (-2.01, 0.1494, 0.287),
            "lhand": "b", "lsh": (0.15, -0.3, -0.9),
            "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-12 SAD (Lifeprint sad.htm: bilateral palms-in ANTERIOR
    # at the face, knuckles eye line, glide down its length).
    # Restage winners (independent landmarks, span-2 both tables;
    # ends span-3 rerun worse so span-2 stands). Eye-verified.
    "sad": {"hand": "b", "sh": (0.9, -0.7, -1.4),
            "el": (-2.1, -1.4, -0.1), "wr": (-0.4, 0.1, 0.4),
            "lhand": "b", "lsh": (0.9, -0.7, -1.4),
            "lel": (-2.1, -1.4, -0.1), "lwr": (-0.4, 0.1, 0.4)},
    # Wave-12 WONDERFUL (Lifeprint wonderful.htm: bilateral 5s
    # push forward at HEAD height; scored for #118, overlaps SUNDAY
    # v2 so the push stays linear). Height winners: span-4b 1.277 /
    # span-3c 1.154 vs independent head-normalized targets, wr held.
    # Residual: tips at brow level, not above crown (articulation
    # limit, documented). Eye-verified vs wonderful1-4.
    # WR CANONICALIZATION: the sweep-verified wrist (-2.2,-0.9,-2.6)
    # round-trips through the GLB quaternion bake as its orientation
    # alias (0.9416,-2.2416,0.5416) — matrix-proven identical
    # (maxdiff 1.5e-05) — while the bake gate compares raw XYZ
    # triples. Authored here in the canonical form the pipeline
    # preserves; pose (and stills) unchanged by construction.
    "wonderful": {"hand": "n5", "sh": (0.2, -1.1, -1.5),
                  "el": (-0.2, -0.5, 0.0), "wr": (0.9416, -2.2416, 0.5416),
                  "lhand": "n5", "lsh": (0.2, -1.1, -1.5),
                  "lel": (-0.2, -0.5, 0.0), "lwr": (0.9416, -2.2416, 0.5416)},
    # Wave-13 LEARN (learn.38-42: dom pinched fingertips rise from
    # the flat ndom palm to the chin). pinchO key authored from
    # f-key graft (pinchO.json); FINAL_START 0.021 eye-PASS.
    "learn": {"hand": "pinchO", "sh": (1.1, -0.4, -1.2),
              "el": (-0.4, -0.1, 0.1), "wr": (-0.15, 0.3, -0.05),
              "lhand": "b", "lsh": (0.15, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-13 WORK (work-01/04: bilateral S-fists, dom taps ndom
    # wrist). Recentered span-2 winner 33.0, interior, eye-PASS.
    "work": {"hand": "s", "sh": (1.1797, -0.6422, -0.5375),
             "el": (-2.0406, -1.0141, -0.5094), "wr": (-0.4438, 0.0531, 0.0906),
             "lhand": "s", "lsh": (0.45, -0.1, -0.9),
             "lel": (-1.2, -0.5, 0.0), "lwr": (0.2, 0.1, -0.1)},
    # Wave-13 THAT (that-01: dom p1 index onto the ndom flat palm,
    # low center). Corrected-constant (LOW_Z=-0.3611) desc2 winner
    # 0.020, interior tie-break, eye-PASS.
    "that": {"hand": "p1", "sh": (1.3, -0.8, -0.9),
             "el": (0.2, -0.5, 0.0), "wr": (0.9, 0.1, -1.2),
             "lhand": "b", "lsh": (0.6, 0.1, -0.9),
             "lel": (-1.4, -0.5, 0.0), "lwr": (0.3, 0.3, 0.4)},
    # Wave-13 SLOW (slow-01/02: dom flat-b palm-down glides up the
    # passive ndom forearm). Span-3 center winner 0.151, interior,
    # eye-PASS.
    "slow": {"hand": "b", "sh": (1.15, -0.3, -0.9),
             "el": (-2.2, -0.5, 0.0), "wr": (0.3, -0.1, -2.8),
             "lhand": "b", "lsh": (1.15, -0.4, -0.5),
             "lel": (-0.3, -0.8, 0.0), "lwr": (-0.1, 0.3, -0.6)},
}


def _arm_override(prefix, fallback):
    """Joint-sweep trials: SIGN_SH/SIGN_EL/SIGN_WR envs as x,y,z
    override one arm joint for this run (see cookbook joint-sweep
    method). Unset envs keep the SIGNS values."""
    raw = os.environ.get(prefix)
    if raw is None:
        return fallback
    return tuple(float(v) for v in raw.split(","))


def tables_for_host():
    """(starts, ends) tables for the render host: jay's per-rig arms,
    shared female-rig citations otherwise."""
    if HOST_NAME == "jay":
        return SIGNS_JAY, SIGNS_END_JAY
    return SIGNS, SIGNS_END


def shot_sign(name, out, focus="torso"):
    starts, _ends = tables_for_host()
    sign = starts[name]
    hand = _load_handshapes()[sign["hand"]]
    arm = (_arm_override("SIGN_SH", sign["sh"]),
           _arm_override("SIGN_EL", sign["el"]),
           _arm_override("SIGN_WR", sign["wr"]))
    left = None
    if "lhand" in sign:
        left = (_load_handshapes()[sign["lhand"]],
                (_arm_override("SIGN_LSH", sign["lsh"]),
                 _arm_override("SIGN_LEL", sign["lel"]),
                 _arm_override("SIGN_LWR", sign["lwr"])))
    return shot_signing_torso(out, hand, arm=arm, left=left,
                              focus=focus)


# Movement end-holds for sign animations: the terminal arm of
# the citation movement, derived the same way as SIGNS (joint
# sweep against the citation end frame).
# THANK-YOU end: hand forward-down at chest height, fingers
# forward, palm down (measured wrist (-0.183,-0.204,1.242),
# fingers (0.18,-0.98,0.08), palm (0.19,-0.05,-0.98)) — the
# Vicars thank-you-02 frame.
SIGNS_END = {
    # 2026-12-04 twist cap: end wrist was 176 deg (quaternion) from the
    # start wrist, all on the wrist bone (fiona front f66 wrung wrist).
    # end wrist = slerp(start, end, 0.5): 88 deg from start. candidate.
    "friend": {"sh": (0.0072, -0.0518, -0.2756), "el": (1.425, -0.9985, -1.6509),
               "wr": (0.2705, -0.6345, 0.6157),
               "lhand": "X", "lsh": (0.0072, -0.0518, -0.2756),
               "lel": (1.425, -0.9985, -1.6509), "lwr": (0.2705, -0.6345, 0.6157)},
    # 2026-11-28: same wrist target and palm down (-0.84), elbow kept
    # bent 0.15 rad so the arc never locks straight; arm clear of the
    # torso by 14 mm or more on all four female rigs.
    # 2026-12-02: IK end from the same solve as the start (above).
    # 2026-12-03: palm UP, not down. The asllvd signer, Signing Time
    # and Ava all finish forward and down with the palm up; the 12-02
    # end dropped the hand onto the chest. Wrist (-0.092, -0.267,
    # 1.220), 27 cm ahead of the chest, fingers forward, palm up
    # (0.26, 0.19, 0.95), elbow at the side (-0.188, -0.046, 1.223).
    # Palm normal here is index-to-pinky knuckles crossed with the
    # finger direction. sign_pose_metrics.py palm_up reads fngMidA
    # column 0, which runs along the fingers (dot 0.99 at bind, start
    # and end), so its palm_up_end of -0.01 means fingers level, not
    # palm sideways. The gate does not judge it.
    # Solved next to the start so the euler path stays one arc: the
    # fingertip runs forward and down (z 1.55 -> 1.49 -> 1.40 ->
    # 1.30 -> 1.20) while the palm turns from the face to up.
    "thank-you": {"sh": (0.3287, -0.9288, -0.6394), "el": (-0.2128, -0.2932, -1.1483),
                  "wr": (-1.3741, -0.6627, 0.3595)},
    # HELLO end: the wave finishes a hand-width outward of the
    # forehead, still high, palm out (same wrist as the citation;
    # the travel is shoulder abduction, not a drop).
    "hello": {"sh": (0.4949, -1.2617, -0.666), "el": (0.1813, -0.6881, -0.3369),
              "wr": (-1.2017, 0.3736, 0.5247)},
    # Numbers: static holds, a small settle separates end from
    # start so the clip reads held, not frozen.
    "one": {"sh": (0.0, -0.6, -0.9), "el": (-2.0, -0.5, 0.0),
            "wr": (0.0, 0.1, -0.35)},
    "two": {"sh": (0.0, -0.6, -0.9), "el": (-2.0, -0.5, 0.0),
            "wr": (0.0, 0.1, -0.35)},
    "three": {"sh": (0.0, -0.6, -0.9), "el": (-2.0, -0.5, 0.0),
              "wr": (0.0, 0.1, -0.35)},
    "four": {"sh": (0.0, -0.6, -0.9), "el": (-2.0, -0.5, 0.0),
             "wr": (0.0, 0.1, -0.35)},
    "five": {"sh": (0.0, -0.6, -0.9), "el": (-2.0, -0.5, 0.0),
             "wr": (0.0, 0.1, -0.35)},
    # ZERO end: thrust forward from the box, held (the firm stop).
    "zero": {"hand": "O", "sh": (0.0, -0.9, -0.9),
             "el": (-1.2, -0.5, 0.0), "wr": (0.0, 0.1, -0.4)},
    # YES end: fist nodded down at the wrist.
    "yes": {"sh": (0.3888, -0.9991, -0.6925), "el": (0.0474, -0.5608, -1.0847),
            "wr": (2.6743, -0.9289, 0.1882)},
    # NO end: wrist snapped down, fingers toward the thumb.
    "no": {"sh": (0.3766, -1.0487, -0.6366), "el": (0.2223, -0.6585, -0.7188),
           "wr": (-1.3736, -0.0218, 0.1924)},
    # QUESTION end: wrist curved sideways, mid-draw.
    "question": {"sh": (0.5228, -1.4448, -0.856), "el": (-0.7051, 0.0261, -1.1655),
                 "wr": (-0.1514, -0.0375, 0.957)},
    # Numbers: static holds, a small settle separates end from start.
    "six": {"sh": (0.0, -0.9, 0.0), "el": (0.5, -1.5, 0.0),
            "wr": (0.5, 0.1, 0.15)},
    "seven": {"sh": (0.3131, -0.959, -0.5894), "el": (0.0668, -0.6295, -1.2335),
              "wr": (1.1582, -0.9555, 1.3703)},
    "eight": {"sh": (0.2514, -0.7168, -0.6509), "el": (0.8647, -0.7958, -1.3291),
              "wr": (1.0089, -0.5675, 0.8839)},
    "nine": {"sh": (0.2126, -0.642, -0.6212), "el": (0.9002, -0.8587, -0.9988),
             "wr": (-0.2413, -0.2467, 1.0211)},
    # FIRST/SECOND end: wrist twisted from the citation.
    "first": {"sh": (0.2275, -0.6718, -0.6324), "el": (0.8401, -0.8025, -1.1127),
              "wr": (-2.4796, -0.2117, 0.3463)},
    "second": {"sh": (0.1935, -0.6145, -0.5935), "el": (0.8522, -0.802, -1.1304),
               "wr": (-2.6126, -0.3346, 0.1544)},
    # HOW-MANY end: both fists open to 5s, palms up, slight widening.
    "how-many": {"hand": "n5", "sh": (0.0, -0.3, -0.9),
                 "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                 "lhand": "n5", "lsh": (0.0, -0.3, -0.9),
                 "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Batch-6 ends: TRUST keeps arms, drops to S fists (squeeze+drop
    # mid-frame); STORE pivots forward (mid-pivot frame).
    "trust": {"hand": "s", "sh": (0.0, -0.5, -0.9),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "s", "lsh": (0.0, -0.5, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    "store": {"hand": "O", "sh": (0.3, -0.3, -0.9),
              "el": (-0.8, -0.5, 0.0), "wr": (0.5, 0.1, 0.6),
              "lhand": "O", "lsh": (0.3, -0.3, -0.9),
              "lel": (-0.8, -0.5, 0.0), "lwr": (0.5, 0.1, 0.6)},
    "box": {"hand": "bent", "sh": (0.0, -0.6, -0.9),
            "el": (-1.0, -0.5, 0.0), "wr": (0.5, 0.1, 0.6),
            "lhand": "bent", "lsh": (0.0, -0.6, -0.9),
            "lel": (-1.0, -0.5, 0.0), "lwr": (0.5, 0.1, 0.6)},
    "package": {"hand": "C", "sh": (0.3, -0.3, -0.9),
                "el": (-0.9, -0.5, 0.0), "wr": (0.4, 0.1, 0.3),
                "lhand": "C", "lsh": (0.3, -0.3, -0.9),
                "lel": (-0.9, -0.5, 0.0), "lwr": (0.4, 0.1, 0.3)},
    "car": {"hand": "s", "sh": (0.55, -0.6, -0.9),
            "el": (-1.2, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
            "lhand": "s", "lsh": (0.55, -0.6, -0.9),
            "lel": (-1.2, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    "authorize": {"hand": "k", "sh": (0.2, -0.3, -0.9),
                  "el": (-0.8, -0.5, 0.0), "wr": (0.8, 0.1, 0.3)},
    "able": {"hand": "s", "sh": (0.0, -0.5, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "s", "lsh": (0.0, -0.5, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    "service": {"hand": "a", "sh": (0.0, -0.15, -0.9),
                "el": (-0.9, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2),
                "lhand": "b", "lsh": (0.15, -0.15, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Batch-14 SCALE end: the alternation swapped (R down / L up).
    "scale": {"hand": "b", "sh": (0.0, -0.2, -0.9),
              "el": (-0.4, -0.5, 0.0), "wr": (-1.0, 0.1, 1.4),
              "lhand": "b", "lsh": (0.1, -0.6, -0.9),
              "lel": (-0.8, -0.5, 0.0), "lwr": (-1.4, 0.1, -1.4)},
    "fire": {"hand": "n5", "sh": (0.0, -0.45, -0.9),
             "el": (-0.8, -0.5, 0.0), "wr": (-0.5, -0.5, -0.45),
             "lhand": "n5", "lsh": (0.1, -0.6, -0.9),
             "lel": (-0.8, -0.5, 0.0), "lwr": (-0.5, -0.5, 0.45)},
    "wall": {"hand": "b", "sh": (0.0934, -0.46, -0.3941),
             "el": (0.2263, -0.7683, 0.7288), "wr": (0.1806, -0.1475, 1.0311),
             "lhand": "b", "lsh": (0.4, -0.6, -0.9),
             "lel": (-0.6, -0.5, 0.0), "lwr": (-1.0, -0.5, -0.45)},
    # SIDE end: same side arm, wrist z raised -0.45 -> 0.0 so the
    # fingers swing down-forward (sweep: fdir z +0.55 -> +0.37);
    # the f12->f44 interpolation IS the downbeat.
    "side": {"sh": (-0.15, -0.3, -0.9),
             "el": (-0.3, -0.5, 0.0), "wr": (-1.0, -1.0, -2.1)},
    # SPACE end: opposite circle phase on the same arm (PLEASE/SORRY
    # precedent); the wrist-z arc IS the area outline.
    "space": {"sh": (0.0, -0.6, -0.9),
              "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.1)},
    # LOAD end: the lifted hold (wrist lift carries the heave).
    "load": {"sh": (0.0, -0.3, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, 0.0),
             "lhand": "bent", "lsh": (0.0, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, 0.0)},
    # BALANCE end: rock swapped (R-up/L-down).
    "balance": {"sh": (0.0, -0.3, -0.9),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, 0.3),
                "lhand": "b", "lsh": (0.0, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.3)},
    # TOGETHER end: the contact hold (27mm proxy gap, opposed
    # fingers); the f12->f44 interpolation IS the gather.
    "together": {"sh": (0.7, -0.6, -0.9),
                 "el": (-1.2, -0.5, 0.0), "wr": (0.0, 0.2, -0.6),
                 "lhand": "b", "lsh": (0.5, -0.6, -0.9),
                 "lel": (-1.2, -0.5, 0.0), "lwr": (0.2, 0.2, -0.6)},
    # SELF end: the ME-arm chest hold = thumb-side contact.
    "self": {"sh": (0.7, -0.3, -1.0),
             "el": (-1.9, -1.0, -0.1), "wr": (1.7, 0.0, 0.0)},
    # PIPE end: the settle (elbow -1.0 -> -0.9, PACKAGE precedent).
    "pipe": {"hand": "C", "sh": (0.3, -0.3, -0.9),
             "el": (-0.9, -0.5, 0.0), "wr": (0.4, 0.1, 0.3),
             "lhand": "C", "lsh": (0.3, -0.3, -0.9),
             "lel": (-0.9, -0.5, 0.0), "lwr": (0.4, 0.1, 0.3)},
    # LINE end: the zero-thrust arm with the n1 hand = drawn through.
    # Fingers pitch forward with wrist-z (SPACE/SIDE precedent).
    "line": {"sh": (0.0, -0.9, -0.9),
             "el": (-1.2, -0.5, 0.0), "wr": (0.0, 0.1, 0.2)},
    # Batch-13 compound parts. SMALL (Lifeprint small.htm: bilateral
    # palms-facing, brought together): wide start, closed end.
    # OBSERVE (V at eyes swinging forward, Joy-of-Signing +
    # masters-tech O-dictionary concurring): eye-height start, swung
    # end. DEPEND-ON (Lifeprint depend.htm photos: bilateral index
    # tips meeting): apart start, touching end; uses n1 both sides
    # (HOW-MANY precedent: left reads NUMBERS keys).
    "small": {"hand": "b", "sh": (0.5, -0.3, -0.9),
              "el": (-0.5, -0.5, 0.0), "wr": (-0.3, 0.1, 0.0),
              "lhand": "b", "lsh": (0.5, -0.3, -0.9),
              "lel": (-0.5, -0.5, 0.0), "lwr": (-0.3, 0.1, 0.0)},
    "observe": {"hand": "V", "sh": (0.3, -0.9, 0.0),
                "el": (0.0, -0.3, 0.0), "wr": (0.3, 0.0, 0.0)},
    "depend": {"hand": "n1", "sh": (0.5, -0.3, -0.9),
               "el": (-0.5, -0.5, 0.0), "wr": (0.0, 0.1, 0.0),
               "lhand": "n1", "lsh": (0.5, -0.3, -0.9),
               "lel": (-0.5, -0.5, 0.0), "lwr": (0.0, 0.1, 0.0)},
    "name": {"hand": "h", "sh": (0.7629, -0.4445, -0.4023),
             "el": (-1.2718, -1.2299, -0.2379), "wr": (-0.8433, 0.2884, -0.0599),
             "lhand": "h", "lsh": (0.9, -0.6, -0.9),
             "lel": (-1.2, -0.5, 0.0), "lwr": (-0.2, 0.0, 0.45)},
    # Batch-16 greetings ends. GOODBYE: HELLO travel carried
    # through (shoulder-Z -0.45 = waved across). PLEASE/SORRY:
    # opposite circle phases (numbers-row / yes-end wrists).
    # WELCOME: the six-row flexion hold = up-and-out end state.
    "goodbye": {"sh": (0.1663, -0.5098, -0.6191),
                "el": (1.3823, -1.196, -0.8876), "wr": (-2.0337, -0.2302, 0.4085)},
    "please": {"sh": (0.298, -0.4949, -0.4482), "el": (-0.2954, -1.0454, -1.7354),
               "wr": (0.2794, 0.6764, -0.5322)},
    "sorry": {"sh": (0.7, -0.3, -1.0), "el": (-1.9, -1.0, -0.1),
              "wr": (1.7, 0.0, -0.1)},
    "welcome": {"sh": (0.0, -0.9, 0.0), "el": (0.5, -1.5, 0.0),
                "wr": (0.5, 0.1, 0.2)},
    # Batch-10 letter ends mirror the starts (static holds; the
    # queue's in/hold/out envelope carries the motion).
    # fs-h mirrors the HOSTS restage (sideways H, same values).
    # 8: index+ring+pinky up, middle folded to the thumb (n8).
    # Only digit with a baked clip; other digits stay deferred.
    "fs-8": {"hand": "n8", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-a": {"hand": "a", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-b": {"hand": "b", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-c": {"hand": "C", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-d": {"hand": "D", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-e": {"hand": "E", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-f": {"hand": "f", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-g": {"hand": "G", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-h": {"hand": "h", "sh": (-0.9, -0.2, -1.2),
             "el": (-2.5, -0.5, 0.0), "wr": (0.0, 0.1, -0.2)},
    "fs-i": {"hand": "I", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    # J: static I-hand hold with hooked wrist; the J trace motion is
    # NOT staged (movement uncertified) — same bar as the Batch-10
    # static Z hold. Tune the hook on pixels.
    "fs-j": {"hand": "I", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.4, 0.9)},
    "fs-k": {"hand": "k", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-l": {"hand": "L", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-m": {"hand": "M", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-n": {"hand": "N", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-o": {"hand": "O", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-p": {"hand": "P", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.8, 0.1, 0.2)},
    "fs-q": {"hand": "G", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.8, 0.1, 0.2)},
    "fs-r": {"hand": "R", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-s": {"hand": "s", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-t": {"hand": "T", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-u": {"hand": "U", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-v": {"hand": "V", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-w": {"hand": "W", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-x": {"hand": "X", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-y": {"hand": "Y", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    "fs-z": {"hand": "n1", "sh": (0.2, -0.4, -0.7),
             "el": (0.0, -0.6, 0.0), "wr": (0.0, 0.0, 0.0)},
    # Batch-5 ends: small settles; YOU pushes forward, WHERE offsets
    # laterally (mid-shake), WHO shifts (mid-circle), TRUE pushes out
    # from the mouth, ME presses to the chest. Movement uncertified.
    "you": {"sh": (0.3, -0.6, -0.9), "el": (0.1, -0.5, 0.0),
            "wr": (0.0, 0.1, 0.4)},
    "where": {"sh": (0.1006, -0.3579, -0.5429), "el": (1.037, -0.8833, -1.0485),
              "wr": (-0.3339, 0.0065, 1.3627)},
    "this": {"sh": (0.3, -0.3, -0.9), "el": (0.0, -0.5, 0.0),
             "wr": (0.5, 0.1, 0.35)},
    "who": {"sh": (0.3, -1.2, -0.15), "el": (0.0, -0.7, 0.0),
            "wr": (0.0, 0.1, 0.2)},
    "true": {"sh": (0.3, -1.2, 0.0), "el": (0.1, -0.5, 0.0),
             "wr": (0.5, 0.1, 0.4)},
    "me": {"sh": (0.7, -0.3, -1.0), "el": (-1.9, -0.95, -0.1),
           "wr": (1.65, 0.0, -0.45)},
    # Batch-7 v2 ends: settles separate end from start; the cited
    # travel lives in the END offset (movement uncertified).
    "secure": {"sh": (0.0, -0.6, -0.5),
               "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
               "lhand": "s", "lsh": (0.0, -0.6, -0.5),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # BUILD end: hands layered a step upward (stacking).
    "build": {"sh": (0.0, -0.5, -0.9),
              "el": (-1.2, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "bent", "lsh": (0.0, -0.5, -0.9),
              "lel": (-1.2, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # STORE-V2 end: forward pivot (mid-pivot frame, as v1 STORE).
    "store-v2": {"hand": "O", "sh": (0.3, -0.3, -0.9),
                 "el": (-0.8, -0.5, 0.0), "wr": (0.5, 0.1, 0.6),
                 "lhand": "O", "lsh": (0.3, -0.3, -0.9),
                 "lel": (-0.8, -0.5, 0.0), "lwr": (0.5, 0.1, 0.6)},
    # CONNECT end: hands brought together (narrowed).
    "connect": {"sh": (0.0, -0.3, -0.4),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                "lhand": "f", "lsh": (0.0, -0.3, -0.4),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # PROGRAM end: small opposed settle.
    "program": {"sh": (0.0, -0.3, -0.9),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.35),
                "lhand": "b", "lsh": (0.0, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.35)},
    # START end: dom index twisted at the base.
    "start": {"sh": (0.2125, -0.6212, -0.6415),
              "el": (0.5137, -0.5359, -1.1393), "wr": (-0.6322, 0.4613, 0.2369),
              "lhand": "b", "lsh": (0.0, -0.6, -0.6),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # STOP end: dom chopped down onto the base palm.
    "stop": {"sh": (0.8, -0.5, -0.4031),
             "el": (-1.0, -1.1984, -0.9016), "wr": (-0.4422, -0.3391, 0.2547),
             "lhand": "b", "lsh": (0.0, -0.6, -0.6),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # SLOW end: dom slid up the forearm.
    "slow": {"sh": (0.0, -0.8, -0.9),
             "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.4),
             "lhand": "b", "lsh": (0.0, -0.5, -0.6),
             "lel": (-0.6, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # BREAK end: snap-apart twist.
    "break": {"sh": (0.0, -0.3, -0.9),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.2, 0.3, -0.4),
              "lhand": "s", "lsh": (0.0, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.8, 0.3, -0.4)},
    # QUEUE end: lined up (narrowed).
    "queue": {"sh": (0.0, -0.3, -0.4),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "n1", "lsh": (0.0, -0.3, -0.4),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # LOOP end: mid-cycle offset.
    "loop": {"sh": (0.0, -0.5, -0.6),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n1", "lsh": (0.0, -0.5, -0.6),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # NODE end: DH strikes toward the NDH midfinger (midline).
    "node": {"sh": (0.0, -0.3, -0.2),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n1", "lsh": (0.0, -0.3, -0.4),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # FUNCTION / COMPONENT end: static settle.
    "function": {"sh": (0.0, -0.6, -0.9),
                 "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.35)},
    "component": {"sh": (0.0, -0.6, -0.9),
                  "el": (-2.0, -0.5, 0.0), "wr": (0.0, 0.1, -0.35)},
    # BRANCH end: dom veers off (diverge exit-ramp).
    "branch": {"sh": (0.0, -0.3, -1.2),
               "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
               "lhand": "n1", "lsh": (0.0, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # PULL end: hauled toward the signer.
    "pull": {"sh": (0.0, -0.3, -1.2),
             "el": (-1.2, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "s", "lsh": (0.0, -0.3, -1.2),
             "lel": (-1.2, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # PUSH end: pressed forward (extended).
    "push": {"sh": (0.0, -0.3, -0.9),
             "el": (-0.6, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "b", "lsh": (0.0, -0.3, -0.9),
             "lel": (-0.6, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # ENCRYPT end: crossed hands moved together DS.
    "encrypt": {"sh": (0.2, -0.3, -0.9),
                "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                "lhand": "n1", "lsh": (0.2, -0.3, -0.9),
                "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # AUTHENTICATE end: dom stamped onto the palm.
    "authenticate": {"sh": (0.3, -0.4, -0.5),
                     "el": (0.0, -0.5, 0.0), "wr": (0.5, 0.1, 0.4),
                     "lhand": "b", "lsh": (0.0, -0.6, -0.6),
                     "lel": (-1.0, -0.5, 0.0),
                     "lwr": (-0.5, 0.3, -0.4)},
    # DEPENDENCY end: DH pressed down onto the NDH FT.
    "dependency": {"sh": (0.0, -0.3, -0.5),
                   "el": (-1.3, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                   "lhand": "n1", "lsh": (0.0, -0.3, -0.5),
                   "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # ORCHESTRATE end: reins slid forward.
    "orchestrate": {"sh": (0.0, -0.3, -0.9),
                    "el": (-0.8, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
                    "lhand": "s", "lsh": (0.0, -0.3, -0.9),
                    "lel": (-0.8, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # CLOSE end: cupboard doors shut (narrowed).
    "close": {"sh": (0.0, -0.3, -0.3),
              "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
              "lhand": "b", "lsh": (0.0, -0.3, -0.3),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-10 ends (SWEEP PENDING, sweep refines against citations).
    # HELP end: raised hold after the lift.
    "help": {"sh": (0.0, -0.45, -0.9),
             "el": (-0.7, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2),
             "lhand": "bl", "lsh": (0.15, -0.45, -0.9),
             "lel": (-0.8, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # FINISH end: twisted to palms-forward.
    "finish": {"sh": (0.0, -0.3, -0.9),
               "el": (-1.0, -0.5, 0.0), "wr": (0.2, 0.1, -0.2),
               "lhand": "n5", "lsh": (0.0, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (0.2, 0.1, -0.2)},
    # REPEAT end: bent fingertips down on the flat palm.
    "repeat": {"sh": (0.0, -0.3, -0.9),
               "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.1, -0.4),
               "lhand": "b", "lsh": (0.15, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.6)},
    # FALSE end: swept past the nose midline.
    "false": {"sh": (0.3392, -0.9278, -0.6596),
              "el": (0.838, -0.9315, -1.4868), "wr": (-1.6124, 0.3329, 0.3052)},
    # Wave-11 ends (span-2 winners, same-basin as starts).
    # YOUR-TURN end: rolled forward (0.064).
    "your-turn": {"sh": (-0.2, -0.5, -0.9),
                  "el": (-1.1, -0.5, 0.0), "wr": (0.1, 0.2, -0.5)},
    # MY-TURN end: rolled back onto own chest (0.045).
    "my-turn": {"sh": (0.3, -0.2, -1.0),
                "el": (-1.7, -0.5, 0.0), "wr": (0.3, 0.1, -0.3)},
    # HAPPY end: upswing at the chest (0.040).
    "happy": {"sh": (0.1, -0.3, -0.9),
              "el": (-1.6, -0.5, 0.0), "wr": (-0.5, 0.3, -1.0),
              "lhand": "b", "lsh": (0.1, -0.3, -0.9),
              "lel": (-1.6, -0.5, 0.0), "lwr": (-0.5, 0.3, -1.0)},
    # UNDERSTAND end: index flicked up (n1 morph).
    "understand": {"hand": "n1", "sh": (0.7, -0.6, -1.3),
                   "el": (-1.9, -1.4, -0.1), "wr": (0.5, 0.1, -0.3)},
    # Wave-12 ends (SWEEP PENDING on starts; ends move with winners).
    # WHAT end: slightly forward and out.
    "what": {"sh": (0.0, -0.45, -0.9),
             "el": (-0.8, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n5", "lsh": (0.0, -0.45, -0.9),
             "lel": (-0.8, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # FUN end: bilateral p1, index tips TOUCH center-front
    # (sym-span2 gap 0.000). Eye-verified vs fun4.
    "fun": {"hand": "p1", "sh": (0.1763, -0.5776, -0.5784),
            "el": (0.726, -0.6918, -1.2043), "wr": (-0.7, 0.1991, 0.2484),
            "lhand": "p1", "lsh": (0.5, -0.4, -0.9),
            "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.1, -0.8)},
    # SAD end: down-glide to upper chest, hands meet center-front
    # (restage winner span-2 0.030). Eye-verified.
    "sad": {"sh": (1.6, -1.3, -0.6),
            "el": (-2.0, -0.9, 0.0), "wr": (-0.5, 0.1, -2.0),
            "lhand": "b", "lsh": (1.6, -1.3, -0.6),
            "lel": (-2.0, -0.9, 0.0), "lwr": (-0.5, 0.1, -2.0)},
    # WONDERFUL end: pushed slightly forward/up at head height
    # (span-3c winner 1.154, dX 0.000 linear, no SUNDAY arc).
    # Wr canonicalized (see SIGNS comment): same pose, gate-stable.
    "wonderful": {"sh": (0.0, -1.2, -1.35),
                  "el": (0.0, -0.5, 0.0), "wr": (0.9416, -2.2416, 0.5416),
                  "lhand": "n5", "lsh": (0.0, -1.2, -1.35),
                  "lel": (0.0, -0.5, 0.0), "lwr": (0.9416, -2.2416, 0.5416)},
    # Wave-13 ends (SWEEP PENDING).
    # LEARN end: dom pinched hand at the chin. Span-4 winner
    # 0.029 (eye CONDITIONAL PASS, chin adjacency measured).
    "learn": {"hand": "pinchO", "sh": (1.5, -0.9, -1.4),
              "el": (-1.8, -1.0, -0.1), "wr": (-0.3, 0.3, -0.8),
              "lhand": "b", "lsh": (0.15, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # WORK end: dom S-fist down onto the ndom wrist. Recentered
    # span-2 winner 24.3, grid center, eye-PASS.
    "work": {"hand": "s", "sh": (0.7768, -0.5783, -0.4706),
             "el": (-1.6973, -0.9036, -1.0793), "wr": (-2.362, 0.0388, -0.8356),
             "lhand": "s", "lsh": (0.45, -0.1, -0.9),
             "lel": (-1.2, -0.5, 0.0), "lwr": (0.2, 0.1, -0.1)},
    # THAT end: dom index tip on the ndom palm. Corrected-constant
    # desc6 winner 0.126, grid center, gap 0.033, eye-PASS.
    "that": {"hand": "p1", "sh": (1.4, -0.2, -0.9),
             "el": (-1.2, -0.5, 0.0), "wr": (0.9, 0.1, 2.4),
             "lhand": "b", "lsh": (0.6, 0.1, -0.9),
             "lel": (-1.4, -0.5, 0.0), "lwr": (0.3, 0.3, 0.4)},
    # SLOW end: dom hand glided up the ndom forearm. Domfull2
    # 0.066 (tie broken to elbow-continuous row, basin-consistent
    # with starts, eye-PASS); span-3/4 wider minima rejected
    # (hyperextended elbows past straight).
    "slow": {"hand": "b", "sh": (1.15, 0.05, -1.2),
             "el": (-2.2, -0.4, 0.0), "wr": (0.1, -0.1, -3.0),
             "lhand": "b", "lsh": (1.15, -0.4, -0.5),
             "lel": (-0.3, -0.8, 0.0), "lwr": (0.1, 0.3, -0.4)},
}


# Jay (adult_male) citation arms, per-rig derived (decision 0005).
# Same schema as SIGNS; export/verify --host jay resolve here instead
# of SIGNS. THANK-YOU start = chin-descent winner (lips 6.2mm,
# eye-verified contact on jay).
SIGNS_JAY = {
    "thank-you": {"hand": "b", "sh": (0.95, -0.19, -0.96),
                  "el": (-1.86, -1.25, -0.31),
                  "wr": (-0.05, 0.0, -0.37)},
    # HELLO start: brow-line sweep winner (score 1.0: dz +18.2mm
    # vs fiona +17.4, lat 201.4 vs 201.3; head clearance +252mm).
    "hello": {"hand": "b", "sh": (-0.40, -0.88, -0.07),
              "el": (0.07, -1.50, 0.00),
              "wr": (1.20, 0.00, -0.11)},
    # YES start: anchor-relative tip match (score 0.037; S fist
    # in chest signing space, nod reads from the wrist snap).
    "yes": {"hand": "s", "sh": (-0.05, -0.60, -0.90),
            "el": (-2.20, -0.50, 0.00),
            "wr": (0.20, 0.10, -0.10)},
    # NO start: anchor-relative tip match (score 0.066; H hand
    # staged in the box, fingers level).
    "no": {"hand": "h", "sh": (-0.05, -0.50, -0.90),
           "el": (-2.10, -0.50, 0.00),
           "wr": (-0.20, 0.10, -0.40)},
    # QUESTION start: anchor-relative tip match (score 0.059; index
    # up staged in the box).
    "question": {"hand": "n1", "sh": (-0.05, -0.50, -0.90),
                 "el": (-2.10, -0.50, 0.00),
                 "wr": (-0.20, 0.10, -0.60)},
    # ME start: anchor-relative tip match (score 0.021; index
    # points at the chest, self-point).
    "me": {"hand": "p1", "sh": (0.55, -0.30, -1.00),
           "el": (-2.00, -1.00, -0.10),
           "wr": (1.70, 0.00, -0.65)},
    # YOU start: anchor-relative tip match (score 0.078; index
    # points at the viewer. direction exact; the 7cm along-axis
    # reach is jay's longer limb, shared by both keyframes so the
    # movement shape is preserved).
    "you": {"hand": "p1", "sh": (0.20, -0.60, -0.90),
            "el": (0.20, -0.50, 0.00),
            "wr": (0.00, 0.10, 0.40)},
    # THIS start: anchor-relative tip match (score 0.084; index
    # points down-forward at the referent. direction exact; same
    # along-axis reach pattern as YOU, shared by both keyframes).
    "this": {"hand": "p1", "sh": (0.20, -0.40, -0.90),
             "el": (0.10, -0.50, 0.00),
             "wr": (0.50, 0.10, 0.20)},
    # WHERE start: anchor-relative tip match (score 0.074; index
    # points at the viewer, palm facing. direction exact; same
    # along-axis reach pattern as YOU/THIS).
    "where": {"hand": "p1", "sh": (0.20, -0.60, -0.90),
              "el": (-0.20, -0.50, 0.00),
              "wr": (0.00, 0.10, 0.40)},
    # WHO start: anchor-relative tip match, span-2 refinement
    # (score 0.089; index points down-forward at face height.
    # direction exact; 6cm forward reach is jay's longer limb).
    "who": {"hand": "p1", "sh": (0.00, -1.20, 0.00),
            "el": (0.40, -0.70, 0.00),
            "wr": (-0.40, 0.10, -0.20)},
    # TRUE start: anchor-relative tip match, span-2 refinement
    # (score 0.095; index forward from face height. direction
    # exact; same along-axis reach pattern as WHO).
    "true": {"hand": "p1", "sh": (0.00, -1.20, 0.00),
             "el": (0.40, -0.50, 0.00),
             "wr": (0.30, 0.10, 0.00)},
    # TRUST start: anchor-relative tip match, span-2 refinement
    # (score 0.063; bilateral drop, direction exact). left mirrors
    # right (symmetric citation, same as fiona).
    "trust": {"hand": "n5", "sh": (-0.10, -0.30, -0.90),
              "el": (-1.20, -0.50, 0.00),
              "wr": (-0.50, 0.30, -0.40),
              "lhand": "n5", "lsh": (-0.10, -0.30, -0.90),
              "lel": (-1.20, -0.50, 0.00),
              "lwr": (-0.50, 0.30, -0.40)},
    # STORE-V2 start: anchor-relative tip match, span-2 refinement
    # (score 0.080; bilateral flattened-O fingertips-down, direction
    # near-exact; span-3/span-4 scored worse so the span-2 winner
    # stands). left mirrors right (symmetric citation, same as fiona).
    "store-v2": {"hand": "O", "sh": (0.00, -0.30, -0.90),
                 "el": (-0.60, -0.50, 0.00),
                 "wr": (0.10, 0.10, 0.00),
                 "lhand": "O", "lsh": (0.00, -0.30, -0.90),
                 "lel": (-0.60, -0.50, 0.00),
                 "lwr": (0.10, 0.10, 0.00)},
    # AUTHORIZE start: anchor-relative tip match, span-2 refinement
    # (score 0.080; initialized PERMISSION, P = k config + wrist
    # flexion, dominant front hold; span-3 scored worse so the
    # span-2 winner stands; ALLOW sense NOT staged).
    "authorize": {"hand": "k", "sh": (0.10, -0.30, -0.90),
                  "el": (-1.30, -0.50, 0.00),
                  "wr": (1.00, 0.10, 0.20)},
    # PACKAGE start: anchor-relative tip match, span-4 refinement
    # (score 0.079; bilateral C, neutral; span-2/span-3 hugged the
    # low-elbow edge, span-4 basin stable across both tables with
    # matching start->end travel). left mirrors right (symmetric
    # citation, same as fiona).
    "package": {"hand": "C", "sh": (0.30, -0.30, -0.90),
                "el": (-0.20, -0.50, 0.00),
                "wr": (-0.40, 0.10, 0.30),
                "lhand": "C", "lsh": (0.30, -0.30, -0.90),
                "lel": (-0.20, -0.50, 0.00),
                "lwr": (-0.40, 0.10, 0.30)},
    # ABLE start: anchor-relative tip match, span-2 refinement
    # (score 0.050; bilateral S + drop, TRUST arms; no edge-hug).
    # left mirrors right (symmetric citation, same as fiona).
    "able": {"hand": "s", "sh": (0.00, -0.30, -0.90),
             "el": (-1.20, -0.50, 0.00),
             "wr": (-0.30, 0.30, -0.40),
             "lhand": "s", "lsh": (0.00, -0.30, -0.90),
             "lel": (-1.20, -0.50, 0.00),
             "lwr": (-0.30, 0.30, -0.40)},
    # SERVICE start: anchor-relative tip match, span-2 refinement
    # (score 0.054 at the fiona mirror: dom A on nondom flat palm,
    # both lift; no edge-hug, mirror stands).
    "service": {"hand": "a", "sh": (0.00, -0.30, -0.90),
                "el": (-0.90, -0.50, 0.00),
                "wr": (-0.30, 0.20, -0.20),
                "lhand": "b", "lsh": (0.15, -0.30, -0.90),
                "lel": (-1.00, -0.50, 0.00),
                "lwr": (-0.50, 0.30, -0.40)},
    # Batch-14 SCALE start: anchor-relative tip match, span-3 refinement
    # (score 0.028; B-balance R up / L down; span-2 hugged the elbow
    # edge; elbow/shoulder interior at span-3). left keeps the fiona
    # citation values, asymmetric by design.
    "scale": {"hand": "b", "sh": (0.25, -0.60, -0.90),
              "el": (-1.10, -0.50, 0.00),
              "wr": (-0.80, 0.10, 2.00),
              "lhand": "b", "lsh": (0.00, -0.20, -0.90),
              "lel": (-0.40, -0.50, 0.00),
              "lwr": (-1.00, 0.10, -1.40)},
    # SMALL start: anchor-relative tip match, span-2 refinement
    # (score 0.082; bilateral palms-facing, wide; no edge-hug).
    # left mirrors right (symmetric citation, same as fiona).
    "small": {"hand": "b", "sh": (-0.05, -0.30, -0.90),
              "el": (-0.90, -0.50, 0.00),
              "wr": (0.00, 0.10, 0.40),
              "lhand": "b", "lsh": (-0.05, -0.30, -0.90),
              "lel": (-0.90, -0.50, 0.00),
              "lwr": (0.00, 0.10, -0.40)},
    # OBSERVE start: anchor-relative tip match, span-2 refinement
    # (score 0.090; V at eyes; span-3 scored 0.091, flat, so the
    # span-2 winner stands).
    "observe": {"hand": "V", "sh": (-0.30, -1.20, 0.00),
                "el": (-0.60, -0.50, 0.00),
                "wr": (1.25, 0.00, -0.15)},
    # DEPEND start: anchor-relative tip match, span-2 refinement
    # (score 0.081; bilateral index apart; no edge-hug).
    # left mirrors right (symmetric citation, same as fiona).
    "depend": {"hand": "n1", "sh": (0.25, -0.30, -0.90),
               "el": (-0.70, -0.50, 0.00),
               "wr": (0.30, 0.10, 0.40),
               "lhand": "n1", "lsh": (0.25, -0.30, -0.90),
               "lel": (-0.70, -0.50, 0.00),
               "lwr": (0.30, 0.10, -0.40)},
    # GOODBYE start: anchor-relative tip match, span-2 refinement
    # (score 0.062 same-basin pick; raw winner 0.056 hugged the
    # elbow edge outside the end basin, span-3 worse at 0.069.
    # shoulder-Z -0.15 carries the citation wave travel).
    "goodbye": {"hand": "b", "sh": (0.10, -0.70, -0.15),
                "el": (0.10, -1.50, 0.00),
                "wr": (0.90, 0.10, 0.60)},
    # PLEASE start: anchor-relative tip match, span-3 refinement
    # (score 0.036 interior; span-2 winner 0.031 hugged the wrist
    # low edge. ME-arm chest restage, same choreography as fiona).
    "please": {"hand": "b", "sh": (0.55, -0.30, -1.00),
               "el": (-1.90, -1.00, -0.10),
               "wr": (1.40, 0.00, -0.45)},
    # SORRY start: anchor-relative tip match, span-2 winner
    # (score 0.039; no edge-hug. ME-arm chest restage with the
    # fist hand, same choreography as PLEASE) plus a +0.6 wrist-Y
    # roll: the swept wrist presented the S thumb-side to camera
    # (sideways jut vs fiona's compact fist); joint-sweep renders
    # at wry +/-0.3/0.6 showed +0.6 tucks the thumb across for a
    # compact fist read with the hand still on the sternum.
    "sorry": {"hand": "s", "sh": (0.60, -0.30, -1.00),
              "el": (-2.10, -1.00, -0.10),
              "wr": (1.90, 0.60, -0.45)},
    # WELCOME start: anchor-relative tip match, span-3 refinement
    # (score 0.036 interior; identical citation to PLEASE so the
    # same ME-arm chest hold stands. arc start state).
    "welcome": {"hand": "b", "sh": (0.55, -0.30, -1.00),
                "el": (-1.90, -1.00, -0.10),
                "wr": (1.40, 0.00, -0.45)},
    # Wave-10 HELP start: span-2 winner interior (score 0.054;
    # span-3/4 worse). Asymmetric: left keeps fiona values verbatim.
    "help": {"hand": "ten", "sh": (0.0, -0.3, -0.9),
             "el": (-0.9, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2),
             "lhand": "bl", "lsh": (0.15, -0.3, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-10 FINISH start: span-2 winner (score 0.039; span-3
    # worse). Symmetric: same values both sides.
    "finish": {"hand": "n5", "sh": (-0.1, -0.3, -0.9),
               "el": (-1.4, -0.5, 0.0), "wr": (-0.3, 0.3, -1.0),
               "lhand": "n5", "lsh": (-0.1, -0.3, -0.9),
               "lel": (-1.4, -0.5, 0.0), "lwr": (-0.3, 0.3, -1.0)},
    # Wave-10 REPEAT start: span-2 winner interior (score 0.052;
    # span-3 worse). Asymmetric: left keeps fiona values verbatim.
    "repeat": {"hand": "bent", "sh": (0.0, -0.5, -0.9),
               "el": (-1.2, -0.5, 0.0), "wr": (-0.9, 0.1, -0.8),
               "lhand": "b", "lsh": (0.15, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.6)},
    # Wave-10 FALSE start: span-2 winner (score 0.061) on the
    # chin-anchor restage (eye-verified at the nose).
    "false": {"hand": "p1", "sh": (1.0, -0.3, -1.0),
              "el": (-1.7, -1.4, -0.1), "wr": (0.3, 0.1, -0.3)},
    # Wave-11 YOUR-TURN start: span-2 winner interior (0.067).
    "your-turn": {"hand": "L", "sh": (-0.1, -0.3, -0.9),
                  "el": (-1.1, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2)},
    # Wave-11 MY-TURN start: span-2 winner interior (0.067).
    "my-turn": {"hand": "L", "sh": (-0.1, -0.3, -0.9),
                "el": (-1.1, -0.5, 0.0), "wr": (-0.3, 0.2, -0.2)},
    # Wave-11 HAPPY start: span-2 winner (0.039), both sides.
    "happy": {"hand": "b", "sh": (-0.1, -0.3, -0.9),
              "el": (-1.4, -0.5, 0.0), "wr": (-0.3, 0.3, -1.0),
              "lhand": "b", "lsh": (-0.1, -0.3, -0.9),
              "lel": (-1.4, -0.5, 0.0), "lwr": (-0.3, 0.3, -1.0)},
    # Wave-11 UNDERSTAND start: re-swept on the restage (0.079);
    # #125 elbow-out restage (sh -0.6/-1.3, +181.5mm shirt CLEAR).
    "understand": {"hand": "X", "sh": (0.7, -0.6, -1.3),
                   "el": (-1.9, -1.4, -0.1), "wr": (0.3, 0.1, -0.3)},
    # Wave-12 WHAT jay start: span-2 winner 0.063 (not circular),
    # interior, bilateral mirror left=right. Eye-verified.
    "what": {"hand": "n5", "sh": (-0.1, -0.3, -0.9),
             "el": (-1.2, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n5", "lsh": (-0.1, -0.3, -0.9),
             "lel": (-1.2, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-12 FUN jay start: mirror span-4 winner 0.070 vs fiona
    # nose target; judged on jay's own nose (48mm transfer residual
    # is limb-proportion structural). Eye-verified.
    "fun": {"hand": "p1", "sh": (1.1, 0.1, -1.0),
            "el": (-1.7, -1.4, -0.1), "wr": (-0.5, 0.1, -0.3),
            "lhand": "b", "lsh": (0.15, -0.3, -0.9),
            "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-12 SAD jay start: span-2 winner 0.029, interior all
    # dims, bilateral mirror. Eye-verified (anterior at face).
    "sad": {"hand": "b", "sh": (1.0, -0.5, -1.4),
            "el": (-1.9, -1.4, -0.1), "wr": (-0.2, 0.1, 0.4),
            "lhand": "b", "lsh": (1.0, -0.5, -1.4),
            "lel": (-1.9, -1.4, -0.1), "lwr": (-0.2, 0.1, 0.4)},
    # Wave-12 WONDERFUL jay start: span-2 winner 0.028 (span-3
    # rerun 0.031 worse). Bilateral mirror. Eye-verified.
    # Wr canonicalized (see SIGNS comment): same pose, gate-stable.
    "wonderful": {"hand": "n5", "sh": (0.2, -1.1, -1.5),
                  "el": (-0.6, -0.5, 0.0), "wr": (0.9416, -2.2416, 0.5416),
                  "lhand": "n5", "lsh": (0.2, -1.1, -1.5),
                  "lel": (-0.6, -0.5, 0.0), "lwr": (0.9416, -2.2416, 0.5416)},
    # Wave-13 jay starts = fiona winners verbatim (mirrored; jay
    # eye-verify vs fiona refs at bake).
    "learn": {"hand": "pinchO", "sh": (1.1, -0.4, -1.2),
              "el": (-0.4, -0.1, 0.1), "wr": (-0.15, 0.3, -0.05),
              "lhand": "b", "lsh": (0.15, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    "work": {"hand": "s", "sh": (0.75, -0.4, -1.0),
             "el": (-1.9, -0.5, 0.0), "wr": (0.2, 0.1, -0.7),
             "lhand": "s", "lsh": (0.45, -0.1, -0.9),
             "lel": (-1.2, -0.5, 0.0), "lwr": (0.2, 0.1, -0.1)},
    "that": {"hand": "p1", "sh": (1.3, -0.8, -0.9),
             "el": (0.2, -0.5, 0.0), "wr": (0.9, 0.1, -1.2),
             "lhand": "b", "lsh": (0.6, 0.1, -0.9),
             "lel": (-1.4, -0.5, 0.0), "lwr": (0.3, 0.3, 0.4)},
    "slow": {"hand": "b", "sh": (1.15, -0.3, -0.9),
             "el": (-2.2, -0.5, 0.0), "wr": (0.3, -0.1, -2.8),
             "lhand": "b", "lsh": (1.15, -0.4, -0.5),
             "lel": (-0.3, -0.8, 0.0), "lwr": (-0.1, 0.3, -0.6)},
}


# Jay end-holds, same schema as SIGNS_END. THANK-YOU end = tip-matched
# to the fiona end hold (score 0.019).
SIGNS_END_JAY = {
    "thank-you": {"sh": (0.3, -0.2, -0.55), "el": (-0.1, -0.85, 0.0),
                  "wr": (0.9, 0.0, 0.0)},
    # HELLO end: tip-matched to the fiona end hold (score 0.073,
    # direction exact; outward hold, no contact).
    "hello": {"sh": (-0.25, -0.75, -0.45), "el": (0.0, -1.5, 0.0),
              "wr": (1.1, 0.0, 0.2)},
    # YES end: anchor-relative tip match (score 0.030; wrist
    # snapped down, the nod).
    "yes": {"sh": (-0.05, -0.6, -0.9), "el": (-2.1, -0.5, 0.0),
            "wr": (0.2, 0.1, -0.6)},
    # NO end: anchor-relative tip match (score 0.050; wrist
    # snapped down toward the thumb, the snap).
    "no": {"sh": (-0.05, -0.6, -0.9), "el": (-2.2, -0.5, 0.0),
           "wr": (-0.1, 0.1, -0.7)},
    # QUESTION end: anchor-relative tip match (score 0.055; wrist
    # curved sideways, mid-draw of the question mark).
    "question": {"sh": (-0.1, -0.6, -0.9), "el": (-2.1, -0.4, 0.0),
                 "wr": (-0.2, 0.5, -0.6)},
    # ME end: anchor-relative tip match (score 0.023; settle
    # separates end from start).
    "me": {"sh": (0.55, -0.3, -1.0), "el": (-2.0, -0.95, -0.1),
           "wr": (1.65, 0.0, -0.65)},
    # YOU end: anchor-relative tip match (score 0.079; same
    # along-axis reach as start, movement shape preserved).
    "you": {"sh": (0.2, -0.6, -0.9), "el": (0.1, -0.5, 0.0),
            "wr": (0.1, 0.1, 0.4)},
    # THIS end: anchor-relative tip match (score 0.083; settle
    # separates end from start).
    "this": {"sh": (0.25, -0.4, -0.9), "el": (0.2, -0.5, 0.0),
             "wr": (0.4, 0.1, 0.15)},
    # WHERE end: anchor-relative tip match (score 0.072; wrist
    # fans sideways, the where-sweep).
    "where": {"sh": (0.2, -0.6, -0.9), "el": (-0.2, -0.5, 0.0),
              "wr": (0.2, 0.1, 0.7)},
    # WHO end: anchor-relative tip match, span-2 refinement
    # (score 0.093; settle separates end from start).
    "who": {"sh": (0.0, -1.2, -0.15), "el": (0.4, -0.7, 0.0),
            "wr": (-0.4, 0.1, -0.2)},
    # TRUE end: anchor-relative tip match, span-2 refinement
    # (score 0.097; settle separates end from start).
    "true": {"sh": (0.0, -1.2, 0.0), "el": (0.5, -0.5, 0.0),
             "wr": (0.3, 0.1, 0.0)},
    # TRUST end: anchor-relative tip match, span-2 refinement
    # (score 0.047; dropped hold, left mirrors right).
    "trust": {"hand": "s", "sh": (-0.1, -0.5, -0.9),
              "el": (-1.2, -0.5, 0.0), "wr": (-0.3, 0.3, -0.4),
              "lhand": "s", "lsh": (-0.1, -0.5, -0.9),
              "lel": (-1.2, -0.5, 0.0), "lwr": (-0.3, 0.3, -0.4)},
    # STORE-V2 end: anchor-relative tip match, span-2 refinement
    # (score 0.083; forward pivot hold, direction exact).
    # left mirrors right (symmetric citation, same as fiona).
    "store-v2": {"hand": "O", "sh": (0.20, -0.30, -0.90),
                 "el": (-1.00, -0.50, 0.00), "wr": (0.70, 0.10, 0.60),
                 "lhand": "O", "lsh": (0.20, -0.30, -0.90),
                 "lel": (-1.00, -0.50, 0.00), "lwr": (0.70, 0.10, 0.60)},
    # AUTHORIZE end: anchor-relative tip match, span-2 refinement
    # (score 0.087 tie broken toward the citation: sh/el at fiona
    # mirror, wrx 0.6; front hold + settle, direction exact).
    "authorize": {"hand": "k", "sh": (0.20, -0.30, -0.90),
                  "el": (-0.80, -0.50, 0.00),
                  "wr": (0.60, 0.10, 0.30)},
    # PACKAGE end: anchor-relative tip match, span-4 refinement
    # (score 0.080; hands layered a step upward; same basin as the
    # start winner with matching travel). left mirrors right
    # (symmetric citation, same as fiona).
    "package": {"hand": "C", "sh": (0.30, -0.30, -0.90),
                "el": (-0.10, -0.50, 0.00),
                "wr": (-0.40, 0.10, 0.30),
                "lhand": "C", "lsh": (0.30, -0.30, -0.90),
                "lel": (-0.10, -0.50, 0.00),
                "lwr": (-0.40, 0.10, 0.30)},
    # ABLE end: anchor-relative tip match, span-2 refinement
    # (score 0.047; bilateral S drop settle; no edge-hug).
    # left mirrors right (symmetric citation, same as fiona).
    "able": {"hand": "s", "sh": (-0.10, -0.50, -0.90),
             "el": (-1.20, -0.50, 0.00),
             "wr": (-0.30, 0.30, -0.40),
             "lhand": "s", "lsh": (-0.10, -0.50, -0.90),
             "lel": (-1.20, -0.50, 0.00),
             "lwr": (-0.30, 0.30, -0.40)},
    # SERVICE end: anchor-relative tip match, span-2 refinement
    # (score 0.054 at the fiona mirror: small opposed settle;
    # no edge-hug, mirror stands).
    "service": {"hand": "a", "sh": (0.00, -0.15, -0.90),
                "el": (-0.90, -0.50, 0.00),
                "wr": (-0.30, 0.20, -0.20),
                "lhand": "b", "lsh": (0.15, -0.15, -0.90),
                "lel": (-1.00, -0.50, 0.00),
                "lwr": (-0.50, 0.30, -0.40)},
    # Batch-14 SCALE end: anchor-relative tip match, span-3 refinement
    # (score 0.049; alternation swapped R down / L up; span-2 hugged
    # the elbow edge). left keeps the fiona citation values,
    # asymmetric by design.
    "scale": {"hand": "b", "sh": (0.30, -0.20, -0.90),
              "el": (-0.70, -0.50, 0.00),
              "wr": (-0.40, 0.10, 2.00),
              "lhand": "b", "lsh": (0.10, -0.60, -0.90),
              "lel": (-0.80, -0.50, 0.00),
              "lwr": (-1.40, 0.10, -1.40)},
    # SMALL end: anchor-relative tip match, span-2 refinement
    # (score 0.061; brought together; no edge-hug).
    # left mirrors right (symmetric citation, same as fiona).
    "small": {"hand": "b", "sh": (0.30, -0.30, -0.90),
              "el": (-0.70, -0.50, 0.00),
              "wr": (-0.10, 0.10, 0.00),
              "lhand": "b", "lsh": (0.30, -0.30, -0.90),
              "lel": (-0.70, -0.50, 0.00),
              "lwr": (-0.10, 0.10, 0.00)},
    # OBSERVE end: anchor-relative tip match, span-2 refinement
    # (score 0.121; swung forward; span-3 scored worse so the span-2
    # winner stands; V-at-eyes read verified at eye-verify).
    "observe": {"hand": "V", "sh": (0.00, -0.70, 0.00),
                "el": (-0.20, -0.30, 0.00),
                "wr": (0.30, 0.00, 0.00)},
    # DEPEND end: anchor-relative tip match, span-2 refinement
    # (score 0.063; index tips touching; span-3 scored worse so the
    # span-2 winner stands). left mirrors right (symmetric citation,
    # same as fiona).
    "depend": {"hand": "n1", "sh": (0.30, -0.30, -0.90),
               "el": (-0.90, -0.50, 0.00),
               "wr": (0.40, 0.10, 0.00),
               "lhand": "n1", "lsh": (0.30, -0.30, -0.90),
               "lel": (-0.90, -0.50, 0.00),
               "lwr": (0.40, 0.10, 0.00)},
    # GOODBYE end: anchor-relative tip match, span-2 refinement
    # (score 0.057 same-basin pick; raw winner 0.051 hugged elbow
    # and wrist edges, span-3 worse at 0.053. shoulder-Z -0.45 =
    # waved across, same basin as start).
    "goodbye": {"sh": (0.10, -0.70, -0.45),
                "el": (0.10, -1.50, 0.00),
                "wr": (0.70, 0.10, 0.60)},
    # PLEASE end: anchor-relative tip match, span-3 pick (score
    # 0.049 interior; raw span-2 winner 0.035 hugged the wrist-Z
    # edge and collapsed the circle-phase travel. wrist-Z
    # -0.45 -> -0.1 = the citation circle phases, same basin).
    "please": {"sh": (0.55, -0.30, -1.00),
               "el": (-1.90, -1.00, -0.10),
               "wr": (1.40, 0.00, -0.10)},
    # SORRY end: anchor-relative tip match, span-2 refinement
    # (score 0.050 same-basin pick; raw winner 0.042 hugged the
    # wrist-Z edge and span-3 confirmed the interior circle-phase
    # hold at 0.048. wrist-Z -0.45 -> -0.1, same basin as start)
    # plus the start's +0.6 wrist-Y roll so the end fist reads
    # compact too (same travel, same basin).
    "sorry": {"sh": (0.60, -0.30, -1.00),
              "el": (-2.10, -1.00, -0.10),
              "wr": (1.90, 0.60, -0.10)},
    # WELCOME end: anchor-relative tip match, span-2 refinement
    # (score 0.056 interior pick; raw winner 0.053 hugged elbow
    # and wrist edges, span-3 worse at 0.074. six-row flexion
    # hold = up-and-out end state).
    "welcome": {"sh": (-0.20, -0.70, 0.00),
                "el": (0.50, -1.50, 0.00),
                "wr": (0.30, 0.10, 0.20)},
    # Wave-10 ends (span-2 winners, same-basin as starts).
    # HELP end (0.058 interior); asymmetric left verbatim.
    "help": {"sh": (-0.1, -0.45, -0.9),
             "el": (-1.1, -0.5, 0.0), "wr": (-0.1, 0.2, -0.2),
             "lhand": "bl", "lsh": (0.15, -0.45, -0.9),
             "lel": (-0.8, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # FINISH end (0.061); symmetric twist to palms-forward.
    "finish": {"sh": (-0.1, -0.3, -0.9),
               "el": (-1.4, -0.5, 0.0), "wr": (0.4, 0.1, -0.2),
               "lhand": "n5", "lsh": (-0.1, -0.3, -0.9),
               "lel": (-1.4, -0.5, 0.0), "lwr": (0.4, 0.1, -0.2)},
    # REPEAT end (0.051 interior); asymmetric left verbatim.
    "repeat": {"sh": (-0.1, -0.3, -0.9),
               "el": (-1.2, -0.5, 0.0), "wr": (-0.5, 0.1, -0.4),
               "lhand": "b", "lsh": (0.15, -0.3, -0.9),
               "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.6)},
    # FALSE end (0.059) on the chin-anchor restage.
    "false": {"sh": (0.9, -0.3, -1.0),
              "el": (-1.7, -1.4, -0.1), "wr": (0.3, 0.1, -0.3)},
    # Wave-11 ends (span-2 winners, same-basin as starts).
    # YOUR-TURN end (0.064).
    "your-turn": {"sh": (-0.2, -0.5, -0.9),
                  "el": (-1.1, -0.5, 0.0), "wr": (0.1, 0.2, -0.5)},
    # MY-TURN end (0.045, tie broken interior).
    "my-turn": {"sh": (0.3, -0.2, -1.0),
                "el": (-1.7, -0.5, 0.0), "wr": (0.3, 0.1, -0.3)},
    # HAPPY end (0.040).
    "happy": {"sh": (0.1, -0.3, -0.9),
              "el": (-1.6, -0.5, 0.0), "wr": (-0.5, 0.3, -1.0),
              "lhand": "b", "lsh": (0.1, -0.3, -0.9),
              "lel": (-1.6, -0.5, 0.0), "lwr": (-0.5, 0.3, -1.0)},
    # UNDERSTAND end: re-swept on the restage (0.074);
    # #125 elbow-out restage + missing hand n1 (citation parity).
    "understand": {"hand": "n1", "sh": (0.7, -0.6, -1.3),
                   "el": (-1.9, -1.4, -0.1), "wr": (0.1, 0.1, -0.7)},
    # Wave-12 WHAT jay end: span-2 winner 0.066, same basin as
    # starts, matching forward-out travel. Eye-verified.
    "what": {"sh": (-0.1, -0.45, -0.9),
             "el": (-1.0, -0.5, 0.0), "wr": (-0.5, 0.3, -0.4),
             "lhand": "n5", "lsh": (-0.1, -0.45, -0.9),
             "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    # Wave-12 FUN jay end: bilateral p1, tips converge center-front
    # (mirror span-2 0.057, 18mm residual is the adduction anatomy
    # limit — tighter crosses tips, rejected). Eye-verified.
    "fun": {"hand": "p1", "sh": (0.3, -0.4, -0.9),
            "el": (-1.4, -0.5, 0.0), "wr": (-0.1, 0.1, -0.8),
            "lhand": "p1", "lsh": (0.3, -0.4, -0.9),
            "lel": (-1.4, -0.5, 0.0), "lwr": (-0.1, 0.1, -0.8)},
    # Wave-12 SAD jay end: span-3 winner 0.050, wr adjusted
    # (-0.2,0.1,-1.6) after the offset lane proved REAL
    # interpenetration in the exact mirror (segment midline
    # crossing at t=0.12). Adjusted: no midline crossing (min
    # clearance 23.8mm), two-hand read with center notch in
    # frontal + 3/4. Eye-verified.
    "sad": {"sh": (1.15, -0.7, -0.6),
            "el": (-2.6, -0.9, 0.0), "wr": (-0.2, 0.1, -1.6),
            "lhand": "b", "lsh": (1.15, -0.7, -0.6),
            "lel": (-2.6, -0.9, 0.0), "lwr": (-0.2, 0.1, -1.6)},
    # Wave-12 WONDERFUL jay end: span-2 winner 0.033 (span-3 tie
    # 0.033 but farther from citation). Bilateral mirror.
    # Wr canonicalized (see SIGNS comment): same pose, gate-stable.
    "wonderful": {"sh": (0.0, -1.2, -1.35),
                  "el": (-0.4, -0.5, 0.0), "wr": (0.9416, -2.2416, 0.5416),
                  "lhand": "n5", "lsh": (0.0, -1.2, -1.35),
                  "lel": (-0.4, -0.5, 0.0), "lwr": (0.9416, -2.2416, 0.5416)},
    # Wave-13 jay ends = fiona winners verbatim (mirrored).
    "learn": {"hand": "pinchO", "sh": (1.5, -0.9, -1.4),
              "el": (-1.8, -1.0, -0.1), "wr": (-0.3, 0.3, -0.8),
              "lhand": "b", "lsh": (0.15, -0.3, -0.9),
              "lel": (-1.0, -0.5, 0.0), "lwr": (-0.5, 0.3, -0.4)},
    "work": {"hand": "s", "sh": (0.6, 0.1, -0.9),
             "el": (-1.8, -0.5, 0.0), "wr": (0.2, 0.1, -0.9),
             "lhand": "s", "lsh": (0.45, -0.1, -0.9),
             "lel": (-1.2, -0.5, 0.0), "lwr": (0.2, 0.1, -0.1)},
    "that": {"hand": "p1", "sh": (1.4, -0.2, -0.9),
             "el": (-1.2, -0.5, 0.0), "wr": (0.9, 0.1, 2.4),
             "lhand": "b", "lsh": (0.6, 0.1, -0.9),
             "lel": (-1.4, -0.5, 0.0), "lwr": (0.3, 0.3, 0.4)},
    "slow": {"hand": "b", "sh": (0.85, 0.05, -1.2),
             "el": (-2.5, -0.4, 0.0), "wr": (-0.2, -0.1, -3.0),
             "lhand": "b", "lsh": (1.15, -0.4, -0.5),
             "lel": (-0.3, -0.8, 0.0), "lwr": (0.1, 0.3, -0.4)},
}


def shot_sign_end(name, out, focus="torso"):
    starts, ends = tables_for_host()
    sign = ends[name]
    hand = _load_handshapes()[sign.get("hand", starts[name]["hand"])]
    left = None
    if "lhand" in sign:
        left = (_load_handshapes()[sign["lhand"]],
                (sign["lsh"], sign["lel"], sign["lwr"]))
    return shot_signing_torso(
        out, hand, arm=(sign["sh"], sign["el"], sign["wr"]), left=left,
        focus=focus)


def shot_sign_move(name, out):
    """Sign movement clip: THANK-YOU start -> forward-down arc
    -> end hold, 48f @ 24fps (~2s). Keys the citation start arm
    (SIGNS), the end arm (SIGNS_END), and a slight head nod;
    fingers stay in the citation handshape throughout (the end
    frame keeps the flat hand). Bezier interpolation; renders
    every frame to out/ for the mp4 encode:
    ffmpeg -framerate 24 -pattern_type glob -i 'frame_*.png'
    -c:v libx264 -pix_fmt yuv420p <name>.mp4
    """
    import bpy
    rig = load_host(P["host_glb"])
    hand = _load_handshapes()[SIGNS[name]["hand"]]
    specs = (hand_specs("l", RELAXED_HAND_L) + hand_specs("r", hand)
             + [("char:def_l_shoulder", NONDOM_SHOULDER),
                ("char:def_l_elbow", NONDOM_ELBOW)]
             + STANCE_LEGS)
    pose_bones(rig, specs)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    start = SIGNS[name]
    end = SIGNS_END[name]
    keys = [(1, start, HEAD_NECK[1]),
            (12, start, HEAD_NECK[1]),
            (36, end, (0.16, 0.0, 0.10)),
            (48, end, (0.16, 0.0, 0.10))]
    for frame, pose, neck in keys:
        for key, bname in (("sh", "char:def_r_shoulder"),
                           ("el", "char:def_r_elbow"),
                           ("wr", "char:def_r_wrist")):
            pb = rig.pose.bones.get(bname)
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = pose[key]
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        pb = rig.pose.bones.get("char:def_c_neckB")
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = neck
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    bpy.ops.object.mode_set(mode="OBJECT")
    if rig.animation_data and rig.animation_data.action:
        for fc in _all_fcurves(rig.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 48
    try:
        scene.render.fps = 24
    except Exception:
        pass
    # Frame the whole movement: chin start to chest end.
    aim_target = (-0.09, -0.14, 1.42)
    aim_camera(aim_target, (0.3, -2.1, 0.4), P["lens_body"])
    three_point_lights(aim_target)
    os.makedirs(out, exist_ok=True)
    count = 0
    for frame in range(1, 49):
        scene.frame_set(frame)
        render_still(os.path.join(out, "frame_%04d.png" % frame),
                     P["body_res"])
        count += 1
    scene.frame_set(1)
    print("RENDER_OK %s frames=%d" % (out, count))


def _torso_shots():
    """Per-shape in-situ torso renders (tab witness per chereme)."""
    hands = dict(_load_handshapes())
    hands.update(NUMBERS)
    out = {}
    for key, angles in hands.items():
        out["torso-%s" % key] = (
            "spike-host-torso-%s.png" % key,
            lambda o, a=angles: shot_signing_torso(o, a))
    return out


SHOTS = {
    "full-body": ("spike-host-full-body.png", shot_full_body),
    "signing-neutral": ("spike-host-signing-neutral.png",
                        shot_signing_neutral),
    "signing-torso": ("spike-host-signing-torso.png",
                      lambda out: shot_signing_torso(out)),
    "sign-hello": ("spike-sign-hello.png",
                   lambda out: shot_sign("hello", out)),
    "sign-box": ("spike-sign-box.png",
                  (lambda out: shot_sign("box", out))),
    "sign-box-end": ("spike-sign-box-end.png",
                  (lambda out: shot_sign_end("box", out))),
    "sign-zero": ("spike-sign-zero.png",
                  (lambda out: shot_sign("zero", out))),
    "sign-zero-end": ("spike-sign-zero-end.png",
                  (lambda out: shot_sign_end("zero", out))),
    "sign-thank-you": ("spike-sign-thank-you.png",
                       lambda out: shot_sign("thank-you", out)),
    "sign-thank-you-end": ("spike-sign-thank-you-end.png",
                           lambda out: shot_sign_end("thank-you", out)),
    "sign-thank-you-move": ("sign-thank-you-move",
                            lambda out: shot_sign_move("thank-you", out)),
    "sign-hello-end": ("spike-sign-hello-end.png",
                       lambda out: shot_sign_end("hello", out)),
    "sign-yes": ("spike-sign-yes.png",
                 lambda out: shot_sign("yes", out)),
    "sign-yes-end": ("spike-sign-yes-end.png",
                     lambda out: shot_sign_end("yes", out)),
    "sign-no": ("spike-sign-no.png",
                lambda out: shot_sign("no", out)),
    "sign-no-end": ("spike-sign-no-end.png",
                    lambda out: shot_sign_end("no", out)),
    "sign-question": ("spike-sign-question.png",
                      lambda out: shot_sign("question", out)),
    "sign-question-end": ("spike-sign-question-end.png",
                          lambda out: shot_sign_end("question", out)),
    "sign-one": ("spike-sign-one.png",
                 lambda out: shot_sign("one", out)),
    "sign-two": ("spike-sign-two.png",
                 lambda out: shot_sign("two", out)),
    "sign-three": ("spike-sign-three.png",
                   lambda out: shot_sign("three", out)),
    "sign-four": ("spike-sign-four.png",
                  lambda out: shot_sign("four", out)),
    "sign-five": ("spike-sign-five.png",
                  lambda out: shot_sign("five", out)),
    "sign-six": ("spike-sign-six.png",
                 lambda out: shot_sign("six", out)),
    "sign-seven": ("spike-sign-seven.png",
                   lambda out: shot_sign("seven", out)),
    "sign-eight": ("spike-sign-eight.png",
                   lambda out: shot_sign("eight", out)),
    "sign-nine": ("spike-sign-nine.png",
                  lambda out: shot_sign("nine", out)),
    "sign-first": ("spike-sign-first.png",
                   lambda out: shot_sign("first", out)),
    "sign-first-end": ("spike-sign-first-end.png",
                       lambda out: shot_sign_end("first", out)),
    "sign-second": ("spike-sign-second.png",
                    lambda out: shot_sign("second", out)),
    "sign-second-end": ("spike-sign-second-end.png",
                        lambda out: shot_sign_end("second", out)),
    "sign-how-many": ("spike-sign-how-many.png",
                      lambda out: shot_sign("how-many", out)),
    "sign-how-many-end": ("spike-sign-how-many-end.png",
                          lambda out: shot_sign_end("how-many", out)),
    "sign-trust": ("spike-sign-trust.png",
                   lambda out: shot_sign("trust", out)),
    "sign-trust-end": ("spike-sign-trust-end.png",
                       lambda out: shot_sign_end("trust", out)),
    "sign-store": ("spike-sign-store.png",
                   lambda out: shot_sign("store", out)),
    "sign-store-end": ("spike-sign-store-end.png",
                       lambda out: shot_sign_end("store", out)),
    "sign-package": ("spike-sign-package.png",
                     lambda out: shot_sign("package", out)),
    "sign-package-end": ("spike-sign-package-end.png",
                         lambda out: shot_sign_end("package", out)),
    "sign-car": ("spike-sign-car.png",
                 (lambda out: shot_sign("car", out))),
    "sign-car-end": ("spike-sign-car-end.png",
                     (lambda out: shot_sign_end("car", out))),
    "sign-authorize": ("spike-sign-authorize.png",
                       lambda out: shot_sign("authorize", out)),
    "sign-authorize-end": ("spike-sign-authorize-end.png",
                           lambda out: shot_sign_end("authorize", out)),
    "sign-able": ("spike-sign-able.png",
                   lambda out: shot_sign("able", out)),
    "sign-able-end": ("spike-sign-able-end.png",
                      lambda out: shot_sign_end("able", out)),
    "sign-service": ("spike-sign-service.png",
                     lambda out: shot_sign("service", out)),
    "sign-service-end": ("spike-sign-service-end.png",
                         lambda out: shot_sign_end("service", out)),
    "sign-small": ("spike-sign-small.png",
                   lambda out: shot_sign("small", out)),
    "sign-small-end": ("spike-sign-small-end.png",
                       lambda out: shot_sign_end("small", out)),
    "sign-observe": ("spike-sign-observe.png",
                     lambda out: shot_sign("observe", out)),
    "sign-observe-end": ("spike-sign-observe-end.png",
                         lambda out: shot_sign_end("observe", out)),
    "sign-depend": ("spike-sign-depend.png",
                    lambda out: shot_sign("depend", out)),
    "sign-depend-end": ("spike-sign-depend-end.png",
                        lambda out: shot_sign_end("depend", out)),
    "sign-name": ("spike-sign-name.png",
                  (lambda out: shot_sign("name", out))),
    "sign-name-end": ("spike-sign-name-end.png",
                      (lambda out: shot_sign_end("name", out))),
    "sign-scale": ("spike-sign-scale.png",
                   lambda out: shot_sign("scale", out)),
    "sign-scale-end": ("spike-sign-scale-end.png",
                       lambda out: shot_sign_end("scale", out)),
    "sign-fire": ("spike-sign-fire.png",
                  (lambda out: shot_sign("fire", out))),
    "sign-fire-end": ("spike-sign-fire-end.png",
                      (lambda out: shot_sign_end("fire", out))),
    "sign-wall": ("spike-sign-wall.png",
                  (lambda out: shot_sign("wall", out))),
    "sign-wall-end": ("spike-sign-wall-end.png",
                      (lambda out: shot_sign_end("wall", out))),
    "sign-side": ("spike-sign-side.png",
                  (lambda out: shot_sign("side", out))),
    "sign-side-end": ("spike-sign-side-end.png",
                      (lambda out: shot_sign_end("side", out))),
    "sign-space": ("spike-sign-space.png",
                  (lambda out: shot_sign("space", out))),
    "sign-space-end": ("spike-sign-space-end.png",
                      (lambda out: shot_sign_end("space", out))),
    "sign-load": ("spike-sign-load.png",
                  (lambda out: shot_sign("load", out))),
    "sign-load-end": ("spike-sign-load-end.png",
                      (lambda out: shot_sign_end("load", out))),
    "sign-balance": ("spike-sign-balance.png",
                  (lambda out: shot_sign("balance", out))),
    "sign-balance-end": ("spike-sign-balance-end.png",
                      (lambda out: shot_sign_end("balance", out))),
    "sign-together": ("spike-sign-together.png",
                  (lambda out: shot_sign("together", out))),
    "sign-together-end": ("spike-sign-together-end.png",
                      (lambda out: shot_sign_end("together", out))),
    "sign-self": ("spike-sign-self.png",
                  (lambda out: shot_sign("self", out))),
    "sign-self-end": ("spike-sign-self-end.png",
                      (lambda out: shot_sign_end("self", out))),
    "sign-pipe": ("spike-sign-pipe.png",
                  (lambda out: shot_sign("pipe", out))),
    "sign-pipe-end": ("spike-sign-pipe-end.png",
                      (lambda out: shot_sign_end("pipe", out))),
    "sign-line": ("spike-sign-line.png",
                  (lambda out: shot_sign("line", out))),
    "sign-line-end": ("spike-sign-line-end.png",
                      (lambda out: shot_sign_end("line", out))),
    "sign-fs-8": ("spike-sign-fs-8.png",
                  (lambda out: shot_sign("fs-8", out))),
    "sign-fs-a": ("spike-sign-fs-a.png",
                  lambda out: shot_sign("fs-a", out)),
    "sign-fs-v": ("spike-sign-fs-v.png",
                  lambda out: shot_sign("fs-v", out)),
    "sign-fs-b": ("spike-sign-fs-b.png",
                  (lambda out: shot_sign("fs-b", out))),
    "sign-fs-c": ("spike-sign-fs-c.png",
                  (lambda out: shot_sign("fs-c", out))),
    "sign-fs-d": ("spike-sign-fs-d.png",
                  (lambda out: shot_sign("fs-d", out))),
    "sign-fs-e": ("spike-sign-fs-e.png",
                  (lambda out: shot_sign("fs-e", out))),
    "sign-fs-f": ("spike-sign-fs-f.png",
                  (lambda out: shot_sign("fs-f", out))),
    "sign-fs-g": ("spike-sign-fs-g.png",
                  (lambda out: shot_sign("fs-g", out))),
    "sign-fs-h": ("spike-sign-fs-h.png",
                  (lambda out: shot_sign("fs-h", out))),
    "sign-fs-i": ("spike-sign-fs-i.png",
                  (lambda out: shot_sign("fs-i", out))),
    "sign-fs-j": ("spike-sign-fs-j.png",
                  (lambda out: shot_sign("fs-j", out))),
    "sign-fs-k": ("spike-sign-fs-k.png",
                  (lambda out: shot_sign("fs-k", out))),
    "sign-fs-l": ("spike-sign-fs-l.png",
                  (lambda out: shot_sign("fs-l", out))),
    "sign-fs-m": ("spike-sign-fs-m.png",
                  (lambda out: shot_sign("fs-m", out))),
    "sign-fs-n": ("spike-sign-fs-n.png",
                  (lambda out: shot_sign("fs-n", out))),
    "sign-fs-o": ("spike-sign-fs-o.png",
                  (lambda out: shot_sign("fs-o", out))),
    "sign-fs-p": ("spike-sign-fs-p.png",
                  (lambda out: shot_sign("fs-p", out))),
    "sign-fs-q": ("spike-sign-fs-q.png",
                  (lambda out: shot_sign("fs-q", out))),
    "sign-fs-r": ("spike-sign-fs-r.png",
                  (lambda out: shot_sign("fs-r", out))),
    "sign-fs-s": ("spike-sign-fs-s.png",
                  (lambda out: shot_sign("fs-s", out))),
    "sign-fs-t": ("spike-sign-fs-t.png",
                  (lambda out: shot_sign("fs-t", out))),
    "sign-fs-u": ("spike-sign-fs-u.png",
                  (lambda out: shot_sign("fs-u", out))),
    "sign-fs-w": ("spike-sign-fs-w.png",
                  (lambda out: shot_sign("fs-w", out))),
    "sign-fs-x": ("spike-sign-fs-x.png",
                  (lambda out: shot_sign("fs-x", out))),
    "sign-fs-y": ("spike-sign-fs-y.png",
                  (lambda out: shot_sign("fs-y", out))),
    "sign-fs-z": ("spike-sign-fs-z.png",
                  (lambda out: shot_sign("fs-z", out))),
    "sign-me": ("spike-sign-me.png", lambda out: shot_sign("me", out)),
    "sign-me-end": ("spike-sign-me-end.png",
                    lambda out: shot_sign_end("me", out)),
    "sign-you": ("spike-sign-you.png",
                 lambda out: shot_sign("you", out)),
    "sign-you-end": ("spike-sign-you-end.png",
                     lambda out: shot_sign_end("you", out)),
    "sign-this": ("spike-sign-this.png",
                  lambda out: shot_sign("this", out)),
    "sign-this-end": ("spike-sign-this-end.png",
                      lambda out: shot_sign_end("this", out)),
    "sign-where": ("spike-sign-where.png",
                   lambda out: shot_sign("where", out)),
    "sign-where-end": ("spike-sign-where-end.png",
                       lambda out: shot_sign_end("where", out)),
    "sign-who": ("spike-sign-who.png",
                 lambda out: shot_sign("who", out)),
    "sign-who-end": ("spike-sign-who-end.png",
                     lambda out: shot_sign_end("who", out)),
    "sign-true": ("spike-sign-true.png",
                  lambda out: shot_sign("true", out)),
    "sign-true-end": ("spike-sign-true-end.png",
                      lambda out: shot_sign_end("true", out)),
    # Batch-7 v2 stills (staged above, stills in docs/assets/v2bake/).
    "sign-secure": ("spike-sign-secure.png",
                    lambda out: shot_sign("secure", out)),
    "sign-secure-end": ("spike-sign-secure-end.png",
                        lambda out: shot_sign_end("secure", out)),
    "sign-build": ("spike-sign-build.png",
                   lambda out: shot_sign("build", out)),
    "sign-build-end": ("spike-sign-build-end.png",
                       lambda out: shot_sign_end("build", out)),
    "sign-store-v2": ("spike-sign-store-v2.png",
                      lambda out: shot_sign("store-v2", out)),
    "sign-store-v2-end": ("spike-sign-store-v2-end.png",
                          lambda out: shot_sign_end("store-v2", out)),
    "sign-connect": ("spike-sign-connect.png",
                     lambda out: shot_sign("connect", out)),
    "sign-connect-end": ("spike-sign-connect-end.png",
                         lambda out: shot_sign_end("connect", out)),
    "sign-program": ("spike-sign-program.png",
                     lambda out: shot_sign("program", out)),
    "sign-program-end": ("spike-sign-program-end.png",
                         lambda out: shot_sign_end("program", out)),
    "sign-start": ("spike-sign-start.png",
                   lambda out: shot_sign("start", out)),
    "sign-start-end": ("spike-sign-start-end.png",
                       lambda out: shot_sign_end("start", out)),
    "sign-stop": ("spike-sign-stop.png",
                  lambda out: shot_sign("stop", out)),
    "sign-stop-end": ("spike-sign-stop-end.png",
                      lambda out: shot_sign_end("stop", out)),
    "sign-slow": ("spike-sign-slow.png",
                  lambda out: shot_sign("slow", out)),
    "sign-slow-end": ("spike-sign-slow-end.png",
                      lambda out: shot_sign_end("slow", out)),
    "sign-break": ("spike-sign-break.png",
                   lambda out: shot_sign("break", out)),
    "sign-break-end": ("spike-sign-break-end.png",
                       lambda out: shot_sign_end("break", out)),
    "sign-queue": ("spike-sign-queue.png",
                   lambda out: shot_sign("queue", out)),
    "sign-queue-end": ("spike-sign-queue-end.png",
                       lambda out: shot_sign_end("queue", out)),
    "sign-loop": ("spike-sign-loop.png",
                  lambda out: shot_sign("loop", out)),
    "sign-loop-end": ("spike-sign-loop-end.png",
                      lambda out: shot_sign_end("loop", out)),
    "sign-node": ("spike-sign-node.png",
                  lambda out: shot_sign("node", out)),
    "sign-node-end": ("spike-sign-node-end.png",
                      lambda out: shot_sign_end("node", out)),
    "sign-function": ("spike-sign-function.png",
                      lambda out: shot_sign("function", out)),
    "sign-function-end": ("spike-sign-function-end.png",
                          lambda out: shot_sign_end("function", out)),
    "sign-component": ("spike-sign-component.png",
                       lambda out: shot_sign("component", out)),
    "sign-component-end": ("spike-sign-component-end.png",
                           lambda out: shot_sign_end("component", out)),
    "sign-branch": ("spike-sign-branch.png",
                    lambda out: shot_sign("branch", out)),
    "sign-branch-end": ("spike-sign-branch-end.png",
                        lambda out: shot_sign_end("branch", out)),
    "sign-pull": ("spike-sign-pull.png",
                  lambda out: shot_sign("pull", out)),
    "sign-pull-end": ("spike-sign-pull-end.png",
                      lambda out: shot_sign_end("pull", out)),
    "sign-push": ("spike-sign-push.png",
                  lambda out: shot_sign("push", out)),
    "sign-push-end": ("spike-sign-push-end.png",
                      lambda out: shot_sign_end("push", out)),
    "sign-encrypt": ("spike-sign-encrypt.png",
                     lambda out: shot_sign("encrypt", out)),
    "sign-encrypt-end": ("spike-sign-encrypt-end.png",
                         lambda out: shot_sign_end("encrypt", out)),
    "sign-authenticate": ("spike-sign-authenticate.png",
                          lambda out: shot_sign("authenticate", out)),
    "sign-authenticate-end": ("spike-sign-authenticate-end.png",
                              lambda out: shot_sign_end(
                                  "authenticate", out)),
    "sign-dependency": ("spike-sign-dependency.png",
                        lambda out: shot_sign("dependency", out)),
    "sign-dependency-end": ("spike-sign-dependency-end.png",
                            lambda out: shot_sign_end("dependency", out)),
    "sign-orchestrate": ("spike-sign-orchestrate.png",
                         lambda out: shot_sign("orchestrate", out)),
    "sign-orchestrate-end": ("spike-sign-orchestrate-end.png",
                             lambda out: shot_sign_end(
                                 "orchestrate", out)),
    "sign-close": ("spike-sign-close.png",
                   lambda out: shot_sign("close", out)),
    "sign-close-end": ("spike-sign-close-end.png",
                       lambda out: shot_sign_end("close", out)),
    # Batch-16 greetings stills (docs/assets/batch10/).
    "sign-goodbye": ("spike-sign-goodbye.png",
                   lambda out: shot_sign("goodbye", out)),
    "sign-goodbye-end": ("spike-sign-goodbye-end.png",
                       lambda out: shot_sign_end("goodbye", out)),
    "sign-please": ("spike-sign-please.png",
                   lambda out: shot_sign("please", out)),
    "sign-please-end": ("spike-sign-please-end.png",
                       lambda out: shot_sign_end("please", out)),
    "sign-sorry": ("spike-sign-sorry.png",
                   lambda out: shot_sign("sorry", out)),
    "sign-sorry-end": ("spike-sign-sorry-end.png",
                       lambda out: shot_sign_end("sorry", out)),
    "sign-welcome": ("spike-sign-welcome.png",
                   lambda out: shot_sign("welcome", out)),
    "sign-welcome-end": ("spike-sign-welcome-end.png",
                       lambda out: shot_sign_end("welcome", out)),
    # Wave-10 (HELP/FINISH/REPEAT/FALSE, fiona + jay keyframes).
    "sign-help": ("spike-sign-help.png",
                lambda out: shot_sign("help", out)),
    "sign-help-end": ("spike-sign-help-end.png",
                    lambda out: shot_sign_end("help", out)),
    "sign-finish": ("spike-sign-finish.png",
                  lambda out: shot_sign("finish", out)),
    "sign-finish-end": ("spike-sign-finish-end.png",
                      lambda out: shot_sign_end("finish", out)),
    "sign-repeat": ("spike-sign-repeat.png",
                  lambda out: shot_sign("repeat", out)),
    "sign-repeat-end": ("spike-sign-repeat-end.png",
                      lambda out: shot_sign_end("repeat", out)),
    "sign-false": ("spike-sign-false.png",
                 lambda out: shot_sign("false", out)),
    "sign-false-end": ("spike-sign-false-end.png",
                     lambda out: shot_sign_end("false", out)),
    # Wave-11 (YOUR-TURN/MY-TURN/HAPPY/UNDERSTAND).
    "sign-your-turn": ("spike-sign-your-turn.png",
                     lambda out: shot_sign("your-turn", out)),
    "sign-your-turn-end": ("spike-sign-your-turn-end.png",
                         lambda out: shot_sign_end("your-turn", out)),
    "sign-my-turn": ("spike-sign-my-turn.png",
                   lambda out: shot_sign("my-turn", out)),
    "sign-my-turn-end": ("spike-sign-my-turn-end.png",
                       lambda out: shot_sign_end("my-turn", out)),
    "sign-happy": ("spike-sign-happy.png",
                 lambda out: shot_sign("happy", out)),
    "sign-happy-end": ("spike-sign-happy-end.png",
                     lambda out: shot_sign_end("happy", out)),
    "sign-understand": ("spike-sign-understand.png",
                      lambda out: shot_sign("understand", out)),
    "sign-understand-end": ("spike-sign-understand-end.png",
                          lambda out: shot_sign_end("understand", out)),
    # Wave-12 (WHAT/FUN/SAD/WONDERFUL). SWEEP PENDING.
    "sign-what": ("spike-sign-what.png",
                  lambda out: shot_sign("what", out)),
    "sign-what-end": ("spike-sign-what-end.png",
                      lambda out: shot_sign_end("what", out)),
    "sign-fun": ("spike-sign-fun.png",
                 lambda out: shot_sign("fun", out)),
    "sign-fun-end": ("spike-sign-fun-end.png",
                     lambda out: shot_sign_end("fun", out)),
    "sign-sad": ("spike-sign-sad.png",
                 lambda out: shot_sign("sad", out)),
    "sign-sad-end": ("spike-sign-sad-end.png",
                     lambda out: shot_sign_end("sad", out)),
    "sign-wonderful": ("spike-sign-wonderful.png",
                       lambda out: shot_sign("wonderful", out)),
    "sign-wonderful-end": ("spike-sign-wonderful-end.png",
                           lambda out: shot_sign_end("wonderful", out)),
    # Wave-13 (LEARN/WORK/THAT/SLOW). SWEEP PENDING.
    "sign-learn": ("spike-sign-learn.png",
                   lambda out: shot_sign("learn", out)),
    "sign-learn-end": ("spike-sign-learn-end.png",
                       lambda out: shot_sign_end("learn", out)),
    "sign-work": ("spike-sign-work.png",
                  lambda out: shot_sign("work", out)),
    "sign-work-end": ("spike-sign-work-end.png",
                      lambda out: shot_sign_end("work", out)),
    "sign-that": ("spike-sign-that.png",
                  lambda out: shot_sign("that", out)),
    "sign-that-end": ("spike-sign-that-end.png",
                      lambda out: shot_sign_end("that", out)),
    "sign-slow": ("spike-sign-slow.png",
                  lambda out: shot_sign("slow", out)),
    "sign-slow-end": ("spike-sign-slow-end.png",
                      lambda out: shot_sign_end("slow", out)),
    "face-neutral": ("spike-host-face-neutral.png",
                     lambda out: shot_face_neutral(out)),
    "posture-transition": ("posture-transition",
                           shot_posture_transition),
    "number-2": ("spike-hand-number-2.png", lambda out: shot_number("n2", out)),
    "number-3": ("spike-hand-number-3.png", lambda out: shot_number("n3", out)),
    "number-4": ("spike-hand-number-4.png", lambda out: shot_number("n4", out)),
    "number-6": ("spike-hand-number-6.png", lambda out: shot_number("n6", out)),
    "number-6-prof": ("spike-hand-number-6-prof.png",
                      lambda out: shot_number("n6", out, profile=True)),
    "number-7": ("spike-hand-number-7.png", lambda out: shot_number("n7", out)),
    "number-7-prof": ("spike-hand-number-7-prof.png",
                      lambda out: shot_number("n7", out, profile=True)),
    "number-8": ("spike-hand-number-8.png", lambda out: shot_number("n8", out)),
    "number-8-prof": ("spike-hand-number-8-prof.png",
                      lambda out: shot_number("n8", out, profile=True)),
    "number-9": ("spike-hand-number-9.png", lambda out: shot_number("n9", out)),
    "number-2-prof": ("spike-hand-number-2-prof.png",
                      lambda out: shot_number("n2", out, profile=True)),
    "number-3-prof": ("spike-hand-number-3-prof.png",
                      lambda out: shot_number("n3", out, profile=True)),
    "number-4-prof": ("spike-hand-number-4-prof.png",
                      lambda out: shot_number("n4", out, profile=True)),
}
SHOTS.update(_torso_shots())


def main(argv):
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("--out-dir", required=True)
    arg_parser.add_argument("--shot", default=",".join(
        ["full-body", "signing-torso", "number-2", "number-3", "number-4",
         "number-2-prof", "number-3-prof", "number-4-prof"]))
    arg_parser.add_argument("--chereme", default=None,
                            choices=sorted(CHEREMES))
    args = arg_parser.parse_args(argv)
    if args.chereme is not None:
        os.environ["CHEREME"] = args.chereme
    os.makedirs(args.out_dir, exist_ok=True)
    for shot_name in args.shot.split(","):
        shot_name = shot_name.strip()
        fname, fn = SHOTS[shot_name]
        fn(os.path.join(args.out_dir, fname))
    print("DONE shots=%s" % args.shot)
    sys.exit(0)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
