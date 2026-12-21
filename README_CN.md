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

<p align="center"><a href="#安装">安装</a> · <a href="#怎么用">怎么用</a> · <a href="#示例">示例</a> · <a href="#原理">原理</a> · <a href="#限制">限制</a> · <a href="README.md">English</a></p>

## 视频渲染完就定型了，产品不会

让 agent 做一支好看的产品片，现在已经不难。麻烦在之后：界面改版、功能上线，做过的片子全部过时。重新录屏，或者再让一次性生成器跑一遍，每次都从零开始。

DemoFoundry 把产品讲解片当成一个代码库来维护。界面一次性重建成**产品包**里的组件；每个卖点是一**集**：一段组合产品包的小程序，每次点击和每条字幕都挂在旁白里说到它的那个词上。产品变了，改产品包，重新生成。

| 第一支片子之后…… | 录屏 + 配音 | 一次性的 agent 视频 | **DemoFoundry** |
| --- | --- | --- | --- |
| 界面改版 | 每支片子重录 | 从头再做 | 改产品包，整个系列重新生成 |
| 新功能上线 | 录屏、剪辑、配音 | 从头再做 | 新的一集复用产品包，只写新的部分 |
| 录不到的状态 | 做不到 | 截图当图片贴 | 界面是重建的，任何状态都能摆出来 |

<p align="center">
  <img src=".github/assets/frisket-redesign.gif" alt="同一支片子正在播放，一条分界线左右扫过：左边是改版前的浅色界面，右边是改版后的深色界面，两边动作完全同步" width="800">
</p>

<p align="center"><sub>同一支片子，产品改版前后同步播放：深色界面、更宽的右侧面板、改了名的标签页，连场景也换了。没有人动过片子，只在一个文件里改了产品的设计值，<code>df regen</code> 就重画了整个系列。</sub></p>

## 安装

对你的 agent 说：

> 把 https://github.com/Shuqin4712/DemoFoundry 的 DemoFoundry skill 装到这个项目里。

或者在产品仓库里自己运行：

```bash
npx skills add Shuqin4712/DemoFoundry --skill '*'
```

**需要：** Node 22+、[uv](https://docs.astral.sh/uv/)、ffmpeg。Python 由 uv 提供；HyperFrames 和它用的无头 Chrome 在第一次使用时自动下载。本地配音用 [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M)，第一次需下载约 820 MB 模型，agent 会先告诉你。另外，程序本身和无头 Chrome 约 450 MB。

DemoFoundry 不收集任何数据。它调用的 HyperFrames 会收集匿名编号的使用数据，用 `npx hyperframes telemetry disable` 可以关闭。

skill 装在项目级，每个产品仓库锁定自己的引擎版本。

## 怎么用

在产品仓库里说：

> 给这个产品做一集教程。

agent 会建一个 `demofoundry/` 目录、检查工具（`df doctor`），然后先要了解产品需要的材料：录屏、截图、Figma 链接、源码，或者一个它可以打开的网址。动手之前，它会把卖点写进 `kit/PRODUCT.md`，并画出产品的功能地图：每个功能是界面上一串状态连成的路径。之后每做一集，它都先读这张图（`df kit map`）。

每一集由你选模式：

- **卡点审阅（默认）。** agent 在三处停下来等你确认：讲稿、配音、成片。第一集多一处：系列的视觉定调。
- **Auto。** 「直接做吧」。agent 从素材一路做到渲染好的成片和预览，只在不得不停时停下：某个卖点没有来源、组件过不了质检、某项检查过不去。

两种模式下，发布都要等你点头。之后直接用大白话提意见（「这里放慢」「进设置页时换成 3D 转场」），agent 改生成器再重新渲染。

## 产出

每一集最后落在 `episodes/<NN>-<slug>/publish/`：

| 文件 | 内容 |
| --- | --- |
| `<episode>.mp4` | 成片，1080p |
| `<episode>.srt` | 字幕，和画面用同一份逐词时间 |
| `<episode>-cover.png` | 按你的产品设计的封面 |
| `<episode>-clip.mp4` / `.gif` | 最精彩的一段，用于社媒和 README |
| `copy.md` | 标题、简介、章节、标签 |

旁边保留着 HyperFrames 工程和这一集的 `gen.py`，片子随时可改、可重新生成。

## 示例

[`skills/demofoundry/examples/frisket/`](skills/demofoundry/examples/frisket/) 是虚构可变字体工具 Frisket 的完整产品包，带两集成片和一个可以套在上面预览的改版：

| [01 · 调字](skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/) · 28 秒 | [02 · 版式测试](skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/) · 28 秒 |
| --- | --- |
| <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/01-tune/"><img src=".github/assets/frisket-01.jpg" alt="四张样式海报" width="400"></a> | <a href="skills/demofoundry/examples/frisket/demofoundry/episodes/02-layouts/"><img src=".github/assets/frisket-02.jpg" alt="手机页面里的标题超出 37 像素" width="400"></a> |
| 产品介绍：拖字轴、存成自己的样式、一键导出海报 | 教程：在真实页面里测试样式、修好溢出，复用第一集的状态 |

用 `df gen` 和 `df render` 可以自己生成这两集；`df regen` 还会用 `kit/variants/night.json` 把两集都重画一遍。[v0.1.0 release](https://github.com/Shuqin4712/DemoFoundry/releases/tag/v0.1.0) 里是之前的示例。agent 在建你的产品包之前会先读它。学的是做法，不是外观：每个产品都有自己的样子。

## 原理

```
你的产品 ──► 产品包 ──► 系列 ──► 每个卖点一集
            （建一次，  （定一次）  （每集只写新的部分）
             界面变了
             就改它）
```

1. **产品包**（`demofoundry/kit/`）。产品是做什么的、有哪些卖点（`PRODUCT.md`），它能做什么、画成界面状态的功能地图（`map.json`），产品的颜色、字体、尺寸和界面文字（`tokens.json`），以及重建成带作用域的 HTML/CSS 组件的界面，每个组件都要过质检页，和证据比对。
2. **系列**（`kit/series.py`）。这个产品所有片子共用的东西：从产品自己的设计 token 推出的外观、取景规则、片头片尾、一小组有名字的转场。
3. **一集**（`episodes/NN-slug/`）。一个卖点。讲稿按教学顺序写，每一步都写明为什么；旁白逐词对齐；`gen.py` 在系列上组合产品包里的组件，输出 HyperFrames 合成。镜头按组件几何取景，产品包变了仍然居中、看得清。

渲染之前，`hyperframes check` 和 `df audit` 会检查：画面停滞、旁白空档、元素重叠、镜头偏心或字太小、该落在某个词上的事件没落上。

## 三根支柱

**1. 产品包取自真实来源，并证明它忠实。** · *已能用*
产品包从你的 Figma、源码或录屏建出来。每个组件都要过一张对照证据的验收页（证据允许时精确到 ±0.3 px），`df compare` 把成片和真实产品并排对比。下一步：用 HyperFrames `diff` 和 `compare` 把每个组件和真实截图逐个打分。

**2. 改一处，整个系列重新生成。** · *已能用*
产品的颜色、字体、尺寸和界面文字只写在 `kit/tokens.json` 一个文件里，其他地方都从它读取。`df regen` 重画每一集，并逐集给出结论：没变、已更新、某个镜头为了让文字可读而推近了，或者旁白还在说产品已经不用的词，并列出要重录的句子。放在 `kit/variants/` 里的改版会在同一次运行里画在每支片子旁边，和原片逐帧对齐，上线前先预览。下一步：同一条命令里直接重录这些句子。

**3. 从发布到单集草稿。** · *计划中*
把一个 PR 或一份 changelog 交给 agent，它找到改动的功能，起草一集，然后和其他集一样走审阅卡点。

渲染和检查由 HyperFrames 完成，DemoFoundry 负责导演：每支片子由产品里的一个真实物件贯穿始终，发生在专为这个产品设计的场景里，镜头由界面自身的几何算出来。

## 为什么做这个

DemoFoundry 起源于给一家公司的产品做教程视频。那时每一集要好几天：录屏、剪辑、配音，界面一改又得重来。另一款工具的产品片让人看到，讲软件的片子可以好看得多；问题就变成了，怎样不用每集花好几天也能做到。

后来一集缩短到一个下午。做成 agent skill 之后，给一个 agent 从没见过的产品做第一集，只用一段话加一个网址，大约 26 分钟。

哪些已经验证，哪些还没有：

| 说法 | 现状 |
| --- | --- |
| 精准还原界面 | 有截图、Figma 或产品自己的 CSS 时，在证据允许的地方测量到 ±0.3 px。只有录屏时，只能证明行为对，尺寸会标为「未精确测量」 |
| 换配音，画面仍然对齐 | 在 v0.1 的示例上验证过：换了一个声音，15 个卡点全部仍在各自的词上，`gen.py` 没动。改一句台词还没测试 |
| 可以用自己的配音 | 可以。每段录一个文件，或者一口气录完整篇讲稿、按它包含的段落命名（`p0-5.wav`）。会在真实停顿处切开，逐词对齐 |
| 一次改版，重画所有片子 | 在 Frisket 的两支片子（`kit/variants/night.json`：深色界面、更宽的检查器、改名的标签页）和另一个产品的两支测试片上验证过：改一个设计值文件，跑一次 `df regen` |

引擎只守底线：界面和产品一致，画面落在旁白的词上，该看清的字都看得清，检查全部通过。底线之上，由 agent 为每个产品自己设计片子：场景、字、动效。两个产品的片子不该像同一个模板出来的。

## 四个 skill

| skill | 做什么 |
| --- | --- |
| `demofoundry` | 入口。初始化工作室、检查工具、分派所有请求，引擎也在这里。你只需要和它说话。 |
| `demofoundry-kit` | 理解产品、收集来源、把界面重建成过了质检的组件、设计系列。 |
| `demofoundry-episode` | 做一集：讲稿、配音、画面、审阅、发布。 |
| `demofoundry-audio` | 旁白（你自己录的、Kokoro、ElevenLabs、HeyGen）、有授权的音乐、界面音效。 |

## 限制

不适合做什么：

- **只做一次、不会再改的片子。** 一个产品的第一集最慢也最贵：agent 要先把界面重建成产品包，才能开拍。片子如果永远不更新，录屏更快。DemoFoundry 从第二支片子、或第一次改版起才划算。
- **没有界面的东西。** 它拍的是软件界面。实体产品、服务或纯品牌故事没有可重建的东西。
- **广告和长教程。** 它做 30 到 60 秒、带旁白的讲解片，一集讲一个卖点。从同一集剪出无声循环和静帧在计划中；更长的完整教程没有试过。

还要花功夫的地方：

- **旁白只支持英文。** 每种配音（包括你自己的录音）都要用英文转写模型逐词对时，自带的本地配音也只会说英文。其他语言暂不支持。
- **还原精度取决于给它的证据。** 有 Figma 或源码，尺寸是精确的；只有录屏时，尺寸会标为「未精确测量」，agent 会说明是哪些组件。画布类产品（图表、地图、绘图）需要每个状态各导出一份 SVG；agent 不会手工模仿产品的渲染。
- **挪动位置的改版。** 颜色、字体、尺寸和文字会自动跟上；控件换了位置，或某个步骤没有了，需要改组件或那一集。
- **旁白改了不会自动重配。** `df regen` 会指出哪些句子用了产品已经不用的词；重新配音是另一步。
- **镜头走一段、停一下。** 两次镜头运动不能重叠，所以片子是动、停、动；3D 镜头下没有运动模糊。
- **检查看不到所有文字。** `df audit` 只量页面里的文字；画进 canvas 或视频里的字要逐帧用眼睛看，agent 会说明自己查过。
- **渲染要几分钟。** 每次改动都按最终画质重渲整支片子；还没有快速草稿渲染或缓存。
- **不自带音乐。** agent 只用你登记过授权的曲子，或用代码写出来的配乐；目前还不能自动生成音乐。

还没做的：

- **支柱 3：从发布到分集草稿。**

运行环境：

- **Claude Code 和 Codex。** 其他能读 skill 的 agent 也许可用，但没有测试过。
- **macOS 和 Windows** 在 CI 上测试；Linux 理论上可用，但未测试。
- **跟随 HyperFrames 最新版。** 上游改动可能导致渲染出错；CI 每周用最新版渲染一遍示例，失败时自动开 issue。
- **HeyGen 配音需要 HyperFrames 付费套餐或 API key。** 本地配音和你自己的录音免费。

## 参与贡献

欢迎提 issue 和 pull request，见 [CONTRIBUTING.md](CONTRIBUTING.md)。报 bug 请附上 `df doctor` 的输出。安全问题见 [SECURITY.md](SECURITY.md)。

## 许可与致谢

Apache-2.0，见 [LICENSE](LICENSE)。

DemoFoundry 架在 HeyGen 的 [HyperFrames](https://github.com/heygen-com/hyperframes)（Apache-2.0）上：HyperFrames 把 HTML 合成渲染成视频，DemoFoundry 负责为一个产品持续地生产这些合成。

**第三方内容**

- **Roboto Flex**（SIL Open Font License 1.1），裁剪为拉丁字符和四个用户轴，随 Frisket 示例分发。许可见 [`OFL.txt`](skills/demofoundry/examples/frisket/demofoundry/kit/theme/fonts/OFL.txt)。
- **Kokoro-82M**（Apache-2.0）配音模型。本仓库不分发，第一次使用时下载到你的电脑上。Frisket 的旁白就是用它生成的。
- **HyperFrames**、它的上游 skill 和无头 Chrome 在运行时由 `npx` 获取，各自适用其许可。
