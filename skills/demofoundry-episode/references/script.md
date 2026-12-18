# Message and script

One stage: set the message, then write the script. The user approves both together at the `script` checkpoint. `df episode <ep> approve script` refuses while any `<placeholder>` is left in `SCRIPT.md`. For general story craft, read upstream `hyperframes/references/story.md` §1, §3 and §8.

A flat picture is fixed here, by giving the beat an event or cutting it. It is never fixed later by adding camera moves.

## Understand the recording

```bash
df recording index <recording.mp4>
```

The command writes `overview.png` and `states.md`. Look at the overview and name each state, copying UI text word for word. If the recording has speech, `npx hyperframes transcribe <recording>` gives raw material, not narration. Check what evidence already exists before asking for more.

The recording gives the order of actions and the UI states. It does not give the film. Its pace, waits and mistakes never reach the film.

## Teaching order, not recording order

A recording shows the order things happened in. A tutorial goes in the order a viewer needs to understand them. This is the order to think in, not five paragraphs to fill:

1. **Problem.** What goes wrong or is slow without the feature, on screen, in a few seconds. A viewer recognises a problem much faster than they learn a fix; once it is recognised, move on.
2. **Why this feature.** Why this is the way to solve it, when the picture does not already make it plain.
3. **The fewest steps.** Only the steps on the selling point's path.
4. **What you get.** The output, held long enough to read.
5. **What you do with it.** Where the result goes next. The film ends here, not on the last click.

These come straight from the selling point in `kit/PRODUCT.md` (problem, why this feature, then) and its feature in `kit/map.json` (path, output).

A stage the picture already proves gets no narration: the result on screen is "what you get", the next screen is "then". Never close a stage with a line that sums up what was just seen ("All three layouts now fit, with one style."): it repeats the picture, and it is the line that sounds most written by a machine.

Each row of the narration table says **why** it is there: what the viewer understands after it that they did not before. A row whose why is "the recording did this next" is cut or moved.

| Recording order (wrong) | Teaching order (right) |
| --- | --- |
| Opens the app, clicks the toolbar, browses the sidebar, then reaches the feature | Starts on the problem the feature solves; the toolbar appears only if the viewer must click it |
| Shows every option in a panel because the recording scrolled past them | Shows the one option the path uses; the rest stay off screen or out of focus |
| Ends when the recording ends, on a toast | Ends where the result is used: the reviewer picks up the card, the image lands in the layout |

**Density** is what the viewer learns per second: how many things change on screen, and what each change tells them. It is not words per second. Adding words dilutes it: one idea said in two sentences takes twice the time and teaches the same. Every line of narration is about what is on screen while it is said, and nothing on screen waits for words. One film still carries one message, but a message can pay off more than once: the same feature used on two or three different inputs, each with its own visible result, teaches more in 40 seconds than one input walked through slowly. If the film spends longer on the problem than on the results, it is upside down.

## Message

Fill the top of `SCRIPT.md`.

**The message is one line, in the viewer's words.** For example, "Fix one detail without losing the shot." Every step on screen should support it; a step that does not is cut.

**The audience** says what the viewer already knows; never re-teach it. **The angle** is the one real task that proves the feature.

Start from the episode's selling point in `kit/PRODUCT.md` and its feature in the map (`df kit map`): problem, path, output and "then" are the material, and the path's UI text is already exact. If the selling point is missing or thin, go back to `demofoundry-kit`, Understand, before writing.

What `PRODUCT.md` does not settle, ask in review mode:

- the demo case
- the intro and end-card words

In auto mode, take them from the evidence. If something cannot be read, record a failure rather than guess.

**Pick a story by what the feature does.** Never reuse the previous episode's structure.

| Feature kind | Story |
| --- | --- |
| Fixes or edits | **Hook and fix.** A real failure on screen. The rest dims once to say "regenerating would lose this". Fix it, push in on the same spot of the result, then show the original and result side by side. |
| Makes many kinds of output | **Samples first.** Two or three real before/after samples, using the same marks the tutorial will use. Biggest change first, subtlest in the middle. |
| Generates something new | **Result first.** The output plays, the camera pulls back to the finished workflow, then rewinds and builds it step by step. |
| Keeps something consistent | **Hook and recall.** The hook shows the problem with real output. After the feature, repeat the hook's input and set the old result beside the new one. |
| Overview of an area | **One through-story.** One story drives every tool, and each tool gets a purpose before its button. |
| Introduces the product | **Payoffs in a row.** The two or three selling points that make it worth trying, each a few seconds from action to visible result, carried by one through-story. The tutorials go deep later. |

**The close answers "and then what".** Either the output flies to where it will be used, or the original and result sit side by side.

**Design the demo case** so every contribution is visible in the result. For example, three references should differ on unrelated dimensions. Use only real outputs. Prove only the target changed, for instance with a frame diff for video. The proof is the picture's (an unchanged value left visible, a side-by-side), never a line of narration: "and the weight stays at 860" tells what the screen already shows. If the output does not show the point, generate again; never cover a weak result with motion.

## Narration

Write one row per paragraph: words, narration, what happens on screen at event level with the recording second, why the row is there (what the viewer now understands), and the camera's subject and reason.

- Say the action. Say its purpose only when the picture cannot show it. The case lives in the picture.
- Use button names exactly as the UI shows them.
- No rhetorical questions.
- No "First / Next / Finally".
- No first person singular.
- Never reuse the last episode's template sentences.
- Short sentences, general before specific.
- A reason only where the viewer could not see one. No "so…" or "so that…" after an action whose result is on screen.
- Say each thing once. Never repeat the message: a repeated line costs time and leaves the picture nothing to fill it with.
- If the narration names an action, the picture shows it.
- Leave unsaid what the picture already proves: a value the screen shows is not read out ("from 400 to 860"), a result the screen shows is not announced.
- No summing up, at the end of a step or of the film.
- There is no lower limit on words. Never add words to fill time; a stretch where the product acts with its own sound and no narration is welcome. The only limit is the other way: speech above about 3.5 words a second runs ahead of the picture. A slow voice reads as thin: never slow it to fill time either.

## Show only what teaches

Put on screen only the UI the viewer operates or must recognise to find their way. Product chrome nobody uses in the film (a toolbar, a status bar, a second panel) makes it look like a screen recording and takes reading time from the subject. Keep enough of the window to say where we are, then frame the part being used.


- Skip panels, menus and settings the message does not need.
- Show one unit in full; let the others appear finished.
- Use fast cuts for repeated steps in different places: keep only each step's end frame. Steps that happen in one panel (four sliders, a form) stay in one held shot: cutting or moving between them breaks the flow the viewer is watching.
- Skip waits with a ③ cut after about 1.2 s of spinner. Never invent durations or status.
- Real product sound plays at full volume, with narration and music out of its way.
- Beats that share a node or a shot stay in one continuous composition.

## Explanatory motion

List motion the product does not have in the short table: circles, dimming, lights per word, keycaps, a saved frame flying to its slot, side-by-side crops. Give what the product does, what we add, and why. Signature motion used in the episode goes here too.

The user sees the table with the script; in auto mode, list it in the final report. Motion fills the middle of a change. It never alters a final UI state.

## Cues

List the key words and the events they carry, one line each: `` - `sec2` `Edit` → click Edit; the copy appears ``. `gen.py` hangs those events on the same words with `w.event(...)`, and `df audit` checks every line.

Cue only the events the narration points at. The rest follow the picture's own timing (one action causing the next) and need no word. Never add a word so that an event has one to hang on.

## Revisions

Log every change with the reason and who asked.
