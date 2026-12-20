# DemoFoundry engine

Python package that turns an episode generator into HyperFrames compositions, plus the media tools around it.
Shared by the four DemoFoundry skills, which run it as `demofoundry <command>`. `demofoundry` with no command lists them all.

| Module | What it does |
| --- | --- |
| `hf` | Everything HyperFrames-specific: GSAP timeline lines, sub-composition shell, `index.html`, audio attributes |
| `cues`, `plan` | Cue timeline: word times scoped by narration clip; the placeholders and cues in `SCRIPT.md` |
| `lens`, `glide` | Shots computed from component boxes, the 3D rig, smooth camera routes, interface held on the screen |
| `light`, `look` | The place a film happens in, its light, changes of world; key caps and grain. Type is the kit's own, held to floors by `audit` |
| `tokens`, `regen` | The product's colours, fonts, sizes and words in one file; regenerate the series after a change and say what needs a look |
| `stage` | The oversized cursor |
| `fx` | Strokes, wipe reveal, typing, fly-in |
| `recipes` | Tuned shot recipes: `move_card` (lift, arc, seat), `lift` / `land`, `accelerating` cue times, `anticipate`, landing seam |
| `polish` | Named eases and the elevation-aware soft shadow the recipes use |
| `studio` | The `demofoundry/` folder: settings, formats, variants, kit modules, kit asset sync |
| `voice`, `tts`, `voicepause` | Recordings → aligned, checked, cut, laid-out narration; generated narration; pauses added to a take |
| `sfx`, `bgm` | Synthesised interface sound; fitting and registering a music track |
| `recording` | Index a product screen recording; crop evidence frames |
| `refprofile` | Measure screenshots into JSON |
| `kit` | Start a library, regenerate proof pages from `ui.py`, record QC, scope product CSS |
| `productmap` | The product's map (`kit/map.json`): features as paths of interface states, the component catalog, what each episode reused |
| `init`, `doctor`, `episode`, `status` | Create a studio, check the machine, open episodes (`new-episode`), report progress |
| `gate` | Stages and checkpoints (`episode`) |
| `check`, `audit`, `compare` | `hyperframes check`; picture audits, the film's type among them; film frames beside screenshots of the real product in the same state |
| `render`, `rendercheck`, `master` | Render with temp files and frame cache inside the episode; narration and loudness of the film; final loudness |
| `cover`, `srt`, `publish` | Cover from the product's template, captions, the publish folder |
| `av`, `fingerprint`, `serve`, `which`, `io`, `num` | ffmpeg helpers, probe pages, no-cache server, cross-platform program lookup, UTF-8 / LF files, number rounding |

## Run it

From the DemoFoundry repository root (in a product repository, use the installed engine's path instead):

```bash
uv run --locked --project skills/demofoundry/engine demofoundry recording --help
uv run --locked --project skills/demofoundry/engine demofoundry gen skills/demofoundry/examples/orchard/demofoundry/episodes/01-command-palette
```

Requires Python 3.10–3.14, Node 22+ and ffmpeg. `uv` provides Python, creates an isolated `.venv` inside the engine and installs what `uv.lock` pins; nothing is installed globally.
If `uv` is not on PATH yet, install it with `python -m pip install --user uv` and use `python -m uv` in its place.
Commit `uv.lock`, and use `--locked` so normal runs cannot silently change dependency versions.
HyperFrames is not pinned: every command runs the latest release through `npx`, and `df render` records the version it used.

Optional extras, installed only when asked for with `--extra <name>`:

| Extra | For |
| --- | --- |
| `local` | Kokoro narration, transcription, `bgm extend` |
| `whisper` | Transcription only, to align recordings you import |

When the cache and the project are on different drives, uv copies files instead of hardlinking. That is harmless; `--link-mode copy` hides the warning.

## Test it

```bash
uv run --locked --project skills/demofoundry/engine python -m unittest discover -s tests -v
DF_HF_CHECK=1 uv run --locked --project skills/demofoundry/engine python -m unittest discover -s tests -v
```

The second run also audits an Orchard episode in a browser (needs Node and network).
In PowerShell, set the variable first: `$env:DF_HF_CHECK = '1'`.

## Narration and music commands

```bash
# The model download is explicit. Default cache: ~/.cache/demofoundry.
uv run --locked --extra local --project skills/demofoundry/engine demofoundry tts setup
uv run --locked --extra local --project skills/demofoundry/engine demofoundry tts generate path/to/voice.json --take local-01
uv run --locked --extra local --project skills/demofoundry/engine demofoundry voice promote path/to/voice.json --take local-01
uv run --locked --project skills/demofoundry/engine demofoundry srt path/to/voice/final path/to/publish/episode.srt
# Final mastering is explicit too. Measure the loudness again after AAC encoding.
uv run --locked --project skills/demofoundry/engine demofoundry master raw.mp4 episode.mp4
```

- **Kokoro** (`engine: kokoro`): `voice_id` defaults to `af_sarah` (Orchard uses `af_heart`); `transcribe_model` is `small.en` by default, or `tiny.en` for a quick test. It synthesises whole paragraphs; faster-whisper estimates the word times, which are aligned to the script. Check `provider.json` for alignment warnings and listen before accepting a take: matching text does not prove correct pronunciation. `DEMOFOUNDRY_MODEL_DIR` moves the model cache. Weights are downloaded, never redistributed.
- **ElevenLabs** (`engine: elevenlabs`): needs a `voice_id` and `ELEVENLABS_API_KEY`. The paid `with-timestamps` endpoint is called only by `tts generate`. This path has not been exercised with a paid key.
- **HeyGen** (`engine: heygen`): runs through the upstream `media-use` skill and needs a paid HyperFrames plan or an API key.
- **Recordings** (`engine: import`): `voice import`. New episodes start on `kokoro`; a `voice.json` with no `engine` means `import`.
- **Music**: `bgm trim`, `bgm extend` (explicit phrase boundaries; listen to the seams) and `bgm register` (source URL, licence, attribution, file SHA-256). Searching for or generating a track is left to `media-use`; its library needs a HeyGen sign-in. A track you may already use needs no account.
