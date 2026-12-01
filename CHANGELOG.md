# Changelog

All notable changes to DemoFoundry are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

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
