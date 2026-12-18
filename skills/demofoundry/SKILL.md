---
name: demofoundry
description: Turn a screen recording, script or UI material into a narrated product explainer film (a tutorial, a feature explainer, a product intro) rebuilt from the real UI, that stays code and follows the product when it changes. Use when the user says "make a tutorial", "turn this recording into a video", "make a product demo video", "set up DemoFoundry", "rebuild this product's UI for videos", asks what state their DemoFoundry studio is in, or mentions DemoFoundry at all. Start here for any DemoFoundry request, since it sets up the studio and routes to the right skill. Not for general video editing or films with no product UI.
license: Apache-2.0
---

# DemoFoundry

Makes **product explainer films**: 30 to 60 seconds that make a product, or one feature of it, understood, shown in the product's real interface. A tutorial, a feature explainer, a product intro; not an advert. When the product changes, the films follow. One product becomes a series you keep producing from. The **product kit** (`demofoundry/kit/`) is built once: what the product is for and its selling points (`kit/PRODUCT.md`), what it can do drawn as its interface (`kit/map.json`), the UI as code components, and the product's **series** (`kit/series.py`): look, framing rules, opening, closing. After that, **each selling point is one episode** that only writes what is new. A changed product means changing code, not recording again.

Pictures are computed, not tuned: every component's box is known, so shots are framed to be centred, readable and uncropped, and every event hangs on a word of the narration.

**Read the worked example before building anything:** `examples/frisket/` next to this file is a whole kit for a made-up variable-font tool (its understanding in `kit/PRODUCT.md`, its map, components, series) and two finished episodes on it: a product intro that shows three selling points in a row, and a tutorial on one, which reuses the first film's states. Its `kit/variants/night.json` is a redesign that `df regen` draws on both. Copy its patterns, not its look: every product gets its own.

This skill is the only entry point. The user should not need to know that `demofoundry-kit`, `demofoundry-episode` and `demofoundry-audio` exist.

## What must hold, and what is yours

The engine and its checks guard a floor. Everything above it is yours to design.

**Must hold**, in every film, whatever it looks like:

1. **The product is the product.** Its interface is drawn only from kit components that passed QC against evidence, and `df compare` sets it beside the real product. Never invent UI.
2. **The picture lands on the words.** Every event a cue names hangs on its narration word (`w.event`; `df audit` cues).
3. **What must be read can be read.** Interface text at the series' reading floor (`lens.Frame`), the film's own type at the audit's floors (size, contrast, time, inside the frame, off the interface).
4. **It looks good.** Nothing measures this: look at frames, and get the independent look of the review stage before the user sees the film.
5. **The checks pass.** `hyperframes check`, `df audit`, `df render-check`; publishing waits for the user's approval.
6. **It stays code.** Change `gen.py` or `series.py` and regenerate, never the generated HTML, so `df regen` keeps working. Every font, track and voice has a known licence.

**For reference**: everything else. Frisket's look, its place, type and score, `light.World`, the recipes, the camera moves, the motion durations, the techniques and the opening and closing shapes in the references are worked examples and tuned defaults, not the only way. When the product or the episode asks for something they do not do (another kind of world, type that is typed or stamped, a three.js or canvas layer, a plate rendered on the GPU and played under the composition), write it: in the kit's `series.py` when every film shares it, in the episode's `gen.py` when only this one needs it. Say at the top of that file what you wrote and why, and list it in the episode's report, so what proves itself can be taken into the engine.

## Run the engine

The engine sits beside this file. Find it at `.claude/skills/demofoundry/engine` or `.agents/skills/demofoundry/engine` in the product repo, and use whichever exists:

```bash
uv run --locked --project <skills>/demofoundry/engine demofoundry <command>
```

Below, `df` stands for that prefix. Never run the engine with system `python3`.

## Start here

1. `df status`. If it reports no `demofoundry.json`, set up first (below).
2. Route by what the user wants (table below). Do the work in that skill, in this same session.

## Set up

1. Take the product name from the user or the repo. Ask only if neither gives it.
2. `df init --product "<name>"`. This creates `demofoundry/` and installs the upstream HyperFrames skills. The prefix it picks never changes, so say what it picked. The installer prints third-party risk ratings for those skills (some read High or Critical): they are HyperFrames' own skills, rated so because they run commands and use the network. Tell the user, so the table does not come as a surprise.
3. `df doctor`. Required items that fail: fix them or tell the user the exact step. Optional items only limit which routes are open.
4. Narration defaults to local Kokoro, which needs the engine's `local` extra (`uv run --locked --project <engine> --extra local demofoundry …`; see `demofoundry-audio`). Run `doctor` with that extra too; if it shows the models not downloaded, run `df tts setup` with the extra after saying it downloads about 820 MB. Users with their own audio, a voice API key or a paid HyperFrames plan (for HeyGen) can use that instead.
5. **Understand the product before making anything.** Go to `demofoundry-kit`, Understand: ask for sources and capabilities, and write `kit/PRODUCT.md` with the selling points and `kit/map.json` with their paths. The user assumes you already know their product. You do not, and a film made without knowing it shows the wrong steps in the wrong order.

## Route

| The user wants | Go to |
| --- | --- |
| A new tutorial from a recording, script or material | `demofoundry-episode`. First ask review or auto, unless they said. Default to review. If `df status` says the product is not understood, or `kit/PRODUCT.md` lacks this selling point, go to `demofoundry-kit`, Understand, first |
| "What should we make?", which features to cover, a new feature in the product | `demofoundry-kit`, Understand: update the selling points |
| "Just do it", "make it automatically" | `demofoundry-episode` in auto mode. Auto still starts from an understood selling point; one with no source stops and asks |
| To continue, fix or give feedback on an episode | `demofoundry-episode` |
| To publish a finished episode | `demofoundry-episode`, `publish` stage. Needs their acceptance first |
| UI that looks wrong, or a Figma link, recording or screenshot to rebuild | `demofoundry-kit` |
| The product was redesigned, or a label changed | Update the kit from the new evidence (`demofoundry-kit`), then `df regen` from the product repo: it redraws every episode and names the shots and narration that need a look. To preview a redesign first, put it in `kit/variants/<name>.json`: `df regen` draws it beside every published film, in step with it |
| The first episode of a product, or a change to the look, opening or closing of every film | `demofoundry-kit`, its series part |
| A component the episode needs but the kit lacks | `demofoundry-kit`, then back to the episode |
| The voice, its speed or a pronunciation; their own recording; music, its level or licence | `demofoundry-audio` |
| Progress | `df status`, and answer in words |
| Motion that only code can do: exploded view, change of world, UI assembly, state morph | `demofoundry-episode`, `visuals` stage |

DemoFoundry makes narrated explainer films of a real product: tutorials, feature explainers, product intros. It is not a tool for adverts. For operation demos with no voice, simulated UI screenshots or music-only motion films, say they are planned and not available yet.

## Keep

- One recording makes one episode, however long it is.
- "The next tutorial" means the next selling point in `kit/PRODUCT.md` that has no episode yet.
- Templates here are per product. Never reuse another product's intro, end card, cover or kit.
- Engine bugs are reported to the user. Never patch files under the skills folder from a product repo.
