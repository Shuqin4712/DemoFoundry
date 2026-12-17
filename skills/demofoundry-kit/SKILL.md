---
name: demofoundry-kit
description: Understand a product and rebuild its UI as reusable, QC-proven code components for DemoFoundry explainer films. Asks for sources (recordings, screenshots, Figma, source, a URL) and capabilities, writes the product's selling points, rebuilds components and designs the series every film shares. Use when the product is not understood yet, when the user asks what films to make or names a new feature, when an episode needs a component the kit lacks, when the user says "rebuild this UI", "the UI looks wrong", "it doesn't match the product", "match this screenshot", or gives a Figma link, recording or screenshot of the product, even if they only say "make it look closer". Not for designing new UI, and not for choreographing an episode (demofoundry-episode).
license: Apache-2.0
---

# DemoFoundry · Kit

The kit is everything about one product that its films share, in `demofoundry/kit/`. Built once, it grows by episode: rebuild only what the current episode uses. The worked example is `<skills>/demofoundry/examples/frisket/demofoundry/kit/`.

**Understanding** (`PRODUCT.md`) says who uses the product, what for, and its **selling points**: each one a problem, why this feature, and what the user does with the result next. Every episode is one selling point, except a product intro, which shows the strongest few in a row. Nothing else in the kit is started before this file exists.

**The map** (`map.json`) is what the product can do, drawn as its interface: each feature a path through **states** (a component in one condition, with its evidence), and which episode built each state. `df kit map` prints it with what is built and lists every component with the states that show it: read it first, before `ui.py` or any episode ([map.md](references/map.md)).

**Tokens** (`tokens.json`) hold the product's colours, sizes and words, once. CSS, `ui.py`, the series and every episode read them, so a redesign is an edit there ([components.md](references/components.md)).

**Components** (`ui.py`, `css/`) return markup, and **geometry functions** return world boxes for every part a film points at, frames or moves (`knob`, `axis_rect`, `phone_line` in Frisket). The film never measures a screenshot. Build the main window from separate parts (frame, top bar, sidebar, each panel) so it can come apart in depth. Put the product's tokens and font on a scope class (`.fr-ui`) that anything drawn outside the window also carries.

**The series** (`series.py`) holds what every film of the product shares: the place the films happen in and its light, the product's type, `lens.Frame` rules, the demo data (the styles in My styles, in Frisket), named shots used by every film, `opening(...)`, `closing(...)` and `write(...)`. Design it on the first episode, at the `look` checkpoint, for this product: nothing in it has to look like Frisket's, and it is your code. Write in it whatever the design needs (a world that is not a `light.World`, a canvas or WebGL layer, your own type and entrances) and say at the top of the file what you wrote and why. Episodes reuse what it shares; an episode whose content asks for something else (another headline layout, another world) writes that in its `gen.py`. Changing the series changes every film: say so and run `df regen`.

**Type** is designed, not picked: the engine draws no headline. Choose the product's typefaces (licensed, beside their licence in `theme/fonts/`), then for each episode lay out its words for what that episode says: where they sit, how many lines, how large, how they enter. Mark each piece `data-df-type`; `df audit` holds every design to the same floors ([visuals.md](../demofoundry-episode/references/visuals.md), Type).

`df` below means `uv run --locked --project <skills>/demofoundry/engine demofoundry`, where `<skills>` is `.claude/skills` or `.agents/skills`.

## Understand

Before any component or script: `df status` says whether `kit/PRODUCT.md` exists. If not, or if it lacks the selling point at hand, read [product.md](references/product.md), look at what is in reach, ask for sources and capabilities (or collect them: [capture.md](references/capture.md)), and write or update `PRODUCT.md` and `map.json` together. In review mode the user agrees the selling points, their features and their order before an episode starts.

## Build

1. **List what is needed.** `df kit map` shows the episode's feature path and which of its states are not built (`✗`) or have no evidence (`?`); the episode's `SCRIPT.md` may add states the problem needs. Add them to the map first. `df kit check <libs>` shows what is missing or failing.
2. **Collect evidence.** Best first: product source or Figma, then screenshots, then recording. How to get each, including from a browser, a desktop app or the product's repo, and what you may collect without asking: [capture.md](references/capture.md). Where it goes and which source governs what: [evidence.md](references/evidence.md). Figma values: [figma.md](references/figma.md).
3. **Start a library.** `df kit new <lib>`. One library per product area.
4. **Build.** Put the product's values in `tokens.json`, then normalise into CSS and `ui.py`, with anchors and depth. Read [components.md](references/components.md).
5. **Prove.** `df kit proof <lib>`, serve with `df serve`, and check the way the evidence demands. Read [qc.md](references/qc.md). Screenshot measuring: read [measurement.md](references/measurement.md) first.
6. **Record.** `df kit record <lib> --evidence ... --qc ... --precision ...` (a pass is checked against the proof page), then update `kit/README.md`, and in `map.json` give each state you built its `ui` and `made_in`. Mark every function that returns markup `@component`.

## Hard rules

These keep the product faithful: they are floors ("What must hold" in the `demofoundry` skill). How the series looks is not among them.

- Rebuild only what evidence shows. Spoken description is not evidence: ask for a recording or screenshot.
- When sources disagree, recordings govern behaviour and text; Figma and source govern colours and sizes. Compressed video shifts colour, so never sample it.
- Components describe how things look: no position, no timing, no animation start state.
- Never bring product JS. State is a class set by the timeline.
- QC failure stops the work, in both modes. Report it. Never tune a mismatch until it passes, and keep contradictions as visible failures.
- Do not claim precision you lack. A recording alone proves behaviour, not sizes.
- A passing table is not the end: show the gallery to the user and ask what the parts are and when they appear. In auto mode list those questions in your report.
- Opening, closing, type and cover belong to this product and live here (`series.py`, `kit/cover/`). Never copy Frisket's: it shows the structure, not a look to reuse.

## Ask

- What something is: a separate element or a state, when it appears.
- Two measurements contradict and nothing can settle it.
- The user wants to depart from the product: check for a measuring mistake first, then mark it as a deliberate departure in the CSS.
