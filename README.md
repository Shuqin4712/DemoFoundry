<h1 align="center">DemoFoundry</h1>

<p align="center"><b>Your product changes. Your film keeps up.</b></p>

<p align="center">Agent skills for Claude Code and Codex that make product explainer films:<br>30 to 60 seconds that make a product, or one feature of it, understood, shown in its real interface.</p>

<p align="center">
  <a href="https://github.com/Shuqin4712/DemoFoundry/actions/workflows/ci.yml"><img src="https://github.com/Shuqin4712/DemoFoundry/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/Shuqin4712/DemoFoundry/releases"><img src="https://img.shields.io/github/v/release/Shuqin4712/DemoFoundry" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0"></a>
  <a href="https://github.com/heygen-com/hyperframes"><img src="https://img.shields.io/badge/built%20on-HyperFrames-black" alt="HyperFrames"></a>
</p>

<p align="center">
  <img src=".github/assets/frisket-film.gif" alt="A cut of Frisket episode 1: the headline and specimen change style together, the app window builds around them, a slider thickens the letters, saving turns the whole place red, and the style is printed as a row of posters" width="800">
</p>

<p align="center"><sub>A 15-second cut of Frisket episode 1; the film is 28 s, with narration. Every frame is generated from code: no screen recording, no video editor.</sub></p>

<p align="center"><a href="#install">Install</a> · <a href="#use">Use</a> · <a href="#example">Example</a> · <a href="#how-it-works">How it works</a> · <a href="#limitations">Limitations</a> · <a href="README_CN.md">中文</a></p>

## A video is done when it renders. Your product isn't.

Agents can already make a good-looking film about a product. The trouble starts afterwards: the UI is redesigned, a feature ships, and every film you made is out of date. Re-recording a screen, or prompting a one-shot generator again, starts from zero each time.

DemoFoundry treats your explainer films as a codebase. Your UI is rebuilt once as a **product kit** of components. Each selling point is an **episode**: a short program that composes the kit and hangs every click and caption on the word of the narration that names it. When the product changes, you change the kit and regenerate.

| After the first film… | Screen recording + voiceover | One-shot agent video | **DemoFoundry** |
| --- | --- | --- | --- |
| The UI is redesigned | Record every film again | Start over | Change the kit, regenerate the series |
| A feature ships | Record, edit, voice | Start over | A new episode reuses the kit; only what is new is written |
| States you can't reach on camera | Not possible | Screenshots as images | Rebuilt, so any state can be shown |

<p align="center">
  <img src=".github/assets/frisket-redesign.gif" alt="One film playing while a line sweeps across it: the light interface before the redesign on the left, the dark one after it on the right, every movement in step" width="800">
</p>

<p align="center"><sub>One film, before and after a redesign, playing in step: a dark interface, a wider inspector, a renamed tab, a new place around it. Nobody touched the film. The product's values changed in one file, and <code>df regen</code> redrew the series.</sub></p>

## Install

Tell your agent:

> Install the DemoFoundry skills from https://github.com/Shuqin4712/DemoFoundry into this project.

Or run it yourself in your product's repo:

```bash
npx skills add Shuqin4712/DemoFoundry --skill '*'
```

**Requirements:** Node 22+, [uv](https://docs.astral.sh/uv/), and ffmpeg. uv provides Python; HyperFrames and its headless Chrome download on first use. Local narration uses [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), which downloads about 820 MB of models the first time; the agent says so before it starts. The programs themselves and headless Chrome add about 450 MB.

DemoFoundry collects nothing. HyperFrames, which it runs, collects pseudonymous usage data; `npx hyperframes telemetry disable` turns that off.

Skills install at project level, so each product repo pins its own engine version.

## Use

In your product's repo, say:

> Make a tutorial for this product.

The agent sets up a `demofoundry/` folder, checks your tools (`df doctor`), and then asks what it needs to understand the product: a recording, screenshots, a Figma link, the source, or a URL it may open. It writes the selling points to `kit/PRODUCT.md` and draws the product's map before it makes anything: each feature as a path through states of the interface, which it reads first on every later episode (`df kit map`).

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

## Example

[`skills/demofoundry/examples/frisket/`](skills/demofoundry/examples/frisket/) is a complete kit for Frisket, a made-up variable-font tool, with two finished episodes and a redesign to preview on them:

| [01 · Tune](skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/) · 28 s | [02 · Layouts](skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/) · 28 s |
| --- | --- |
| <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/"><img src=".github/assets/frisket-01.jpg" alt="Four saved styles printed as posters" width="400"></a> | <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/"><img src=".github/assets/frisket-02.jpg" alt="A headline overflowing a phone page by 37 px" width="400"></a> |
| Product intro: drag the axes, keep the style, print the poster | Tutorial: test the style in real pages and fix the overflow, reusing the first film's states |

Generate and render them yourself with `df gen` and `df render`; `df regen` also draws both with `kit/variants/night.json`. The [v0.1.0 release](https://github.com/Shuqin4712/DemoFoundry/releases/tag/v0.1.0) has the earlier example. The agent reads this example before building your kit. It copies the patterns, not the look: every product gets its own.

## How it works

```
your product ──► product kit ──► series ──► episode per selling point
                 (built once,    (once)     (each one writes only what is new)
                  changed when
                  the UI does)
```

1. **Product kit** (`demofoundry/kit/`). What the product is for and its selling points (`PRODUCT.md`), what it can do drawn as states of its interface (`map.json`), its colours, fonts, sizes and words (`tokens.json`), and its UI rebuilt as scoped HTML/CSS components, each QC-proven against the evidence.
2. **Series** (`kit/series.py`). Everything the product's films share: the look, derived from the product's own tokens; framing rules; the opening and closing; a small set of named transitions.
3. **Episode** (`episodes/NN-slug/`). One selling point. A script written in teaching order with a "why" for every step; narration aligned word by word; a `gen.py` that composes kit components and outputs a HyperFrames composition. Shots are framed from component geometry, so they stay centred and readable when the kit changes.

Before anything is rendered, `hyperframes check` and `df audit` look for still frames, gaps in the narration, overlaps, off-centre or unreadable shots, and cues that miss their word.

## Three pillars

**1. A kit from real sources, proven faithful.** · *Works today*
The kit is built from your Figma file, source code or a screen recording. Each component passes a QC page against that evidence (to ±0.3 px where the evidence allows), and `df compare` sets the finished film beside the real product. Next: scoring every component against real screenshots with HyperFrames `diff` and `compare`.

**2. Change once, regenerate the series.** · *Works today*
The product's colours, fonts, sizes and words live in one file, `kit/tokens.json`, and everything else reads it. `df regen` redraws every episode and gives each a verdict: unchanged, updated, a shot that moved in so its text stays readable, or narration that says a word the product no longer uses, with the sentences to voice again. A redesign in `kit/variants/` is drawn in the same run beside every film, in step with it, to preview before it ships. Next: re-voicing those sentences in the same run.

**3. From release to episode draft.** · *Planned*
Point the agent at a pull request or a changelog. It finds the changed feature and drafts an episode, which then goes through the same review checkpoints as any other.

HyperFrames renders and checks the pictures. DemoFoundry directs them: one real object of your product carries each film, in a place designed for that product, with a camera computed from the interface's own geometry.

## Why this exists

DemoFoundry grew out of making tutorial videos for a company's product. Each episode took days: record the screen, edit, voice it, and start again whenever the interface changed. A product film made for another tool showed how good a film about software could look, and the question became how to get there without days of work per episode.

An episode came down to an afternoon, and then, as agent skills, a first episode for a product the agent had never seen took about 26 minutes from one paragraph and a URL.

What has been tested, and what has not:

| Claim | Where it stands |
| --- | --- |
| The interface is rebuilt precisely | With screenshots, Figma or the product's own CSS, measured to ±0.3 px where the evidence allows. A screen recording alone proves behaviour, not sizes: those components are marked "not exactly measured" |
| A new voice keeps the film in sync | Tested on the v0.1 worked example: another voice, 15 of 15 cues still on their word, `gen.py` untouched. A changed line of narration is not tested yet |
| You can bring your own narration | Yes: one file per paragraph, or the whole script in one take, named for the paragraphs it covers (`p0-5.wav`). It is cut at its real pauses and aligned word by word |
| A redesign redraws every film | Tested on Frisket's two films (`kit/variants/night.json`: a dark interface, a wider inspector, a renamed tab) and on two test films of another product: one file of design values changed, one `df regen` |

The engine guards a floor: the interface looks like the product, pictures land on their words, everything that must be read can be read, the checks pass. Above that floor the agent designs each product's films its own way: the place, the type, the motion. Two products should not look like one template.

## The four skills

| Skill | Does |
| --- | --- |
| `demofoundry` | The entry point. Sets up the studio, checks your tools, routes every request. Carries the engine. You only ever talk to this one. |
| `demofoundry-kit` | Understands the product, gathers sources, rebuilds the UI as QC-proven components, designs the series. |
| `demofoundry-episode` | Makes one episode: script, voice, visuals, review, publish. |
| `demofoundry-audio` | Narration (your own recording, Kokoro, ElevenLabs, HeyGen), licensed music and interface sound. |

## Limitations

What it is not for:

- **A one-off film.** The first episode of a product is the slow, expensive one: the agent rebuilds the interface as a kit before it can film it. If the film will never be updated, a screen recording is quicker. DemoFoundry pays off from the second film, or the first redesign.
- **Anything without a screen.** It films software interfaces. A physical product, a service or a pure brand story has nothing to rebuild.
- **Adverts and long tutorials.** It makes narrated explainers of 30 to 60 seconds, one selling point each. Silent loops and stills cut from the same episode are planned; longer walkthroughs are untested.

What still takes work:

- **English narration only.** Every voice, your own recording included, is timed word by word by an English transcriber, and the bundled local voice speaks only English. Other languages are not supported yet.
- **Faithful only to the evidence it gets.** Figma or source code gives exact sizes. From a recording alone, sizes are marked "not exactly measured" and the agent names those components. A canvas product (diagrams, maps, drawings) needs its own SVG export for each state; the agent will not imitate a renderer by hand.
- **A redesign that moves things.** Colours, fonts, sizes and words follow by themselves. A control that moves to another place, or a step that no longer exists, is a change to a component or an episode.
- **Changed narration is not re-voiced for you.** `df regen` names the sentences that use a word the product no longer has; voicing them again is a separate step.
- **The camera moves, then holds.** Two camera moves cannot overlap, so films go move, hold, move. There is no motion blur under the 3D camera.
- **The checks cannot see every kind of type.** `df audit` measures text in the page. Text drawn into a canvas or a video has to be checked on frames by eye, and the agent says when it did.
- **Rendering takes minutes.** Each change re-renders the whole film at full quality; there is no quick draft render or cache yet.
- **No music unless you bring it.** The agent uses only a licensed track you register, or a score written in code. Nothing generates music yet.

Not built yet:

- **Pillar 3, release to episode draft.**

Where it runs:

- **Claude Code and Codex.** Other agents that read skills may work; they are untested.
- **macOS and Windows** are tested in CI; Linux should work but is untested.
- **HyperFrames latest.** Upstream changes can break a render. A weekly CI job renders the example against the newest release and opens an issue when it fails.
- **HeyGen voices need a paid HyperFrames plan or an API key.** The local voice and your own recording are free.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). For a bug, include the output of `df doctor`. Security issues: see [SECURITY.md](SECURITY.md).

## License and credits

Apache-2.0. See [LICENSE](LICENSE).

DemoFoundry is built on [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) by HeyGen, which renders HTML compositions to video. DemoFoundry produces those compositions for one product, again and again.

**Third-party material**

- **Roboto Flex** (SIL Open Font License 1.1), cut to Latin and its four user axes, bundled with the Frisket example. Licence in [`OFL.txt`](skills/demofoundry/examples/frisket/demofoundry/kit/theme/fonts/OFL.txt).
- **Kokoro-82M** (Apache-2.0) voice model. Not distributed here: downloaded to your machine on first use. The Frisket narration was generated with it.
- **HyperFrames**, its upstream skills and headless Chrome are fetched by `npx` at run time and keep their own licences.
