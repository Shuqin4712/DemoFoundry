<h1 align="center">DemoFoundry</h1>

<p align="center"><b>产品改了，片子跟着改。</b></p>

<p align="center">一组给 Claude Code 和 Codex 用的 agent skill，用来做产品讲解片：<br>30 到 60 秒，用产品真实的界面，让人看懂一个产品或它的一个功能。</p>

<p align="center">
  <a href="https://github.com/Shuqin4712/DemoFoundry/actions/workflows/ci.yml"><img src="https://github.com/Shuqin4712/DemoFoundry/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/Shuqin4712/DemoFoundry/releases"><img src="https://img.shields.io/github/v/release/Shuqin4712/DemoFoundry" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0"></a>
  <a href="https://github.com/heygen-com/hyperframes"><img src="https://img.shields.io/badge/built%20on-HyperFrames-black" alt="HyperFrames"></a>
</p>

<p align="center">
  <img src=".github/assets/frisket-film.gif" alt="Frisket 第一集的精剪：标题和样张一起变换字形，窗口围着样张搭起来，拖动滑条字就变粗，保存时整个场景翻成红色，最后印出一组海报" width="800">
</p>

<p align="center"><sub>Frisket 示例第一集的精剪，原片 28 秒，带旁白。每一帧都由代码生成：没有录屏，也没用剪辑软件。</sub></p>

<p align="center"><a href="#安装">安装</a> · <a href="#怎么用">怎么用</a> · <a href="#示例">示例</a> · <a href="#限制">限制</a> · <a href="README.md">English</a></p>

## 视频渲染完就定型了，产品不会

让 agent 做一支好看的产品片，现在已经不难。麻烦在之后：界面改版、功能上线，做过的片子全部过时。重新录屏，或者再让一次性生成器跑一遍，每次都从零开始。

DemoFoundry 用代码把你的界面重建一次，之后每支片子都从它做出来。产品变了，改这一份，重新生成就行。

| 第一支片子之后…… | 录屏 + 配音 | 一次性的 agent 视频 | **DemoFoundry** |
| --- | --- | --- | --- |
| 界面改版 | 每支片子重录 | 从头再做 | 界面改一次，所有片子重新生成 |
| 新功能上线 | 录屏、剪辑、配音 | 从头再做 | 新片子直接用已经建好的界面 |
| 录不到的状态 | 做不到 | 截图当图片贴 | 界面是重建的，任何状态都能摆出来 |

<p align="center">
  <img src=".github/assets/frisket-redesign.gif" alt="同一支片子正在播放，一条分界线左右扫过：左边是改版前的浅色界面，右边是改版后的深色界面，两边动作完全同步" width="800">
</p>

<p align="center"><sub>同一支片子，产品改版前后同步播放。没有人动过片子：只在一个文件里改了产品的颜色、尺寸和文字，然后重新生成。</sub></p>

## 安装

对你的 agent 说：

> 把 https://github.com/Shuqin4712/DemoFoundry 的 DemoFoundry skill 装到这个项目里。

或者在产品仓库里自己运行：

```bash
npx skills add Shuqin4712/DemoFoundry --skill '*'
```

**需要：** Node 22+、[uv](https://docs.astral.sh/uv/)、ffmpeg。其余的第一次使用时自动下载，约 450 MB；如果用免费的本地配音，再加 820 MB 模型。

DemoFoundry 不收集任何数据。它调用的 HyperFrames 会收集匿名编号的使用数据，用 `npx hyperframes telemetry disable` 可以关闭。

## 怎么用

在产品仓库里说：

> 给这个产品做一集教程。

agent 会先向你要了解产品的材料：录屏、截图、Figma 链接、源码，或者一个它可以打开的网址。然后你选一种方式：

- **审阅（默认）。** 讲稿、配音、成片各停一次等你确认；第一次还会让你确认整体风格。
- **Auto。** 「直接做吧」。一路做到成片，只有缺材料或检查没过时才停。

有意见直接用大白话说（「这里放慢」「进设置页时换成 3D 转场」）。没有你点头，不会发布。

配音可以用你自己的录音、免费的本地配音，或你自己的 ElevenLabs、HeyGen 账号。

## 产出

每支片子你会拿到：

| 文件 | 内容 |
| --- | --- |
| `<episode>.mp4` | 成片，1080p |
| `<episode>.srt` | 字幕，和画面用同一份逐词时间 |
| `<episode>-cover.png` | 按你的产品设计的封面 |
| `<episode>-clip.mp4` / `.gif` | 最精彩的一段，用于社媒和 README |
| `copy.md` | 标题、简介、章节、标签 |

片子的源码留在你的仓库里，随时可以改了重新渲染。

## 示例

[`skills/demofoundry/examples/frisket/`](skills/demofoundry/examples/frisket/) 里有两支片子和它们的全部源码，讲的是虚构的可变字体工具 Frisket：

| [01 · 调字](skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/) · 28 秒 | [02 · 版式测试](skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/) · 28 秒 |
| --- | --- |
| <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/"><img src=".github/assets/frisket-01.jpg" alt="四张样式海报" width="400"></a> | <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/"><img src=".github/assets/frisket-02.jpg" alt="手机页面里的标题超出 37 像素" width="400"></a> |
| 产品介绍：拖字轴、存成自己的样式、一键导出海报 | 教程：在真实页面里测试样式、修好溢出，复用第一集的状态 |

你的片子不会长成这样：场景、字体和动效，agent 会为每个产品单独设计。

## 为什么做这个

我当时在给一家公司的产品做教程视频，每支都要花好几天录屏、剪辑、配音，界面一改又得重来。用 DemoFoundry 给一个 agent 从没见过的产品做第一支片子，只用一段话加一个网址，大约 26 分钟。

## 限制

- 旁白目前只支持英文。
- 适合做讲软件的、带旁白的短片，不适合做广告或长课程。
- 改颜色、尺寸、文字，片子会自动跟上；如果改版挪动了布局，agent 还要去改片子。
- 在 macOS 和 Windows 上测试过，Linux 还没有。

## 参与贡献

欢迎提 issue 和 pull request，见 [CONTRIBUTING.md](CONTRIBUTING.md)。报 bug 请附上 `df doctor` 的输出。安全问题见 [SECURITY.md](SECURITY.md)。

## 许可与致谢

Apache-2.0，见 [LICENSE](LICENSE)。

基于 HeyGen 的 [HyperFrames](https://github.com/heygen-com/hyperframes)（Apache-2.0），它把 HTML 渲染成视频。

Frisket 示例使用 [Roboto Flex](skills/demofoundry/examples/frisket/demofoundry/kit/theme/fonts/OFL.txt) 字体（SIL Open Font License 1.1），旁白由 [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)（Apache-2.0）生成。
