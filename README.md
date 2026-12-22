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

<p align="center"><a href="#install">Install</a> · <a href="#use">Use</a> · <a href="#example">Example</a> · <a href="#limitations">Limitations</a> · <a href="README_CN.md">中文</a></p>

## A video is done when it renders. Your product isn't.

Agents can already make a good-looking film about a product. The trouble starts afterwards: the UI is redesigned, a feature ships, and every film you made is out of date. Re-recording a screen, or prompting a one-shot generator again, starts from zero each time.

DemoFoundry rebuilds your interface in code once and makes every film from it. When the product changes, you change that one copy and regenerate.

| After the first film… | Screen recording + voiceover | One-shot agent video | **DemoFoundry** |
| --- | --- | --- | --- |
| The UI is redesigned | Record every film again | Start over | Update the interface once, regenerate every film |
| A feature ships | Record, edit, voice | Start over | A new film reuses the interface you already have |
| States you can't reach on camera | Not possible | Screenshots as images | Rebuilt, so any state can be shown |

<p align="center">
  <img src=".github/assets/frisket-redesign.gif" alt="One film playing while a line sweeps across it: the light interface before the redesign on the left, the dark one after it on the right, every movement in step" width="800">
</p>

<p align="center"><sub>One film, before and after a redesign, playing in step. Nobody touched the film: the product's colours, sizes and labels changed in one file, and it was regenerated.</sub></p>

## Install

Tell your agent:

> Install the DemoFoundry skills from https://github.com/Shuqin4712/DemoFoundry into this project.

Or run it yourself in your product's repo:

```bash
npx skills add Shuqin4712/DemoFoundry --skill '*'
```

**Requirements:** Node 22+, [uv](https://docs.astral.sh/uv/) and ffmpeg. The rest downloads on first use: about 450 MB, plus 820 MB of models if you use the free local voice.

DemoFoundry collects nothing. HyperFrames, which it runs, collects pseudonymous usage data; `npx hyperframes telemetry disable` turns that off.

## Use

In your product's repo, say:

> Make a tutorial for this product.

The agent asks for what it needs to know the product: a recording, screenshots, a Figma link, the source, or a URL it may open. Then you choose how to work:

- **Review (default).** It stops for your OK on the script, the voice and the finished film, and on the look the first time.
- **Auto.** "Just make it." It goes straight to a finished film and stops only if something is missing or fails a check.

Give feedback in plain words ("slow down here", "use a 3D transition into the settings"). Nothing is published without your approval.

For the voice, use your own recording, the free local one, or your ElevenLabs or HeyGen account.

## What you get

For each film:

| File | What |
| --- | --- |
| `<episode>.mp4` | The film, 1080p |
| `<episode>.srt` | Subtitles, from the same word timings the picture uses |
| `<episode>-cover.png` | A cover designed for your product |
| `<episode>-clip.mp4` / `.gif` | The best moment, for social posts and READMEs |
| `copy.md` | Title, description, chapters and tags |

The film's source stays in your repo, so you can change it and render again.

## Example

[`skills/demofoundry/examples/frisket/`](skills/demofoundry/examples/frisket/) has two films for Frisket, a made-up variable-font tool, with all their source:

| [01 · Tune](skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/) · 28 s | [02 · Layouts](skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/) · 28 s |
| --- | --- |
| <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/"><img src=".github/assets/frisket-01.jpg" alt="Four saved styles printed as posters" width="400"></a> | <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/"><img src=".github/assets/frisket-02.jpg" alt="A headline overflowing a phone page by 37 px" width="400"></a> |
| Product intro: drag the axes, keep the style, print the poster | Tutorial: test the style in real pages and fix the overflow, reusing the first film's states |

Your films will not look like these. The agent designs the setting, type and motion for each product.

## Why this exists

I was making tutorial videos for a company's product. Each one took days of recording, editing and voicing, and started over whenever the interface changed. With DemoFoundry, the first film for a product the agent had never seen took about 26 minutes, from one paragraph and a URL.

## Limitations

- Narration is English only for now.
- It makes short narrated films about software, not adverts or long courses.
- New colours, sizes and labels carry over by themselves. If a redesign moves things around, the agent has to update the films too.
- Tested on macOS and Windows, not yet on Linux.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). For a bug, include the output of `df doctor`. Security issues: see [SECURITY.md](SECURITY.md).

## License and credits

Apache-2.0. See [LICENSE](LICENSE).

Built on [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) by HeyGen, which renders HTML to video.

The Frisket example uses [Roboto Flex](skills/demofoundry/examples/frisket/demofoundry/kit/theme/fonts/OFL.txt) (SIL Open Font License 1.1) and was narrated with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0).
