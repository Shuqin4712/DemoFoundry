# Review

## Before showing anything

1. `df check <episode>`. Besides errors it prints picture warnings; read them, they are what viewers feel: `line_unread` (a line leaves before it can be read: hold it 0.5 s plus 0.3 s a word), `dead_stretch` (nothing changes for 3 s), `text_below_floor` (reading text under 28 px, the same floor `lens.Frame.min_text` enforces when framing), `first_frame_empty`, `film_silent`. Fix them or say in the report why not. Text deliberately shaded behind an overlay is the known exception.
2. `df audit <episode>`, with `audit-rules.json` filled in as in [auto.md](auto.md). It reports long stills, narration over a still timeline, collisions, subjects too small to read, things that flash before they enter, and script cues that miss their word. Required in auto mode, and worth running in review mode.
3. Read back what the film shows against `SCRIPT.md`. Check that key words land on their events.
4. If you changed interaction or state, measure: use [verify-ui.mjs](../scripts/verify-ui.mjs) for direct against back-and-forth seeks, real click targets and cursor-tip error. Compare against the DOM, not your own coordinates.
5. Look at the film the way the upstream review does:
   - `npx hyperframes snapshot <episode> --review -o <scratch>`: a strip around every cut and the beats at **phone width (360 px)** in `review-phone.jpg`. A film is mostly watched small: anything you cannot read there is too small. A DemoFoundry film is one composition, so `--review` finds no scene starts and spreads five beats evenly; also take the cue moments themselves: `npx hyperframes snapshot <episode> --at <times from _build/cues.json, plus 0.5 s>`.
   - `npx hyperframes keyframes <episode>/compositions/frames/01-story.html --selector '#<element>' --shot <scratch>/path.png --from <s> --to <s>`: the path of one moving element over time. Add `--angle side` for motion in depth (a card's arc). Check that it starts, peaks and lands where you meant, with no stray hop.
   - `npx hyperframes snapshot` at any other point you are unsure of.
   - `df audit` framing measures each shot's subjects against the optical centre (`max_offset`, 48 px): name the subjects in `subjects`, and give a deliberately off-centre shot its reason in `off_centre`.
6. **Film against product.** `df compare <episode> --init` lists the cue moments in `compare.json`; keep the ones where product UI is on screen, set each `ref` to a screenshot of the real product in that state (from `kit/evidence/`, or capture it), with `crop` to the same part of it for a close shot, then `df compare <episode>`. Look at every pair in `_build/compare/`: stroke weight, selection and hover states, spacing, what the product shows that the film lacks, anything the film shows that the product never does (stray marks, a state drawn the wrong way). Fix each difference in the kit, not in the episode. The proof pages compare parts; this compares the film.
7. **An independent look.** The maker misses what it made. Before the user sees the film, hand a fresh reviewer (a subagent with no part in making it) only the evidence: `_build/compare/sheet.jpg`, a contact sheet of the film every two seconds, `SCRIPT.md` and the selling point in `kit/PRODUCT.md`. Ask it to name, frame by frame, what does not look like the product, what cannot be read at phone size, where two things compete for attention, where the picture waits on nothing, and where a picture contradicts the line it goes with; then whether someone who has never seen the product would understand the selling point, and why not. Fix what it finds or say in the report why not. Its first findings go to you, never straight to the user.

## Show the preview

`npx hyperframes preview` from the episode, with timestamps worth watching. In review mode do not render an MP4 for review; auto mode hands over the film as well. Ask for a batch of feedback with timestamps.

## Feedback

| Asked for | Do | Do not |
| --- | --- | --- |
| Anything on screen | Change `gen.py`, regenerate | Edit generated HTML |
| Narration | Change `voice.json`, rerun | Cut wav files |
| A time | First see what that beat is locked to | Change a number alone |
| Product UI | Fix the kit component and its proof | Patch it in the episode |
| A feeling like another film | Ask for the file and measure it | Describe frames from memory |

Two unrelated complaints in one message are two jobs. Handle them apart.

When the user accepts, run `df episode <ep> approve acceptance`, then move to `publish`.
