# Components

## Drawn content in a canvas product

Everything the film shows is rebuilt as components, so it stays programmable: states the recording never reached, a product change regenerated instead of recaptured. Screenshots are evidence, never the picture.

One kind of content is the exception in how it is rebuilt, not in being rebuilt: what a canvas product draws (shapes, strokes, diagrams, maps). Never imitate the product's renderer by hand; a redrawn hand-drawn stroke or a guessed arrowhead is where a film stops looking like the product. Take the product's own vector export for each state ("Copy as SVG", export to SVG) and put that SVG in the component; animate between states (reveal, crossfade, mask, moving whole elements) rather than drawing in its style. The SVG is still code: elements can be moved, recoloured and revealed. Give each element its own `<g id>`, and replace its colours with the tokens' variables, so a theme flip reaches the drawing too; take the dark values from a dark export, never by inverting.

A rebuilt part is done only when `df compare` shows it beside the product in the same state and nobody can tell them apart at film size.

## Tokens: one place a redesign changes

`kit/tokens.json` holds the product's colours, fonts, sizes and words, and the colours of the place its films happen in. Fill it first, from evidence: the product's own design tokens, Figma variables, or values measured for QC. Everything else reads it:

- CSS: `var(--<prefix>-accent)`, `var(--<prefix>-font-ui)`, `var(--<prefix>-col-w)`. `df gen` writes `tokens.css` from the file. No literal colour or repeated size in the kit's CSS: `df kit check` names every typed hex, `rgb()` or `hsl()`, a `var(--x, #fff)` fallback too. A colour with alpha is `color-mix(in srgb, var(--<prefix>-shadow) 30%, transparent)`.
- `ui.py` and geometry: `T = tokens.load(<kit folder>)`, `T.size('col_w')`, `T.text('review')`. Derive boxes from sizes; never type a number the CSS also has.
- The series and the episodes: `T.color('accent')`, `T.rgba('accent', .4)`, `T.font('ui')`, `T.text('review')`. The cursor, key caps, worlds and cover read tokens too.

Pages the product shows that belong to someone else (a website in a preview, an embedded document, a phone mock-up) take tokens of their own, never the interface's: when the product turns dark, the page it is testing does not.

Then a redesign is an edit to that file, and `df regen` redraws the series and says which shots and which narration need a look. To see a redesign before it ships, put only what changes in `kit/variants/<name>.json` and run `df regen`: it redraws the published films and draws the redesign beside each one in the same run, frame for frame on the same clock, with the same narration and music (`--variant <name>` for that redesign alone). Test every kit this way once, with a dark or light flip and a 15 % wider main component. What breaks was written twice.

## From Figma recreation or product source

Keep the values. Put the CSS under one scope with `df kit scope <in.css> kit/css/<lib>.css --scope .<prefix>-<lib>`, drop the JS, turn interaction into classes, and write the markup into `ui.py`. Keep node ids in comments as sources. Scale with a wrapper `transform: scale()`, not rewritten values.

## CSS

- Class names carry the kit prefix; selectors are scoped.
- Unit: 1x logical px. Only screenshot-built components use the `--<prefix>-u` scale contract: `calc(<value>px * var(--<prefix>-u))`, radii and border widths too.
- Borders: `outline` with negative `outline-offset`, drawn inside the box. Flex children: `flex: 0 0 auto`. Letter spacing in `em`.
- Values that differ by type sit under a type class, never as a global default.
- Beside each constant give the value and source. Mark measurements from a recording "approximate", and deliberate changes "deliberate, not measured".
- Colours live in `kit/tokens.json`; note their sample source in the library's evidence. Merge colours of one meaning within 3/255.
- Strip `left`, `top`, `width`, `height` and `opacity: 0` when lifting styles from a scene.
- Fonts: confirm the component really uses the product font. Put `@font-face` and the base type every library shares in `theme/base.css`, which each proof page loads first; link it in the series too, and repeat the `@font-face` in the series' own style. HyperFrames reads font faces only from a composition's inline `<style>`: a face declared only in a linked file is invisible to it, and a family Google Fonts also serves is then swapped for Google's static instances, so a variable font silently keeps its weights and loses every other axis. Redistributable fonts go in `theme/fonts/`; otherwise gitignore them and say how to get them.

- Icons: use the product's own SVG when you have source or Figma. From a recording alone, crop each icon from a sharp frame into `kit/icons/` and say so in the evidence. Never draw a stand-in glyph and call it rebuilt.

## The window's parts

Build the main window as parts that sit side by side, never one over another: a sidebar that starts under the top bar, not behind it. The audit measures the parts as the interface, and two parts that overlap in the layout read as a collision in every frame.

## `ui.py`

One Python function per component: arguments in, HTML out.

- Child ids are `<instance id>-<part>`. The timeline finds elements by id.
- Computation stays here: list height from rows, slider position from value, layered states switched with `tl.set`.
- When covering other elements is real product behaviour (menus, popovers), add `data-layout-ignore` in the function.
- The docstring names the evidence and second, child ids and states.

## Anchors

An anchor is a named point on a component: a button centre, a menu row, a wire end. Cursors, wires and highlights attach to anchors.

Keep them in `ui.py` beside the component, relative to its top-left, in 1x px. Comment the derivation ("padding 4 + Edit 70 + gap 4 + menu key 60"), not only the result. Anchors are checked in proof with `ANCHOR()`.

## Depth

Exploded views and 3D camera moves need to know what sits on what. A flat rebuild cannot be pulled apart, so mark depth as you build.

Put `data-depth="<n>"` on each separable part. Keep the numbers few and stable across the product:

| Depth | Part |
| --- | --- |
| 0 | App ground, canvas |
| 1 | Main surfaces: panels, sidebars, cards |
| 2 | Content on those surfaces |
| 3 | Controls: buttons, inputs |
| 4 | Floating: menus, popovers, toasts |

A recording does not show the real structure, so this is a sensible reading of it, not a measurement. It must not change how the component looks at rest.

## Lifting markup from the product's DOM

Markup copied from the running product brings things a film must not carry:

- Screen-reader-only text (headings and labels hidden with a `sr-only` / visually-hidden class): drop it. Checks read it as text on screen.
- Font families the shot never shows (fallbacks, other scripts, a code font): drop them from the kit's CSS, or `df check` fails on fonts it cannot load.
- Viewport media queries: the proof page and the film are wider than a laptop. Keep only the rules for the viewport you captured at.
- Product JS hooks (`data-*` state, event attributes): drop them; state is a class the timeline sets.

