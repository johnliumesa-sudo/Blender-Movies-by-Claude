# Trailer group A (T01-T06), temp-tr-a — WIP notes

Files: `perf_a.py` (all act_/fx_ hooks for T01-T06); `shots.py` changes only the PERF entries for T01-T06 to `perf_a`.

## Done
- T04: Jack's right index fingertip follows a solved path (IK arm + damped-track hand, solved per frame).
  Hand comes in, hovers with a tremble and a doubtful pull-back, lifts a little, then presses. The button cap travels 30 mm (about 40% of its height) and rebounds slightly. Glow and light flare after contact. The console screen is dimmed for the insert.
- T03: fear → temptation → decision on the face track. Eye darts screen/button/screen, scripted blinks, a swallow, a lean-in, a head tilt, the brow set, a breath in the final hold.
- T02: Jack taps three keys with IK (left hand, on the camera side). Emma is restaged off the camera-to-Jack line. William's shoulder check has an anticipation dip.
- T05/T06: recoils are staggered and of different kinds (shield, step back, arm across the face). The pull resists first, then drags; starts at 1.3 / 1.55 / 1.85 s.
- Portal: pure emission with a slowly turning blue/cyan swirl, capped strength, so it no longer reads white.
- EEVEE: real lights for the console screen, button, monitors, keypad LED, moon key, ring/portal face spot, ring rim and kid rim. All are parented to the set root, so they only show in that set's shots.
- All fx hooks set `render.motion_blur_position = "START"`.

## Critic (one pass + one re-check, Cycles strips)
First pass: T01 6, T02 4, T03 7, T04 4, T05 6, T06 5. Re-check: T01 7, T02 5, T03 7, T04 6, T05 7, T06 6. None pass.

## Final pass (after Nightshade's notes; cameras for T01-T06 may change, same frame ranges)
- T04: the hand is locked to one pointing pose (copy rotation of its pose at 1.2 s, roll locked). The fist curls toward the palm. The index stays extended through the press. The hand enters earlier.
- T03: blinks are full and two-sided (the wide-eyed shape gives way during a blink). Stronger temptation: one brow up, a lip press, the chin dips and holds on the button. Camera moved left about 0.33 m with an 80 mm end, so the clock clears his hair and his chin stays in frame.
- T06: a dragged pull: the bodies tip toward the portal. Hair and accessories stream toward it with lag and flutter (a Warp modifier on the hair meshes, keyed to this shot only). Hands go out wide. The foreground button is dimmed for this shot.
- T02: William has a weight shift, his arms are in, and he has a cool rim spot. T01: the camera pushes closer past the board and the kids are spread. T05: lens 22 mm.
- Final critic (one pass on these strips): T01 7, T02 6, T03 8 (composition 1), T04 5, T05 6, T06 5. None pass.
  The T04 "camera jump" it reported is not real: the button holds the same frame position in every tile, and the camera keys did not change. After the critic I made the hand enter earlier, stopped Emma's shield hand short of her face (T05), and reduced the forward drag (T06), so nobody reaches the console.

## Second round (Nightshade's notes after the final pass)
- T04: the button cap is now driven from the solved finger skin, not from the planned path. Each frame after 1.3 s, the lowest
  skin vertex over the cap footprint (3.5 cm radius, along the plate normal) is measured and the cap sits 0.5 mm under it, clamped
  to 30 mm of travel. Measured gap over the press and hold (frames 329-345): 0.5 mm every frame, 0 mm past full travel. The glow
  starts when the cap really moves (t = 1.67 s).
- T06: depth and height broken up: Jack forward and centre (largest), Emma lower on the left (ducked, knees bent), William further
  back on the right and standing tallest. William moves from the first frame: a stagger back, a half-raised arm, a chest turn to the
  others, then the pull. Camera longer (46 to 42 mm) and tilted down so the shelves above the heads are mostly out of frame.
- T05: Jack moved off the ignition's centre line (to the right) and the three moved back a little; the camera tilts down slightly
  so the feet stay in frame.
- T02: Emma moved left and back, so Jack has clear space at the keypad. William's check is bigger: he turns from the hips
  (root yaw 0.45), a half step, a dip and a tense arm.
- T03: the push starts 7 cm higher, so the desk edge clears the chin early. The wall clock's spot and self-glow are dimmed for
  this shot only (keys at the shot's edges, constant).

## Open faults (WIP)
- Not re-scored by the critic after this round (see the critic line below if it was run).
- T06: the console still fills the bottom third and the kids sit low behind it; William's head tips back hard late in the pull.
- T05: Jack's shins are still near the bottom edge.
- T04: the hand enters at about frame 298.

## Older notes (first pass)
- T04: from about frame 329 the hand rotates into a palm-like press. Ring and pinky splay during the hover. The aim offset should follow the approach. The arm entry path changes direction at 304-307.
- T02: William stands in a stiff A-pose. The girl still overlaps Jack in some frames. Jack's head is close to the keypad and wall. William's face is dim in EEVEE.
- T03: blinks may read one-sided (check the face rig's blink keys). No clear temptation beat at 258-264 in the strip.
- T06: the pull reads as standing up. Hair and clothes are not pulled (no hair rig control). The left kid's hand meets the console edge.
- T01: the walks are fine but too small to judge.

## For Nightshade (outside my files)
- T01 camera/set: the kids are 1/12 of the frame height and the notice board dominates. The tree crown is cut top-left. Suggest a longer push or a closer path.
- T03 camera: the clock is tangent to Jack's hair, and the end of the push-in crops his chin.
- T05 camera: the recoiling kids touch the frame edges. Suggest a lens about 10% wider.
- T06: the red button in the foreground is the brightest shape over Emma's torso. Suggest darkening or moving the console button for this shot.
- EEVEE check setup: needs `apt-get install libegl1 libegl-mesa0` in a fresh container (libEGL was missing).
