# {{PRODUCT}} kit

The product's UI, rebuilt as code. Only components that really passed QC get a ✅; anything not measured says "not measured".

| Library | Evidence | QC |
| --- | --- | --- |

## Map

`map.json` is what the product can do: each feature as a path through states of its interface, each state a component in one condition with its evidence. `demofoundry kit map` prints it with what is built; read it before planning an episode.

## Tokens

`tokens.json` holds the product's colours, fonts, sizes and words; everything else reads them. To preview a redesign, put only what changes in `variants/<name>.json` and run `demofoundry regen`: every film is drawn again with each redesign beside it.

## Known differences

None yet.

## Fonts

Redistributable fonts go in `theme/fonts/`. List any other font in `.gitignore` and say here how to obtain it.
