# Changelog

All notable changes to DemoFoundry are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `df regen` regenerates the whole series and gives each episode a verdict: same, updated, a shot that had to move in to stay readable, narration that says a word the product no longer uses, or failed. `--check` also runs `hyperframes check`.
- `kit/tokens.json`: a product's colours, fonts, sizes and words in one place, read by the kit's CSS, `ui.py`, the series and the episodes. `kit/variants/<name>.json` with `--variant <name>` previews a redesign on every film without touching the published ones.
- `light`: the place a product's films happen in, its light, and changes of world that open from the key or click that caused them.
- `Rig.glide`: camera moves along a smooth zoom-and-pan route at constant perceived speed. `lens.frame(keep=...)` moves in on a shot's subject instead of failing when a redesign makes it too big. `lens.held`, `lens.fold`, `lens.place` and `lens.top_at` stage interface above a change of world.
- `Timeline.enter`: an entrance that cannot flash before its turn.
- `df audit` reports `flash`: something that shows, vanishes and then enters, found on real frames. `df compare` can `crop` a reference for a close shot.

### Changed

- The worked example is Frisket, a made-up variable-font tool: a product intro that shows three selling points in a row and a tutorial that reuses its states through `kit/map.json`, on one series with its own place (the posters the product prints), type set in the product's variable font, a score written in code, and `kit/variants/night.json`, a dark redesign that `df regen` draws on both films. It replaces Orchard.
- `df audit` samples a film to its end, not to its last tween: a name held still on an end card is measured for as long as it is on screen.
- The skills now ask for a place designed for the product, one real object that carries the film, and flat interface. The advice to use a near-black stage and tilted openings is gone.
- `demofoundry.json` holds settings only. Its `theme` block is gone: cursor, page and type colours are tokens, so they follow a redesign like everything else. `canvas` is gone too: use `formats`.
- The engine has no default palette. `look.Look` needs `ink`, `font` and `key`; lights belong to `light.World`, and `light.lint` checks them. `stage.cursor_svg` takes a fill and a stroke, `hf.index_html` a ground colour.
- The studio template's `kit/theme/tokens.css` is now `kit/theme/base.css`; only the generated file is called `tokens.css`.

- `df kit record --qc pass` opens the library's proof page and refuses the pass when a measurement fails, nothing is shown or measured, or an evidence image is missing. `--note` passes it anyway; `df kit check` keeps showing what was passed over.
- `df render-check` fails a film outside -16 LUFS ±1 and says by how many dB to change the narration gain.
- `df tts setup` fetches everything local narration needs (about 820 MB, the transcriber included) and stops first when the `local` extra is missing.

### Removed

- Orchard, the project tracker the v0.1 example was built on: Frisket replaces it.
- The first-generation engine, which no film used any more: `scene`, `geom`, `layout`, `interact`, `theme`, `stage.Camera`, the series badge, `look.ground`, `look.glow`, `look.captions`, the `image` extra and the studio template's `kit/intro-outro/` folder.

### Fixed

- `df init` fills an empty `demofoundry/` folder, and says what to do about one that is not empty.
- On a machine without Chrome, the proof page and the cover download the one HyperFrames uses instead of stopping.
- `df audit` no longer reports a headline that has already left as overlapping what is under it.
- The engine ignores its own build leftovers, so they do not turn up in a product repo's commits.
- Skill text brought in line with the engine: adding a second format keeps the main one as the default, Figma colours go into `kit/tokens.json`, and the camera example frames flat interface.
- A `keep` shot shows the rest of its subject instead of the empty space beside it.
- Generated files are the same on Windows and macOS: a coordinate that rounds to zero is never written `-0.0`.
- The engine README lists every module and both optional extras.
- `df serve` on a taken port prints one line naming the port instead of a traceback. On Windows it now claims the port exclusively, so a second serve no longer shares a port with the first one.

## [0.1.0] - 2026-11-28

First public release.

### Added

- Four skills: `demofoundry` (entry point and engine), `demofoundry-kit`, `demofoundry-episode` and `demofoundry-audio`.
- Product kit: understand the product and its selling points (`kit/PRODUCT.md`), rebuild its UI as scoped components with QC proof pages, and design a series (`kit/series.py`) that every episode shares.
- Episodes in review mode (script, voice and acceptance checkpoints) or auto mode, ending in a publish folder: MP4, SRT, cover, clip, GIF and copy.
- Engine: computed framing (`lens`), a look written in numbers and checked for video (`look`), word-anchored cues, tuned motion recipes, picture audits (`df audit`), and a `df` command line for init, doctor, status, generate, check, render and publish.
- Narration from your own recording, local Kokoro, ElevenLabs or HeyGen, with word alignment; licensed music only; code-synthesised interface sound.
- Orchard, a fictional project tracker, as a worked example with two finished episodes.
- CI on macOS and Windows: unit tests, byte regression for the Jot fixture and Orchard, `hyperframes check`, and a weekly run against HyperFrames latest.

[Unreleased]: https://github.com/Shuqin4712/DemoFoundry/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Shuqin4712/DemoFoundry/releases/tag/v0.1.0
