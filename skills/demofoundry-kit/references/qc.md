# QC

The standard follows the evidence. A component often needs several rows.

| Evidence | Prove | How | Precision |
| --- | --- | --- | --- |
| Figma recreation, source | Values and structure survived | Structure test (node ids, artboard size, text, assets); overlay on the recreation, diff 0 | `exact` |
| Screenshot at 100% | Sizes and colours | Measured table within ±0.3 logical px, `solve()`, overlay, diff | `exact` |
| Recording only | Behaviour, states, text, layout | Component beside the same-moment crop at the same scale, row by row; ratio confirmed twice | `behaviour` |

`behaviour` is a pass, not a failure. It means sizes were not measured: an episode using it must say so.

## Every library

1. Markup in proof comes from `ui.py`, through `proof/<lib>.gen.py`. Edit `proof/<lib>.page.html` for specimens and metrics; `<lib>.html` is generated.
2. Anchors are in the table: add a metric with `ANCHOR()` against `ANCHORS`.
3. `proof/gallery.html` shows components bare, to catch broken defaults.
4. Show the gallery to the user and ask what is separate and when it appears. Turn each visual complaint into a new metric.
5. `recheck()` in the console, with the tab in front.
6. `df kit record <lib> --qc pass ...` opens the proof page itself and refuses a pass when a row fails, nothing is shown, nothing is measured for `exact`, or an evidence image is missing. A structure test with no measured rows passes with `--note` saying what was compared.

## Failing

Write what failed. Keep contradictions as failing rows and add them to "Known differences" in `kit/README.md`. Record `--qc fail --failed <n> --note "..."`. In auto mode also run `df episode <ep> fail "<reason>"` and stop.

`--note` also records a pass over a failing row. Use it only when the user agreed to the difference; `df kit check` keeps showing it.

README tick marks go only on what really passed; anything unmeasured says "not measured".

## Changing a used component

Take a before and after fingerprint with `df fingerprint`, in one session, and compare. Search for rules that depend on any base rule you change. Regenerate episodes that use it, and check them.
