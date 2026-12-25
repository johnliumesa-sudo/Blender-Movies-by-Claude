# T12 as Gimkit Classic (branch classic-t12, WIP, from trailer-joined 6c59bce)

## Done
- `classic_t12.py` (new) turns the arena's board into a Classic question screen for the T12 frames:
  - "WHICH PLANET HAS RINGS?", with the cash readout ($1,250 -> $1,350).
  - Four coloured tiles: A Mars, B Saturn, C Venus, D Earth.
  - On Jack's landing (1.68 s), tile B flares, the other tiles dim, and a "+$100" pop rises.
  - A small shop panel lists the four real Classic upgrades (Money Per Question, Streak Bonus, Multiplier, Insurance) with ten tier pips each. No prices, because GAMES.md marks them unconfirmed.
- For this shot it hides the invented floor answer pads, their letters, the energy bolts and the old upgrade booth.
- `perf_c.py` T12 hooks only:
  - fx calls `classic_t12.dress()`. The pad and bolt glow lights are gone.
  - Jack, Astro and Pumpkin land and run on the floor (z 0) instead of on pad tops.
  - The follow camera tilts up a little further at the end, to take in the screen.
- `build_trailer.py`: CHECK ok, 2048x858, 24 fps, 1-1248, all markers have cameras.
- `floorcheck`: T12 0 under-floor (63 samples), above-5cm 32. The base build had 36 of 69: that comes from runs and the leap, not a regression.
- Frames: `t12_classic.jpg` (frames 700, 734, 742, 748).

## Open
- The first frames cut the question off at the top of frame (low trailing camera).
- The shop panel is small and only half legible in this 2.4 s shot.
- The leap now lands on the floor before the screen. The staging reads as "running to answer", not as clicking a tile.
- The arena island, bunting and Q are still the film's own set. Only the invented game props are hidden.
- No critic pass was run.
