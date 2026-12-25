# Trailer group D (T13-T19, fog and finale) - WIP check notes

Performances: `../perf_d.py` (act_/fx_ per shot); `shots.py` PERF points T13-T19 at it.
Strips here: Cycles 4 spp, every 3rd or 4th frame; `eevee_one_frame_each.jpg` is one EEVEE frame per shot.

## Done
- T13: irregular stutter on DyingLamp and the globe emission (stepped keys), the globe goes grey when dead.
- T14: eyes up first, the body rocks back and twists after, a half step back, a late blink and the breath let go. Fog rim and the lamp's last flicker on her face.
- T15: Dot starts closer, coils (squash, lean back), launches into a hard lean, glances back once mid-run. Fog rim light.
- T16: three different runs (Jack low and driving, Emma bouncy, William upright with a wobble and a look back). Warm front and cool fog rim.
- T17: the eyes stay slits, then snap open with an overshoot. Purple eye lights ride the eyes, brows harden, the warm town key drops to 15 % for this shot.
- T18: run away from the lens, brake, hop-turn on staggered beats, wide stance, lean in. Different breath and rock on each kid, a glance between friends. Fog light on their fronts.
- T19: Dot moved forward to (-0.35, 2.45), 3/4 to the camera. One breath, then an eyes-first look up at the sign. Warm sign key and cool rim.
- EEVEE: real lights for the fog glow (points on FogFront), Fogged eyes, the dying lamp and rims. Motion blur position is START.
- Framing fix: T19 camera target z 1.88 -> 1.45 (Dot was cut by the bottom edge). Its focus moved to Dot.

## Second round (Nightshade's list)
- Cameras changed for T13 (aims higher, 40-42 mm, lamp head clear of the top edge), T14 (low and tilted up a little), T15 (40 mm, lower target, Dot fills more of the frame) and T19 (22 mm, low, 3 m from Dot and 6 m from the sign, so both read). The frame ranges are unchanged.
- T13: 19 fog puffs roll up the post and close over the globe. The stutter is irregular and keyed in steps with twin keys.
- T17: Fogged gets a dark, feathered smoke material override (only in this shot). Wisps cross the face and clear as the eyes open.
- T18: the feet slide with the heels dug in during the brake, and a dust puff comes off each kid.
- T15: dressing in the top-left corner of the end camera is found by projection and hidden for this shot only. Dot gets a warm key that runs with her.

## Critic (frame strips only): FAIL
Pass 1: T13 5, T14 6, T15 4, T16 6, T17 6, T18 6, T19 3.
Re-check: T13 4, T14 4, T15 3, T16 5, T17 4, T18 5, T19 4.
Final pass after the second round: T13 5, T14 6, T15 4, T16 4, T17 5, T18 5, T19 4.

## Round 5: T16 redo
- Run: the sprint cycle from perf_b (planted stance, squash on contact, push-off, both feet off the ground in flight) with a forward lean, a different duty and phase per kid (Emma floats longest, William is heavy and looks back once), and a staggered start (Emma accelerates in).
- Camera (T16 only, same frames): raised from 0.35 to 0.55 m, tilted down, and 24 to 30 mm, so the feet clear the ground band and the kids are bigger.
- Low fog only at the near lower corners, wide of every running line.
- Checked on a 6-frame EEVEE strip (T16_kids_run.jpg: every 4th frame, the last 2 frames not rendered in time). No critic run this round.

## Floor check (trailer/floorcheck.py, T13-T19)
- Before: 118 of 170 samples under the floor. After: 94 of 130, all on town ground ("Cube" up to -0.038 m in T15/T16/T18, "TownIsland" -0.08 m in T19); that is the central gk_sets2 ground fix, so gims are not raised here.
- Planters, kerbs and steps: 0 faults (the T18 planter "Cyl" has 2 samples, both 1 cm above).
- The other hits were my own per-shot props (T15 fog fingers, Dot's shadow disc) that are render-hidden outside their shot but still seen by the ray-cast. They are now hidden in the viewport too.
- Found on the way: the per-shot visibility, the flicker rekey and the T17 warm-light dim all ended one frame late, on the next shot's first frame (a T15 fog finger showed in T16 frame 865). Fixed.

## Fourth round (after trailer-joined)
- T15: a soft contact-shadow disc follows Dot, and low fog fingers creep in at both lower corners to fill the foreground.
- T16: contact-shadow discs under all three. The fog fingers made it worse (they covered navy and the feet; the critic went 5 -> 4), so they are reverted.
- T17: the lids now animate: shut, crack to slits at 0.30-0.40 s, hold, then open at 0.56-0.76 s while the eye lights ramp up. The wisps clear by 0.3 s so the opening is seen, not revealed.
- Fresh critic run (every-2nd-frame strips): T15 5 (no change), T16 4 (worse, so the fingers were reverted), T17 5 (no change). Still FAIL.
  Its notes: T15 ground still takes the bottom half, and the feet hide behind the ground line early. T17 slit hold too short (about 4 frames), the shell reads as glass, debris passes through the eye zone, and the brows float.

## Third round (Nightshade's second list)
- T16 "camera pop" at 880-883: checked frame by frame (camera transform per frame, plus renders of 879-884). The camera is continuous and there is no pop; the critic misread the strip layout.
- T15: the camera now backs away less (36 mm) and Dot starts further off, so she closes from about 4.2 m to 2.2 m.
- T18: a near-locked camera with a slow push. The kids start nearer and run about 1.5 m away, so they shrink about 35 % before the hop-turn.
- T14: the eyes finish before the body starts (about a 6-frame lead). A strong warm flicker from the lamp's last gasp lights her face.
- T13: a warm point light (BulbOnFog) lights the fog and dies with the same stutter. The camera does an off-centre push-in.
- T19: Dot is under the lower left of the sign, the camera is locked (one key), and the green bushes in front are hidden for this shot.
- T17: a semi-transparent outer shell (clear centre, hazy rim), 10 face wisps and 8 rising curls.

Round-3 final pass: T13 5, T14 5, T15 5, T16 5, T17 5, T18 6, T19 5. All fail.
Main remaining notes from it: the flicker doesn't show at every third frame, and fog bits pass through the bulb (T13). The eyes still don't read as up and the face flicker is weak (T14). There is a large empty foreground and no contact shadows (T15, T16). The eyes are revealed rather than opened, and they sit low in frame (T17). The brake reads weakly and the hold is near-frozen (T18). Dot is small and dark next to a same-colour bush, and the low angle reads as tilted (T19).

## Open faults from the round-2 final pass
- T13: the critic sees the bulb hidden by the fog rather than failing, and the flicker does not read at every third frame. The fog is not lit by the bulb. It wants an off-centre framing with a push-in.
- T14: the eyes lead the body by too little (move them about 6 frames earlier). There is no warm flicker on her from the lamp; LampLast is too weak.
- T15: still reads as a jog in place, without enough closing distance. The ground is flat and pink, and the fog wall does not advance.
- T16: the critic reports a camera "pop" at f880-883. It is not yet checked; the camera is the original two-key eased move, so it may be a strip artefact. The kids barely advance.
- T17: the body still reads as solid. It needs a volumetric edge, and the eyes need a two-step open.
- T18: the run-away reads as running in place. Pale "ghost feet" appear in the turn. The hold is a flat line; stagger it in depth.
- T19: the critic wants Dot under the sign's lower left with negative space, and a locked camera. The green bush pulls the eye.
