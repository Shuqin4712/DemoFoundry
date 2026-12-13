# Figma input

Use Figma's values. Measure pixels only for what Figma cannot express.

## Reading values

Choose by what the user already has; the two routes are compared in [capture.md](capture.md):

1. The official Figma MCP server: per frame, read the design context, the variables and styles, and a screenshot. Rewrite the design context as kit CSS and `ui.py`; never paste its React or Tailwind.
2. The upstream `figma` skill with a read token (`hyperframes figma component`, `asset`, `tokens`).
3. Neither: ask for each state as a frame, exported PNG @2x, with CSS copied from Dev Mode.

Also export each state as PNG @2x into `evidence/<lib>/figma/`. Overlay and diff need it, and Figma's numbers do not always match what renders.

## Mapping

| Figma | CSS | Note |
| --- | --- | --- |
| Frame size, 1x | Logical px | Keep the value |
| Fill, colour style | A colour in `kit/tokens.json`, used as `var(--<prefix>-<name>)` | Name the style as source in the evidence |
| Stroke inside | `outline: W solid C; outline-offset: -W` | |
| Stroke centre | `outline-offset: -W/2` | |
| Stroke outside | `outline-offset: 0` | Can cover adjacent elements |
| Auto layout padding, gap | `padding`, `gap` | Children `flex: 0 0 auto` |
| Fill, Hug | `flex: 1`, no width | |
| Named weight ("Medium") | Number | |
| Letter spacing % | `(% / 100)em` | Relative to font size |
| Letter spacing px | `px / size` em | |
| Line height auto | Measure | Depends on the font, not 1.2 |
| Variants | State classes | One specimen each |

## Still check

Put Figma's values in the table as references, then read the diff. Where it lights up, measure the PNG to see whether Figma or the build is wrong. Compare line breaks: fixed or auto text box width decides them. Exported SVGs often carry padding in the viewBox; rewrite it to the tight box.

Figma does not say what a thing is or when it appears. Two side-by-side layers may be one state. Ask.
