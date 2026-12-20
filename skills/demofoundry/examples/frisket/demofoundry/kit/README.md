# Frisket kit

Frisket is made up for the worked example, so its components are its only source: there is no product to measure against, and QC passes by definition. A real kit lists each library with its evidence and what QC compared.

| Library | Evidence | QC |
| --- | --- | --- |
| `frisket` | `ui.py`, `css/frisket.css` (the product's own source) | ✅ by definition |

## Map

`map.json` is what Frisket can do: four features, each a path through states of its interface. `demofoundry kit map` prints it with what is built; read it before planning an episode.

## Tokens

`tokens.json` holds Frisket's colours, fonts, sizes and words, the place its films happen in, and the poster it exports; everything else reads them.

## A redesign, to try

`variants/night.json` redesigns Frisket: a dark interface, an inspector 15 % wider, `Layouts` renamed `Previews`, and the films on a pale paper world so the dark window still reads first. `demofoundry regen` redraws both films with it beside the published ones, music included, and lists the narration to voice again.

## Known differences

None: nothing to differ from.

## Fonts

Roboto Flex (SIL Open Font License, `theme/fonts/OFL.txt`), from github.com/google/fonts `ofl/robotoflex` at commit ea38d57. Cut to Latin and to its four user axes (`opsz`, `wght`, `wdth`, `slnt`): grade and the parametric axes are pinned at their defaults. The licence allows the cut and the name, since Roboto Flex reserves no font name.
