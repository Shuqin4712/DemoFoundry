# DemoFoundry

**Product videos, maintained like code. Redesigns and new features regenerate in one step.**

[中文](README_CN.md) · Agent skills for Claude Code and Codex · Built on [HyperFrames](https://github.com/heygen-com/hyperframes) · Apache-2.0

<p align="center">
  <img src=".github/assets/orchard-command-palette.gif" alt="Orchard, episode 1: the opening, where a card is dragged by hand to set up the problem" width="720">
</p>

<p align="center"><sub>The first 8 seconds of Orchard episode 1 (33 s). Every frame is generated from code: no screen recording, no video editor. <a href="https://github.com/Shuqin4712/DemoFoundry/releases/tag/v0.1.0">Watch the full film with sound</a>.</sub></p>

## A video is done when it renders. Your product isn't.

Agents can already make a good-looking product video. The trouble starts afterwards: the UI is redesigned, a feature ships, and every film you made is out of date. Re-recording a screen, or prompting a one-shot generator again, starts from zero each time.

DemoFoundry treats your product videos as a codebase. Your UI is rebuilt once as a **product kit** of components. Each selling point is an **episode**: a short program that composes the kit and hangs every click and caption on the word of the narration that names it. When the product changes, you change the kit and regenerate.

| After the first film… | Screen recording + voiceover | One-shot agent video | **DemoFoundry** |
| --- | --- | --- | --- |
| The UI is redesigned | Record every film again | Start over | Change the kit, regenerate the series |
| A feature ships | Record, edit, voice | Start over | A new episode reuses the kit; only what is new is written |
| States you can't reach on camera | Not possible | Screenshots as images | Rebuilt, so any state can be shown |

## Three pillars

**1. A kit from real sources, proven faithful.** · *Works today*
The kit is built from your Figma file, source code or a screen recording. Each component passes a QC page against that evidence (to ±0.3 px where the evidence allows), and `df compare` sets the finished film beside the real product. Next: scoring every component against real screenshots with HyperFrames `diff` and `compare`.

**2. Change once, regenerate the series.** · *Partly works*
Episodes compose kit components, so a change to the kit reaches every episode the next time it is generated, and each episode is checked again before rendering. Next: one command that regenerates the whole series and names the episodes whose framing or text no longer fits.

**3. From release to episode draft.** · *Planned*
Point the agent at a pull request or a changelog. It finds the changed feature and drafts an episode, which then goes through the same review checkpoints as any other.

Picture quality comes from HyperFrames: DemoFoundry uses its renderer, checks and new capabilities rather than rebuilding them, and adds what comes after the first render.

## Install

Tell your agent:

> Install the DemoFoundry skills from https://github.com/Shuqin4712/DemoFoundry into this project.

Or run it yourself in your product's repo:

```bash
npx skills add Shuqin4712/DemoFoundry --skill '*'
```

**Requirements:** Node 22+, [uv](https://docs.astral.sh/uv/), and ffmpeg. uv provides Python; HyperFrames and its headless Chrome download on first use. Local narration uses [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), which downloads about 354 MB the first time. The agent says so before it starts.

Skills install at project level, so each product repo pins its own engine version.

## Use

In your product's repo, say:

> Make a tutorial for this product.

The agent sets up a `demofoundry/` folder, checks your tools (`df doctor`), and then asks what it needs to understand the product: a recording, screenshots, a Figma link, the source, or a URL it may open. It writes the selling points to `kit/PRODUCT.md` before it makes anything.

You choose one of two modes for each episode:

- **Review (default).** The agent stops for you at three checkpoints: the script, the voice and the finished film. The first episode adds one more, the look of the series.
- **Auto.** "Just make it." The agent goes from material to a rendered film and a preview, and stops only when it has to: a selling point with no source, a component that fails QC, a check it cannot pass.

Publishing waits for your approval in both modes. Afterwards, give feedback in plain words ("slow down here", "use a 3D transition into the settings") and the agent changes the generator and re-renders.

## What you get

Each episode ends in `episodes/<NN>-<slug>/publish/`:

| File | What |
| --- | --- |
| `<episode>.mp4` | The film, 1080p |
| `<episode>.srt` | Subtitles, from the same word timings the picture uses |
| `<episode>-cover.png` | A cover designed for your product |
| `<episode>-clip.mp4` / `.gif` | The best moment, for social posts and READMEs |
| `copy.md` | Title, description, chapters and tags |

Beside it stays the HyperFrames project and the episode's `gen.py`, so the film stays editable and can be regenerated.

## How it works

```
your product ──► product kit ──► series ──► episode per selling point
                 (built once,    (once)     (each one writes only what is new)
                  changed when
                  the UI does)
```

1. **Product kit** (`demofoundry/kit/`). What the product is for and its selling points (`PRODUCT.md`), and its UI rebuilt as scoped HTML/CSS components, each QC-proven against the evidence.
2. **Series** (`kit/series.py`). Everything the product's films share: the look, derived from the product's own tokens; framing rules; the opening and closing; a small set of named transitions.
3. **Episode** (`episodes/NN-slug/`). One selling point. A script written in teaching order with a "why" for every step; narration aligned word by word; a `gen.py` that composes kit components and outputs a HyperFrames composition. Shots are framed from component geometry, so they stay centred and readable when the kit changes.

Before anything is rendered, `hyperframes check` and `df audit` look for still frames, gaps in the narration, overlaps, off-centre or unreadable shots, and cues that miss their word.

## Example

[`skills/demofoundry/examples/orchard/`](skills/demofoundry/examples/orchard/) is a complete kit for Orchard, a made-up project tracker, with two finished episodes:

| Episode | Selling point | Length |
| --- | --- | --- |
| [01 · Command palette](skills/demofoundry/examples/orchard/demofoundry/episodes/01-command-palette/) | Move any card without touching the mouse | 33 s |
| [02 · Automations](skills/demofoundry/examples/orchard/demofoundry/episodes/02-automations/) | Reviews that start themselves, with one rule | 36 s |

Both films are attached to the [v0.1.0 release](https://github.com/Shuqin4712/DemoFoundry/releases/tag/v0.1.0). The agent reads this example before building your kit. It copies the patterns, not the look: every product gets its own.

## The four skills

| Skill | Does |
| --- | --- |
| `demofoundry` | The entry point. Sets up the studio, checks your tools, routes every request. Carries the engine. You only ever talk to this one. |
| `demofoundry-kit` | Understands the product, gathers sources, rebuilds the UI as QC-proven components, designs the series. |
| `demofoundry-episode` | Makes one episode: script, voice, visuals, review, publish. |
| `demofoundry-audio` | Narration (your own recording, Kokoro, ElevenLabs, HeyGen), licensed music and interface sound. |

## Limitations

- **Pillar 3 is not built yet.** Release-to-draft is the next work, and pillar 2 has no single series-wide command yet.
- **Narrated tutorials only, for now.** Silent operation demos, simulated UI screenshots and music-driven promo films are planned.
- **English narration.** Chinese works but is experimental.
- **Rebuilding takes agent time.** The first episode of a product is the slow one: the kit is built while making it. Later episodes reuse it.
- **Fidelity follows evidence.** With only a recording, sizes are marked "not exactly measured" and the agent tells you which components those are.
- **No music by default.** The agent never adds music of unknown origin. Bring a licensed track, or the film has interface sound only.
- **Follows HyperFrames latest.** Upstream changes can break a render. A weekly CI job runs the example against the latest release.
- **Tested on macOS and Windows.** Linux should work but is untested.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). For a bug, include the output of `df doctor`. Security issues: see [SECURITY.md](SECURITY.md).

## License and credits

Apache-2.0. See [LICENSE](LICENSE).

DemoFoundry is built on [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) by HeyGen, which renders HTML compositions to video. DemoFoundry produces those compositions for one product, again and again.

**Third-party material**

- **DM Sans** (SIL Open Font License 1.1), bundled with the Orchard example. Licence in [`OFL.txt`](skills/demofoundry/examples/orchard/demofoundry/kit/theme/fonts/OFL.txt).
- **Kokoro-82M** (Apache-2.0) voice model. Not distributed here: downloaded to your machine on first use. The Orchard narration was generated with it.
- **HyperFrames**, its upstream skills and headless Chrome are fetched by `npx` at run time and keep their own licences.
