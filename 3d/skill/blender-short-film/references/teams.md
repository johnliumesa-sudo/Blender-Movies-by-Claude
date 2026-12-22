# Task teams (generic, reusable for any film)

The division manager (Nightshade) runs at most two task-team chats at once. Each team is a fresh cloud
session started from the project branch with one brief from the templates below. Teams never judge their
own work: every team's output goes through a Critic team before it counts. Teams push to their own branch
(`<project>-<team>`) at every milestone; the manager merges.

| Team | Owns | Delivers | Evidence for the critic | Pass bar |
|---|---|---|---|---|
| **Story** | premise, beats, script, voice-line table, story report | script files, story bible | the script + a beat sheet | director approves |
| **Reference** | facts and images for anything real (games, places, maps) | fact sheets, reference boards (kept in notes, never published) | sources per fact | every fact sourced, unknowns listed |
| **Modeling** | characters, pets, props: mesh, rig, materials | `models/<name>/` with model.py, sheets, README | turnaround sheet next to a human for scale | critic 8/10 |
| **Sets** | locations, set dressing, lighting looks, one collection per set | `sets_*.py`, look presets | 4 angles x each look | critic 8/10 |
| **Animation** | performance system, crowds, walks, per-shot acting | stage/anim code, shot edits | frame strips (every 4th frame) per beat | critic 8/10, then a silent playblast |
| **Camera** | coverage, lenses, frame (2.39:1 default), editing | camera keys per shot | first/mid/last frame of every shot | critic 8/10 |
| **Sound** | music, effects, voices, mix, measured audit | soundtrack + voice files, audit table | measurements + spectrograms | audit passes; director listens |
| **Assembly** | builds, merge into one .blend, packaging, reports | episode/movie .blend, zip, report | scene/frame/sound check output | all checks pass |
| **Critic** | judging only, never building | scored fault list, FIXED/SAME/WORSE per round | whatever the team sends | n/a |

## Order for a new film
Story + Reference -> Modeling + Sets -> Animation + Camera (one episode/scene first, to the bar) ->
roll forward per episode -> Sound -> Assembly. Two teams at a time; pair a builder team with the Critic.

## Brief template (copy, fill the brackets)
```
You are the <TEAM> team for "<FILM>" (Blender 4.5, Python only). Branch: <project>-<team>, from <base commit>.
Goal: <one sentence>. Scope: <shots/assets>. Out of scope: <list>.
Read first: SKILL.md sections <n>, references/<file>.md, <project notes>.
Standard: <the team's pass bar from the table>. Evidence: <what to render>.
Loop: build -> evidence -> send to the Critic (a separate agent, evidence + standard only) -> fix; stop at the bar
or at <time box>, then log open faults. Push at each milestone and report commit hashes.
Rules: one Blender job at a time per machine; never rm with relative paths or globs; references stay in notes;
no outside services without approval; stop by <stop time> and report done / checked / not checked / open.
```
