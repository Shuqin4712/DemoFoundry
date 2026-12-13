# Contributing to DemoFoundry

Thanks for helping. Bug reports, fixes, new techniques and clearer skill text are all welcome.

## Set up

You need Node 22+, [uv](https://docs.astral.sh/uv/) and ffmpeg. Clone the repo and run the tests:

```bash
uv run --locked --project skills/demofoundry/engine python -m unittest discover -s tests -v
```

Always run Python through `uv run --locked --project skills/demofoundry/engine`, never the system `python3`. The engine's dependencies are locked in `skills/demofoundry/engine/uv.lock`.

Optional, slower checks:

- `DF_HF_CHECK=1` also runs the browser audit on an Orchard episode. Needs Node and network. CI runs `hyperframes check` on both.
- `DF_AUDIO_CHECK=1` runs the ffmpeg phrase test.

## Where things live

| Path | What |
| --- | --- |
| `skills/demofoundry/` | Entry skill, the Python engine (`engine/`), technique cards, studio templates and the Orchard example |
| `skills/demofoundry-kit/` | Understanding a product and rebuilding its UI |
| `skills/demofoundry-episode/` | Making one episode |
| `skills/demofoundry-audio/` | Narration, music and interface sound |
| `tests/` | Unit tests; Orchard is their regression baseline |

## Rules for changes

- **Byte regression.** Both Orchard episodes are regenerated in the tests and compared byte for byte with what is committed. If your change is meant to alter their output, regenerate them (`df gen <episode>`), look at the diff, and commit it with the change, saying why in the PR.
- **Generators, not output.** Change `gen.py`, `series.py` or the engine. Never edit generated HTML by hand.
- **English.** Skills, references, code comments and example narration are in English. `README_CN.md` is the one Chinese file; if you change the README, update both or say in the PR that the Chinese one needs a pass.
- **Skill front matter.** Keep `SKILL.md` front matter valid YAML. A colon in an unquoted `description` makes agents skip the skill silently. CI runs `gh skill publish --dry-run`.
- **No real products.** Examples and fixtures use fictional products. Never commit another company's brand, UI, screenshots or recordings.
- **Licences travel with media.** A bundled font, voice clip or music file needs its licence next to it.
- **Portable.** CI runs on macOS and Windows. Use `os.path` / `pathlib`, write files with `newline='\n'`, and don't assume a POSIX shell in engine code.

## Pull requests

1. Keep a PR to one change. Describe what a user of the skills will notice.
2. Make sure the tests pass locally.
3. Add a line under `Unreleased` in `CHANGELOG.md` for anything user-facing.

By contributing you agree that your contribution is licensed under Apache-2.0, the licence of this repository.
