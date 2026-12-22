# Lessons from real productions

Each line cost hours or a round of blunt notes. Read before planning and again before delivering.

## What footage notes actually complained about

- **"Models suck / too low poly / no detail."** Primitive-stack and blob characters were rejected every
  time. The topology-first builder and the critique loop were the fix. Budget most of the time for models.
- **"Why are they shiny?"** A clear-coat was applied to everything to look like vinyl. Default to matte.
- **"They don't walk like they do in the game."** The walk was invented instead of measured from the
  reference clip. Match the reference cycle before building any shot.
- **"They overlap / walk through each other / through props."** Positions were typed by hand per shot.
  The collision pass now runs on every shot; never bypass it, and check stills of crowded shots.
- **"The audio isn't lined up."** Generated voice clips were up to twice the expected length, so lines
  drifted seconds late. Fix: several takes per line keeping the closest to the expected length, a mixer
  that slides lines earlier before speeding them, mouths and cuts timed from the real schedule, and the
  scene set to sync to audio.
- **"Just one song repeating."** One loop per mood was reused. Compose a new bed per run of shots.
- **"There is no sky."** A plain world colour reads as a void. Outdoor looks need a gradient, clouds or stars.
- **"Camera positions are weird."** Automatic cameras sat behind posts, inside walls or behind the
  subject's back. Cast rays from camera to subject, keep the camera in front, and look at the stills.
- **"Blocked view, head cut off, empty frame."** Found in a third of the shots of one film. A still every
  5 seconds catches these; a still every 30 seconds does not.
- **"No differentiation between characters."** Every named character needs one clear visual difference.
- **"Silence."** Every visible action needs a sound.
- **"Less rushed, more backstory."** Give the world ordinary life (homes, shops, days off) before the plot
  threatens it, and two chapters per episode rather than one beat per episode.

## Process traps

- **Estimate honestly and revise out loud.** A fix quoted at under an hour took eight. Say what the
  estimate rests on and update it as soon as you know more.
- **State what was and was not checked.** "Builds without errors" is not "looks right". Name the shots
  you looked at; say when motion and sound were never watched or heard.
- **Stills before delivery, always.** Sending a file nobody looked at produces a list of notes that one
  review pass would have caught.
- **CPU contention.** Three builds at once on four cores each take three times as long and can hit job
  time limits. Run heavy jobs one or two at a time, in resumable chunks, and never edit a running script.
- **Back up before a pass of edits** (`cp file.py file_bak.py`); regressions across thirty shots are hard to
  trace otherwise.
- **Build time.** Hero humans take tens of seconds each; a crowd of them takes many minutes. Use `extra`
  detail for background characters and instance where you can.
- **Blender versions.** A file saved by a newer Blender does not open in an older one. Match the user's.
- **File size.** Compress on save. Know the upload limit and split with a multi-part zip rather than
  cutting quality.
- **Packed sound.** Pack the mix into the `.blend`, or the user opens a silent film. When merging episodes,
  let each scene strip carry its own audio; adding the sound again doubles it.
- **Voices.** Run text-to-speech locally. Pick a steady voice per character and keep it; re-voice every
  line of a character whose voice wobbles. Never have credits spoken.
- **External services.** A model-generation service may refuse on a free plan after sign-in succeeds;
  check that generation works before planning around it, and never spend the user's credits unasked.
- **Private details** (names, emails, project names) never go into requests to outside services.

## Series and stitching

- One spec for every episode: resolution, frame rate, colour look, audio format.
- One shared cast and set library, so a character is identical in every episode.
- Each episode ends on a hand-off frame matching the next one's first.
- Opening credits once at the start, end credits once at the end; recaps are detachable.
- Lighting and any creeping threat (fog, damage) follow film time, so there is no jump at a seam.
