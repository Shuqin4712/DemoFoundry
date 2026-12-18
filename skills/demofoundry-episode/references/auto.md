# Auto

Input is a recording, UI material or a script. Output is a rendered film plus a preview, with nothing for the user to do on the way. Stop only for the reasons below. The kit may be empty.

## Run

0. **Understand.** If `df status` says the product is not understood, or `kit/PRODUCT.md` has no selling point for this film, do `demofoundry-kit`, Understand, first: read what is in reach and collect what you may ([capture.md](../../demofoundry-kit/references/capture.md)). Asked to pick the topic yourself, take the first selling point not yet made, in the file's order.
1. `df new-episode <slug> --mode auto`.
2. **Script.** Follow [script.md](script.md), starting from the selling point: set the message, then write the script. Put the source recording's path at the top. List the explanatory motion you chose for the final report. If the user gave a script, keep their words. If the recording has speech, `npx hyperframes transcribe <recording>` gives raw material, not narration. A long recording stays one episode: say so once and continue.
3. **Kit.** `df kit check <libs>`. Build what is missing with `demofoundry-kit`, using the recording as evidence. A rebuild from a recording alone is `behaviour` precision, so tell the user in the final report.
4. **Voice.** Take the first source that works (`demofoundry-audio`, narration), then promote the take. Add music only if a licensed track exists; say in the report that the voice was checked by measurement, not by ear.
5. **Visuals.** Write `gen.py` from [visuals.md](visuals.md). With no `series.py` in the kit, design the series yourself from [intro-outro.md](intro-outro.md). The user can change them afterwards.
6. **Checks.** `df check <episode>`, then fill `audit-rules.json` and run `df audit <episode>`. `stage review` is refused until the audit passes on the current generated files. Then compare the film against the product and get an independent look ([review.md](review.md), steps 6 and 7).
7. **Film.** `df episode <ep> stage review`, `df render <episode>`, `df render-check <episode>`.
8. **Hand over.** Start `npx hyperframes preview` and report what is below. Publishing waits for acceptance, as in every mode.

## Audit rules

List the kit's elements in `categories`. Put the main content in a category named `node`. An empty list is refused, because it would measure nothing. Name each shot's subject element ids in `subjects`; `framing` measures them.

`df audit` reports:

| Finding | Fix first | Only then |
| --- | --- | --- |
| `still`: the picture holds too long (a span with a cued event inside is accepted: a switch flipping or a chip filling is an event even when it changes few pixels) | Give the beat an event in the script: a state change, a reveal, a mark on the subject. Not a camera move for its own sake, and not a word added to cue it | `holds`, if stillness is the point: a result being read, a product acting |
| `gaps`: narration over a still timeline | Tighten the narration: a line over a still picture usually says what the picture already showed | `holds`, if the viewer must read a result |
| `overlap`: elements collide | Move the element or change the shot in `gen.py` | `allow` or `skip`, if the product does this or the shot is 3D |
| `framing`: the subject is too small | Frame closer ([camera.md](camera.md)) | a lower `min_subject` only for a deliberate wide shot, with a reason |
| `flash`: something shows, vanishes, then enters | Hide it before its parent shows ([visuals.md](visuals.md), Beats) | never |
| `cues`: a cue in SCRIPT.md has no event on its word | Hang the event on the word with `w.event` | never: change the cues only with the user |
| `type`: the film's own type is too small, too faint, too brief to read, cut off, or lies on the interface | Change its design in `gen.py` or `series.py`: larger, elsewhere, another ink, a longer hold | `covered` while a world or sheet hides the interface; `bleed` for type that runs off the edge by design; `allow` with `"type"` only when the design lays type on the product |

Every `holds` entry needs a true reason, and the report lists them. The end card normally needs one. Never widen rules to pass a problem you can see: that is tuning a known mismatch.

A clean audit means nothing stalled or collided. It does not mean the film is good, so look at frames before handing over.

## Stop when

Record each with `df episode <ep> fail "<reason>"` and report it; if no episode exists yet, do not create one just to record the stop: report only. Do not push past it.

- Kit QC fails. Show the mismatch.
- No voice source works, or the allowance has run out. Do not switch free accounts.
- The selling point has no source that shows its path: the feature is only named (a menu item, a sidebar entry) or only described in words. Say which sources would settle it. Do not guess.
- A label or step cannot be read from the recording. Do not guess.
- `df check`, `df audit` or `df render-check` still fails after a real fix. Exception: contrast errors on text the product itself draws that way (a grey hint, a muted promo) are the product, not a fault. Keep its colours, never brighten them to pass, and list each one in the report; they do not stop the run. Remove such text from the shot instead if the viewer does not need it.

## Final report

Give the film path, the preview address, the length, the voice source, and whether music was used. Then list the decisions you made for the user: the intro and end card look, each `holds` reason, and the libraries not exactly measured. Give the reuse line from `df kit map --episode <ep>` (states and components, new and reused). List the code you wrote beyond the engine (in `series.py` or `gen.py`), one line each: what it does and why the engine's way did not serve. Name the timestamps most worth watching.
