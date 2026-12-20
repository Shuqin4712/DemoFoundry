---
name: demofoundry-episode
description: Make, continue or fix one narrated product explainer film (a tutorial, feature explainer or product intro) with DemoFoundry, from recording or script to reviewed film and publish folder. Use when the user says "make a tutorial", "turn this recording into a video", "next episode", "continue this episode", "where is this episode", or gives feedback on narration, pictures or timing in a demofoundry/episodes/ folder, even if they mention only one stage. Not for rebuilding UI components (demofoundry-kit) or changing the engine itself.
license: Apache-2.0
---

# DemoFoundry · Episode

One episode is one HyperFrames project in `demofoundry/episodes/<NN>-<slug>/`. It explains one selling point of the product (a product intro: the two or three that make it worth trying), in 30 to 60 seconds. One recording makes one episode. What every film of the product shares (look, framing rules, opening, closing) is in the kit's `kit/series.py`; the episode writes only its selling point.

Run the engine as `uv run --locked --project <skills>/demofoundry/engine demofoundry <command>`, where `<skills>` is `.claude/skills` or `.agents/skills`. Below, `df` stands for that prefix.

## Start here

1. `df status`. No studio: stop and hand over to the `demofoundry` skill.
2. New episode: `df new-episode <slug> --mode review` (or `auto`). Default to `review`. The user picks the mode.
3. Existing episode: read `episode.json`, then only the reference for its stage. Trust files over memory; do not read the whole repo.
4. Before writing a script or `gen.py` for the first time in a session, read the Frisket episodes in `<skills>/demofoundry/examples/frisket/demofoundry/episodes/`: a product intro and a tutorial on one shared series.

## Modes

**Review** stops for the user at each checkpoint. **Auto** runs from recording or script to a film and preview, and stops only for the reasons in [auto.md](references/auto.md). Read that file first in auto mode. Publishing needs the user's approval in both modes.

`df episode <ep> stage <stage>` moves on and refuses a stage whose checkpoint is pending. `df episode <ep> approve <checkpoint>` records approval: run it only after the user says yes in words, never on their behalf. `df episode <ep> fail "<reason>"` records why work stopped.

## Stages

| Stage | Do | Read | Checkpoint (review mode) |
| --- | --- | --- | --- |
| `script` | Start from the episode's selling point in `kit/PRODUCT.md` and its feature in `df kit map` (missing: `demofoundry-kit`, Understand, first), read the recording, set the message, write `SCRIPT.md` with its explanatory motion and cues | [script.md](references/script.md) | `script` |
| `kit` | `df kit check <libs>` for what the script needs; anything missing or failing goes to `demofoundry-kit`. Note libraries it lists as not exactly measured and tell the user when you show the film | `kit/README.md` | |
| `voice` | Get narration, align, lay out. Do it with `demofoundry-audio` | `demofoundry-audio` | `voice` |
| `visuals` | Write `gen.py` on the series, look at contact sheets, cue interface sound; music with `demofoundry-audio`. First episode: design the series with `demofoundry-kit` | [visuals.md](references/visuals.md), [camera.md](references/camera.md), [motion.md](references/motion.md), [techniques.md](references/techniques.md), [intro-outro.md](references/intro-outro.md) | `look`, first episode only |
| `review` | Check, audit, preview, take feedback. Auto enters this stage only after `df audit` passes | [review.md](references/review.md) | `acceptance` |
| `publish` | Render, verify, assemble the folder | [publish.md](references/publish.md) | |

## Hard rules

These and the floors in the `demofoundry` skill ("What must hold") are the rules. The references are reference: worked examples and tuned defaults. Depart from them when this product or this episode is better served, write what you need in `gen.py` or `series.py`, and list it in the report.

- Change `gen.py` and regenerate. Never edit generated HTML.
- Change `voice.json` and rerun. Never cut wav files by hand.
- Draw UI only from kit components. A missing component goes to the kit with evidence; never invent UI or inline a copy.
- The quality bar is a finished film that teaches with a story, not a replay of the recording. The recording gives the order of actions and the UI states; the script gives the film.
- Show only what teaches the message. Panels, menus and settings the message does not need stay off screen.
- Pace follows the script, not the recording. Waits and mistakes in the recording never reach the film.
- The narration names buttons exactly as the UI does.
- No `onUpdate`, timers or `Math.random` in compositions. Derived motion is a real tween, or seeking breaks.
- Shots come from `lens.frame` over the subject's boxes, with the text that must read. Never tune a shot by eye. A move needs a reason; held frames stay still; lock the camera during cursor work.
- Signature motion does what a recording cannot: UI assembly opens the film, a change of world carries an action, state morph shows a before and after, exploded view explains structure. Use each for its job ([motion.md](references/motion.md)); interface stays flat and readable.
- One real object of the product carries the film from its first frame to its last. The place it happens in belongs to this product alone ([visuals.md](references/visuals.md)).
- No hex value, size or interface word is typed in `gen.py`: they come from the kit's tokens, or the next redesign breaks the film.
- Before changing anything, list the confirmed decisions it touches, and check them again afterwards.
- Never tune a known mismatch until it passes. Report it.
- A template here means this product's series. Never copy another product's look, opening, closing or cover, including Frisket's.
- Say before you spend: HeyGen allowance, paid APIs and paid music need the user's go-ahead in review mode. In auto mode use only the sources `demofoundry-audio` allows there.
- Work one stage at a time. No parallel workers on one episode: they redraw shared elements differently.
- Report checks separately. `hyperframes check`, `df audit`, your own measurements, user review and the film check do not stand in for each other.
