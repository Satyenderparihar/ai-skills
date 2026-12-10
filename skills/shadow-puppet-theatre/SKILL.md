---
name: shadow-puppet-theatre
description: Black lace-cut shadow puppet theatre video engine (16:9 & 9:16). Draws animated puppets on rods behind a lamp-lit cloth screen in code with synthesized sound effects, storyboard preview, and Puppeteer MP4 rendering.
---

# Shadow Puppet Theatre Kit

Black lace-cut puppets on rods behind a lamp-lit cloth screen, drawn in code in the browser. Voice-over only, every sound synthesized (no audio files needed in this kit).

## Folder Layout
```text
my_video/
  05_Audio/voice_polished.mp3   <- your voice-over (optional, baked into the player)
  06_Edit/shadow_puppet/        <- this kit
  07_Export/                    <- renders land here
```

## Workflow
1. Edit `src/story.js` (`WT` word times, `SC` scene changes, `BEATS` and scene functions).
2. Preview storyboard: `python3 build.py storyboard` → open `storyboard.html`.
3. Edit `src/sound_score.js` for synthesized sound cues and `src/vertical.js` for 9:16 captions.
4. Build: `python3 build.py player` (16:9) and `python3 build.py vertical` (9:16).
5. Render MP4 (requires Node, ffmpeg, Chrome, `puppeteer-core`):
   - 16:9: `NODE_PATH=<dir>/node_modules node render.mjs render`
   - 9:16: `VERTICAL=1 NODE_PATH=<dir>/node_modules node render.mjs render`

See `README.md` in this skill folder for full details.
