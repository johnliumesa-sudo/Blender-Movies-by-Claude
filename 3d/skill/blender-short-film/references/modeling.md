# Modelling characters and props in code

Models decide how good the film can look. Build them first, critique them hard, and only then stage shots.

## Choose the technique by what the character is

| Character | Technique |
|---|---|
| A human | `humans/model.build_human(spec)`: topology-first quad cages (below). A new person is a new spec. |
| A character the user already modelled | Append their file, keep their mesh, instance it with new colours and accessories. |
| An animal or creature | The same quad-cage tools (`humans/ht_core.py`) with its own skeleton and weights. |
| A blob, mascot or toy | A subdivided cage or a few metaball-like fused volumes, with squash-and-stretch bones. |
| Props and sets | `sets.py` primitives for blocking; cages or bmesh for anything the camera gets close to. |

Avoid stacking primitives (a ball on a cylinder with stick arms) for anything a viewer looks at: it reads
as low-effort immediately. Avoid fusing signed-distance blobs through a marching-cubes remesh for
characters: the surface is lumpy, the topology is unusable for a face, and weights have to be guessed.

## Topology-first humans (the bundled builder)

`humans/README.md` documents every spec field and face control. The ideas, which carry over to any character:

1. **Author quad cages, not final meshes.** A `Cage` is an all-quad control mesh built from edge loops
   that are lofted, bridged and capped in code. Catmull-Clark subdivision turns it into the render mesh.
   Loops go where a modeller would put them: round the eyes, the mouth, the shoulders, the knees.
2. **Weights are created with the vertices.** You know which loop belongs to which bone when you make
   it, so each cage vertex gets its weights at birth and they ride through subdivision. No automatic
   weights, no heat maps, no stray vertices stuck to the wrong bone.
3. **The face is one welded cage with holes.** Eyes, mouth and ears are holes in a grid, each filled with
   concentric loops (orbit, lid fold, lash line; skin, lip, inner lip, mouth bag). Eyeballs, teeth and a
   tongue sit behind.
4. **Shape keys by rebuilding.** The cage is a pure function of an expression dict, so every shape key is
   the same cage built with one control at 1.0. Topology matches by construction. Blink, look, brows,
   mouth shapes and visemes come from this.
5. **Clothes are separate shells with thickness**, with turned-in lips at hem, cuff and neck so no edge is
   paper-thin, and folds sculpted analytically where cloth bunches (elbow, armpit, knee, above the hem).
6. **Hair is a scalp cap plus layered clumps** laid out in head-surface coordinates; a style is a list of
   "from here to there, this wide, lifting this much". Styles: `spiky, short, ponytail, bun`; add more in
   `ht_hair.py` the same way.
7. **Hands have real fingers** (four finger tubes and a thumb, three bones each); shoes have soles, toe
   caps, laces. These are what close-ups land on.
8. **One spec, two budgets.** `detail="hero"` for principals, `"extra"` for background characters
   (roughly a third of the triangles). A crowd of heroes will not build in reasonable time.

```python
import model as HM
ana = HM.build_human(dict(HM.JACK, height=1.42, skin="#c68e6a",
        hair={"style": "ponytail", "color": "#2c1d17"},
        top={"type": "tee", "color": "#e9b44c"}, bottom={"type": "shorts", "color": "#3d5a80"}), name="Ana")
ana["face"].expression("happy"); HM.pose(ana, {"UpperArm_L": (0, 0, -1.3), "UpperArm_R": (0, 0, 1.3)})
```

## A character the user modelled

Their model is the design; do not rebuild it. Append the objects from their `.blend`, apply scale, find
the parts (body, eyes, feet), and write an instancer that copies the meshes and gives each copy its own
materials and accessories. If it has no rig, add the few bones the animation needs (root, body squash,
each foot, eyelids) and weight by part. Keep its proportions when you make variants: colour, pattern,
one accessory, eye expression. Matte materials unless the reference is clearly glossy; a clear-coat on
everything looks like plastic wrap.

## Animals and creatures

Use real anatomy as the starting point even when stylised: a quadruped's rear legs bend backward at the
hock, the spine carries the walk, the head counter-bobs. Give it a skeleton with those joints, build the
body as lofted rings along the spine with a ring per joint, and weight ring by ring. Drive the gait from
distance travelled so feet plant. Give each a readable face: eyes with highlights, lids, a mouth.

## Accessories

Parent accessories to the bone they sit on and fit them to the surface they touch: measure the head or
body radius at that height and build the hat, glasses, scarf or headphones to that radius plus a small
gap. An accessory built at a fixed size cuts through some characters and floats on others. After
building a cast, render them all and look for accessories covering faces.

## The critique loop

For every character and important prop:

1. Render a sheet: front, side, three-quarter, face close-up, hands, one action pose, the wireframe.
   `humans/render_sheet.py` does this for humans. Put the user's reference beside it when there is one.
2. Criticise it as an art director would. Proportions against the reference. Silhouette: is it readable
   in black? Face: eye size and spacing, lids, mouth. Hands and feet. Where cloth meets skin. Anything
   intersecting. Shading: facets where there should be none, shine where it should be matte.
3. Fix the generator, not the instance, and render again. Stop when you cannot find another complaint,
   not when it merely builds.
4. Then pose it through its extremes (arms up, deep sit, full stride) and look at shoulders, elbows,
   hips and knees for collapsing or stretching. Weights that look fine at rest fail here.
5. Finally line the whole cast up together at their real relative sizes.

When several techniques are plausible, build the lead character each way, judge the sheets side by side
and carry the winner to the rest of the cast.

## Animation that reads as alive

- **Match reference motion.** Tile frames of a reference clip, measure the cycle (steps per second, how
  far the body rises, how much it rocks) and reproduce those numbers. A walk that does not match how the
  character moves in its source is noticed at once.
- **Feet never slide.** Step phase comes from distance along the real path after the collision pass.
- **Ease in and out** of every move; turn the body toward where it is going before it sets off.
- **Idle is not frozen.** Breathing, weight shifts, blinks every few seconds, eyes that go to whoever speaks.
- **Reactions.** When something happens, everyone in frame responds within half a second.
- **Squash and stretch** on jumps and landings for toy-like characters: crouch, stretch in the air, wobble.

## Sets and materials

Sets need layers: ground with variation, the playing area, mid-ground furniture, background buildings or
trees, and a sky. Indoors: walls with skirting, doors, windows with light coming through, things on the
walls, ceiling lights. Break up every large flat surface. Roughness 0.6-0.95 for most things; reserve
gloss and emission for what should draw the eye. Check exposure in stills: a white wall under a strong
sun clips, and credits need a dark backing to be readable.
