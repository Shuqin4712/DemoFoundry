# The product's map

`kit/map.json` is what the product can do, drawn as its interface: **states** (a component in one condition, on one screen, with its evidence) and **features** (a path through states, each step with the action that leads on). An episode walks the path of one feature. `df kit map` prints it with what is built; read it first whenever you start on this product, before `ui.py` or any episode.

Draw it while understanding the product, beside `PRODUCT.md`, before the first component. It grows with every episode.

## What goes where

| `map.json` (facts the interface shows) | `PRODUCT.md` (understanding) |
| --- | --- |
| Screens, how each is reached | Who uses the product, what for |
| States, each with its component and evidence | Each selling point's problem and why this feature |
| Each feature's path, with UI text exact, and its output | What the user does with the result ("then") |
| Which episodes show a feature, which episode built each state | The product's words and how the narration names things |
| What is seen but not understood (`unknown`) | |

A selling point in `PRODUCT.md` names its feature: `**Feature.** \`test-layouts\` in \`map.json\``. Never write a path or an output in both.

## Format

```json
{"screens":  {"layouts": {"name": "Layouts", "reach": "Layouts in the top bar", "evidence": "rec-02.mp4 0:03"}},
 "states":   {"layouts.phone-over": {"screen": "layouts", "ui": "phone_article", "parts": ["overflow_mark"], "evidence": "shots/phone-over.png", "made_in": "02-layouts"}},
 "features": {"test-layouts": {"name": "Catch overflow before it ships",
                               "path": [["chip.verdicts", "Phone"], ["layouts.phone-over", "drag Width from 62 to 42"], ["layouts.phone-fits", null]],
                               "output": "Every page says Fits; Headline Tight is 860 · 42 · −8 · 96",
                               "episodes": ["02-layouts"]}},
 "unknown":  ["The specimen's size (132 px) is shown; nothing shows how it changes"]}
```

- **State ids** are `<component>.<condition>`: `layouts.phone-over`, `layouts.phone-fits`, `style.updated`. One state is one picture a viewer could point at.
- **`ui`** is the function in `ui.py` that draws it, marked `@component` (from `demofoundry.productmap`). Leave it out until the component exists: the map then shows the state as not built. **`parts`** lists components an episode passes into it (an overflow mark on a phone). **`lib`** is its kit library when the kit has several.
- **`evidence`** is where the state was seen: a screenshot, a recording and second, a Figma node, a source file. A state without one is marked `?` and is not rebuilt until it has one.
- **`made_in`** is the episode that first built the state. Set it when you build; never change it after.
- **Path steps** are `[state, action]`; the action is what the user does to reach the next state, in the UI's exact words, or `null` when the next state follows by itself.

## Drawing it from what is in reach

- **A URL or the running product:** the navigation, menus and dialogs give the screens; each feature you walk gives its states in order. Screenshot each state as its evidence.
- **The product's source:** routes give the screens, component names give candidate `ui` names, UI strings give the exact action words. Source shows what can exist, not what users do: the features still come from the user or the docs.
- **A recording:** each pause on a new picture is a state; note the second as evidence. A recording proves behaviour, not size: those components will be built to `behaviour` precision.

In review mode, show the user the features (`df kit map`) with the selling points and agree them before an episode starts.

## What is checked

`df kit check` fails when the map is wrong: a state on a screen that does not exist, a path through a state that does not exist, an episode that does not exist, or a `gen.py` that draws a component no state names. A state that is not built yet is not wrong: the map shows it as `✗`.

`df kit map --episode <ep>` says what an episode showed: its states and components, new and reused. Put that line in the episode's report.
