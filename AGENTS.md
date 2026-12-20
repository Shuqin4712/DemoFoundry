# DemoFoundry: notes for agents and contributors

DemoFoundry is a set of agent skills under `skills/`. `demofoundry` is the entry point and carries the Python engine; `demofoundry-kit`, `demofoundry-episode` and `demofoundry-audio` are the stages. The worked example is the fictional product Frisket, a variable-font tool, in `skills/demofoundry/examples/frisket/`.

- Run Python through the locked engine environment, never the system `python3`:
  `uv run --locked --project skills/demofoundry/engine python -m unittest discover -s tests -v`
- Everything in the repo is English: skills, references, code comments, example narration. `README_CN.md` is the one Chinese file.
- Change generators (`gen.py`, `series.py`, the engine), never generated HTML. If a change is meant to alter output, regenerate the Frisket episodes, review the diff, and commit it with the change. The regression tests compare byte for byte.
- One source for each thing. A colour, font, size or label is a token in `kit/tokens.json`; the engine has no default palette. A new way of doing something removes the old one in the same PR, with its tests and docs. Code that no film uses goes.
- Keep `SKILL.md` front matter valid YAML: quote a `description` that contains a colon, or the skill is silently skipped.
- No real product's brand, UI or media goes into the repo. Examples use fictional products.
- Every bundled font, voice clip or music file needs its licence next to it (`OFL.txt`, `assets/bgm/LICENSES.md`).
- Development is on macOS; CI also runs Windows. Keep paths and subprocess calls portable.
