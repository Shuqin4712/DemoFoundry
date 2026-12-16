# Getting sources

How each kind of source is obtained and what it is good for. Which source governs which value, and where files go: [evidence.md](evidence.md).

Take sources in this order of trust for looks: product source and Figma, then screenshots, then recordings. Recordings lead for behaviour, order and UI text. Most products need two: one for how it looks, one for how it is used.

## You may collect yourself, or must ask

| Collect without asking | Ask first |
| --- | --- |
| Read the product repo you are installed in | Signing in with a real account, or creating one |
| Open a public URL, or the product on `localhost` | Anything paid: credits, generation, an upgrade |
| Screenshot, read the DOM and computed styles | Anything that sends messages, invites people or changes shared data |
| Run the product locally from its README | Installing a browser extension or granting app access |

Never type a password: ask the user to sign in, then carry on. Use demo or seed data, never a customer's.

## A recording from the user

The best single source for how the product is used.

1. `df recording index <file>` writes `overview.png` and `states.md`.
2. Look at the overview and name each state in `states.md`, with UI text copied exactly.
3. If the recording has speech: `npx hyperframes transcribe <file>`. It says what the user thinks matters; use it for `PRODUCT.md` and the script, not as narration.
4. Crop each state you will rebuild: `df recording crop <file> --t <sec> --name <component>__<state>`.

Ask for a recording at 100% zoom, of one task at a time, ending on the result being used. A recording proves behaviour, never sizes or colours (compression shifts them).

## The product running in a browser

For a web product with a URL, or one you can start locally. Use a browser automation tool: Claude in Chrome, the Claude desktop browser pane, or Playwright (`npx playwright`).

1. Open the page at a known viewport (1440 × 900 is a good default), device scale 2, the film's language as the browser locale (`demofoundry.json` `language`; otherwise the UI may come back in the machine's language) and the colour scheme the films use (light or dark, stated, never left to the system).
2. For each state on the selling point's path: reach it by really operating the UI, then save a PNG to `evidence/<lib>/screenshots/<state>__<note>.png`.
3. Read what pixels cannot give: the DOM text of every label, and computed styles of the parts you will rebuild (font family, size, weight, colours, radii, padding). Save them as JSON next to the screenshot, naming the selector.
4. Record the URL, viewport and date in the evidence README.

A product that draws on a `<canvas>` (whiteboards, editors, maps) has no DOM for its content. Use its own export instead: "Copy as SVG", export to SVG or PNG at 2×. The product's own export is source-grade for shapes, strokes and colours; the DOM still serves for its toolbars and panels.

Computed styles are as good as source for sizes and colours. Screenshots taken this way are exact; screenshots from the user's screen at unknown zoom are not.

## A desktop app

Use computer-use screenshots of the app window, operated through its real UI. Confirm the display scale (a Retina screen is 2×) and record it. Nothing gives computed styles here, so measure screenshots ([measurement.md](measurement.md)).

## Figma

Two routes, with different strengths. Details and the value mapping: [figma.md](figma.md).

| | Figma MCP server (official) | Upstream `figma` skill (REST API) |
| --- | --- | --- |
| Needs | The Figma MCP server connected to the agent (remote, or the desktop app's local server), on a Figma seat that allows it | A personal access token with file read access |
| Gives | Design context for a frame (structure and code, React + Tailwind by default), variables and styles, a screenshot | Component markup, exported assets, design tokens |
| Best for | Reading one frame at a time while rebuilding it | Pulling tokens and assets for a whole file |
| Selection | The desktop server can use what is selected in Figma; the remote server needs a frame link | Frame or file links |

Use whichever the user already has. If neither, ask for frame links plus PNG @2x exports and CSS copied from Dev Mode. Either way, export each state as PNG @2x for the proof diff: Figma's numbers do not always match what renders.

## Product source

The strongest source, and the reason DemoFoundry installs into the product repo.

- **Tokens.** Find the theme: CSS variables, a Tailwind config, a tokens JSON, a theme object. Copy values with the file and commit into `evidence/<lib>/source/`.
- **Components.** Read the component that renders each part on the path: its markup structure, class names, the states it can be in, the exact strings (or the i18n keys and their English values).
- **Fonts and icons.** Take the font files if their licence allows it (see the kit README) and the icon SVGs from the repo.
- **Running it.** If the README says how to run it, run it and capture states in the browser as above. Seed data beats real data.

Never import the product's JS into the kit. The kit rebuilds how the UI looks; the film's timeline drives its states.

## What to write down

For every source, in `kit/evidence/<lib>/README.md`: what it is, where it came from (file and commit, URL and date, recording and second), and which states it shows. The `evidence` of each state in `map.json` points here.
