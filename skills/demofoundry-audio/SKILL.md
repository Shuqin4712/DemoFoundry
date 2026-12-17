---
name: demofoundry-audio
description: Narration, music and interface sound for DemoFoundry films - where each comes from, aligning a voice to the script, the user's own recording, voice speed and pronunciation, licensed music, ducking and loudness. Use when an episode reaches its voice stage, or when the user says "change the voice", "it sounds slow", "it mispronounces our name", "I recorded the narration myself", "add music", "the music is too loud", "use this track", even if they mention only one film. Not for writing the script (demofoundry-episode) or rebuilding UI (demofoundry-kit).
license: Apache-2.0
---

# DemoFoundry · Audio

What a film sounds like. Three layers, in order of importance:

1. **Narration** carries the film. Its words drive the picture: every event hangs on a word.
2. **Interface sound** makes operations feel real: a key, a click, a card landing. It is synthesised in code, so it needs no licence.
3. **Music** is optional. Only a licensed, registered track, or a score the kit writes in code; none is better than an unlicensed one.

Sound settings belong to the product's series, like the look: the voice, its speed and its respellings are the same in every episode, and `df new-episode` copies them from the latest one. Changing them changes every film: say so.

`df` below means `uv run --locked --project <skills>/demofoundry/engine demofoundry`, where `<skills>` is `.claude/skills` or `.agents/skills`.

Local narration (Kokoro) and transcription need the engine's `local` extra: run `df tts …` and `df voice …` as `uv run --locked --project <skills>/demofoundry/engine --extra local demofoundry …`. If espeak-ng reports it cannot read its data, the environment's path is too long for it (about 160 characters): set `UV_PROJECT_ENVIRONMENT` to a short path such as `~/.cache/demofoundry-venv` for those commands. `df doctor` says whether the runtime is installed.

## Narration

Read [voice.md](references/voice.md): picking a source (the user's own recording first, then a configured source, then local Kokoro), `voice/voice.json`, generating or importing, the word check and layout, and turning listening notes into changes.

## Interface sound

Interface sound should sound like the real object (a key, a trackpad click, paper, a soft thud as a card lands), never like a game's feedback bleep: game-like sound makes a product film feel cheap. The product's own sounds are best; next, licensed recorded foley (Freesound CC0, registered like music); the synthesised set below is the fallback that needs no download.

In `gen.py`: `snd = sfx.Sound()`, `snd.at(t, 'key' | 'click' | 'pop' | 'whoosh' | 'tick' | 'chime' | 'spark', gain)` at the instant the picture does the thing, and pass `snd` to the series' `write`. One sound per real operation; nothing for camera moves or decoration. Typing gets one soft key per character, quieter than a deliberate key press. When the user supplies the product's own sounds, put them in `kit/assets/` and cue them the same way.

## Music

Read [music.md](references/music.md): where a licensed track can come from, registering and fitting it, ducking under the voice, and loudness.

## Upstream `media-use`

The HyperFrames `media-use` skill (installed by `df init`) also makes speech, transcripts, music and sound effects. Use it for what DemoFoundry does not do, and keep DemoFoundry's pipeline for the rest:

| Need | Use |
| --- | --- |
| Narration aligned to the script, word times for cues | DemoFoundry (`df tts`, `df voice`): it checks words against `SCRIPT.md` and cuts at real silences |
| A transcript of a user's recording, as raw material | `npx hyperframes transcribe` |
| A music track from a library or a generator | `media-use`, then `df bgm register` |
| Ducking music under the voice | `media-use`'s `carve.mjs`, saved with `--save-carve` |
| Interface sound | DemoFoundry `sfx` |

## Hard rules

- Say before you spend: a HeyGen allowance, a paid voice API or a paid track needs the user's go-ahead in review mode, and is not used in auto mode unless the user configured it for that.
- Never cut wav files by hand: change `voice.json` and rerun.
- An agent cannot hear. Review mode stops at the `voice` checkpoint for the user to listen; auto mode reports that the voice was checked by measurement only.
- Music needs a registered licence, or is the kit's own code. No licence, no music.
