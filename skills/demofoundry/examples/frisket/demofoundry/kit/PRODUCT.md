# Frisket

> Frisket is made up for this example, so its kit is its only source and every `evidence` in `map.json` points into `kit/`. In a real product each one names a recording and second, a screenshot, a Figma node, a source file or a URL.
>
> What the interface shows (screens, states, each feature's path and output, evidence) is in `map.json`; `df kit map` prints it. This file says what the map cannot: who, why, and what happens next.

## In one line

A variable-font tool: drag a font's axes until it is the style you want, keep it, test it in real pages, print it.

## Who uses it

Brand and product designers and the front-end developers who set type for a product. They know weights, sizes and CSS, so the films never explain those. A variable font is newer to them: they know it has axes, but they set it by typing numbers and guessing, and they only use the few named styles a foundry ships. They care about type that looks right everywhere it is used, and about handing developers numbers that are exact.

## What they use it for

Load a variable font, drag its axes (weight, width, slant, optical size) and watch the specimen change while they drag. Keep a setting as a named style of their own (`Headline Tight`). Test that style in real layouts (a web article, a phone, a poster) and catch a line that overflows before it ships. Export a specimen poster to put on the wall or send round, and the CSS that sets the style.

## Words

- Product name: **Frisket**, the frame of a hand press that holds the sheet and masks what must not print. Tagline: **Tune the type you have.**
- UI terms, exactly as the product writes them: `Specimen`, `Layouts`, `Axes`, `Weight`, `Width`, `Slant`, `Optical size`, `Save as style`, `New style`, `Save`, `My styles`, `Update style`, `Export poster`, `Export proofs`, `Web article`, `Phone`, `Poster`, `Fits`.
- Axis values and axis tags (`wght`, `wdth`) are shown on screen, never read out: the films show the letters change.
- Styles are named by their name: "Headline Tight", never "the style".
- The font in every film is Roboto Flex, named only where the interface shows it.

## Sources

| Source | Gave | Where |
| --- | --- | --- |
| The kit's components | Every screen, label and state in the films | `kit/ui.py`, `kit/css/frisket.css` |
| Chrome, measuring Roboto Flex | The phone overflow and its fix: "unforgettable" at 68 px, weight 860, slant −8, optical size 96 is 382.7 px wide at width 62 and 345.6 px at width 42, in a 346 px column; the article and the poster fit at both | the films' `gen.py` |
| The kit's authors | Users, problems, what results are used for | This file |

## Selling points

One selling point is one problem a user has, solved by the product. They are listed in the order to make them; the product intro shows the first three in a row, the tutorials go deep on one each.

### 1. Find your style by moving, not by typing numbers

- **Problem.** A variable font holds every weight and width between its extremes, but people set it by typing a number, looking, typing another. Most never leave the few named styles the font ships with.
- **Why this feature.** Each axis is a slider and the specimen redraws while you drag, so you judge the letters, not the numbers.
- **Feature.** `tune-axes` in `map.json`.
- **Then.** The setting is ready to keep as a style.

### 2. Keep it as your own style

- **Problem.** A setting that took ten minutes to find is four numbers nobody wrote down.
- **Why this feature.** Save as style names the four numbers once; the style sits in My styles beside the ones the font shipped with.
- **Feature.** `save-style` in `map.json`.
- **Then.** The style is used in Layouts, on the poster and in the CSS, by name.

### 3. A specimen poster in one click

- **Problem.** Showing a style to a team means a screenshot and a list of numbers in a chat.
- **Why this feature.** Export poster sets the style as a printed specimen: its name, its four axes as the sliders that set them, its alphabet.
- **Feature.** `export-poster` in `map.json`.
- **Then.** The poster goes on the wall or round the team, and everyone sets type with the same four numbers.

### 4. Catch overflow before it ships

- **Problem.** A headline style that looks right on a specimen can run off a phone: one long word wider than the column.
- **Why this feature.** Layouts sets the style in real pages at their real widths and says, per page, whether it fits and by how many pixels it does not.
- **Feature.** `test-layouts` in `map.json`.
- **Then.** The fixed style is updated once, and the proofs go to review with every page fitting.

## Not understood yet

In `map.json`, under `unknown`.
