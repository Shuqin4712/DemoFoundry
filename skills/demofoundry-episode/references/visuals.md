# Visuals

`gen.py` writes the picture. Start from a finished one, not a blank: read both Frisket episodes in `<skills>/demofoundry/examples/frisket/demofoundry/episodes/` before writing. They are short and every line is real.

```bash
df gen <episode>
npx hyperframes@latest snapshot <episode> --at 2,6,9,13 --no-end --describe false -o <scratch>
df check <episode>
```

Look at the contact sheet after every change. A picture is judged by looking at frames, never by reading the code.

## Shape of a `gen.py`

1. **Load the kit.** `SE = S.kit_module('series.py')` for the product's series (worlds, framing rules, opening, closing, `write`), `ui = SE.ui` for components, `T = SE.T` for colours and labels. The episode never redefines what the series owns, and never writes a hex value or a button label: `T.color('accent')`, `T.text('review')`. A redesign reaches it only through those.
2. **Times come from words.** `w('sec2', 'Enter')` is the global time of that word. Never type a second: a new take must stay in sync.
3. **The world comes from geometry.** Every box comes from the kit: `ui.knob(...)`, `ui.axis_rect(...)`, `ui.phone_line(...)`. Nothing is measured off a screenshot.
4. **Shots are computed.** `lens.frame(boxes, RULES, text=..., layers=..., within=...)`; see [camera.md](camera.md).
5. **Opening → selling point → closing.** `F.opening(...)`, then the beats this episode is about, then `F.closing(...)`, then `F.write(...)`.

## Place

A product in a black room looks like every other generated film. Give it a place: somewhere only this product would be, with its own light. Design it once, with the first episode, in `series.py`: with `light.World`, or drawn your own way.

- **Find it in how the product looks and who uses it**, not in its name. The place carries on the interface's own visual language (its palette, how dense it is, how plain or how colourful) and the setting its users work in. A plain office tool lives somewhere plain and well lit; a finance tool might live on ledger paper, a night-shift tool in a room with one lamp on, a tool that makes posters among the posters it makes. The name comes last, and a pun on it is not a reason: a project tracker named after an orchard, set against a wall of leaf shadows, takes its place from its name, and the leaves fight the plain office interface they hold. Frisket, the worked example, makes specimen posters, so its films happen on one. Write the reason in the comment at the top of `series.py`; a place with no reason is a wallpaper.
- **Two worlds, with a job each.** One to look in, one to act in. How one takes over the other should be something this product does: a whiteboard that fills shapes with pencil hatching can hatch the whole frame dark and rub it out again. A circle opening from the click (`light.flood`) and closing into what changed (`light.drain`) is the plain version, not the default. Frisket's films look on an ultramarine poster; pressing Save as style lets a slanted stem gain weight from the button until it fills the frame with a vermilion plate, and saving thins it to a hairline over what changed: the font tool's own gesture. The viewer always knows which they are in.
- **The world can tell the story.** Days of waiting can pass as the light leaves and comes back (`light.nights`); Frisket's wall is set in the font being tuned, so its letters thicken as Weight is dragged. Ask what the world could do before adding a label.
- **Contrast with the interface.** A light interface reads best on a mid-tone ground, a dark one on a pale or warm ground. Look at a frame at thumbnail size: the interface must be the first thing seen. The place may be as bold as what the product makes (a poster, a photo, a chart), never bolder than the interface: if the place is what you notice first, it is too loud.
- **Draw what falls on it.** A `World` is a ground, lights and one `pattern` laid over them: `light.leaves` for foliage, or your own SVG through `light.svg_url(svg)`: the panes of a window, a blind, ruled lines. Or draw the place yourself in `series.py`, as Frisket does: a ground, giant letters, crop marks.
- **Its ink is its own.** Words lying on the place (a headline, a file name, a label beside a card) take the place's ink from the tokens, never the interface's: when the product flips to dark, its light ink vanishes on a light table.
- **It stays behind.** Shadows and vignettes live in the ground, never over the interface. The only things in it that move during a hold are its light (`light.sway`) and what the product drives (Frisket's letters following the axes).
- **No defaults**: no black stage with a glow, no blue-purple gradient, no tilted floor. If another product could use it unchanged, it is not designed yet.

Write it as numbers in one LOOK comment (colour tokens, type sizes and weights, reading floor).

## Type

The film's own words (its headline, the product's name at the end, a label lying on the place) are designed for this product and this episode, the way a poster is laid out for what it says. The engine has no headline function to fill in. Two films of one product share typefaces and ink; their layouts differ when what they say differs.

- **Start from the product.** Its own typeface, or one that belongs beside it; its visual language, its users. A tool for type designers can set the headline as a specimen; a terminal tool can type it; a tool about weight and stock can stamp it. Write the reason in the LOOK comment, as for the place.
- **Lay it out for this episode.** Where the words sit follows from the shot under them: beside the object when it fills one side, above it when it is wide, across the frame when nothing else is there yet. Break lines on the meaning, not the width. Give the area the type takes back to the framing (`within=`), so the product is framed in what is left.
- **Choose how it enters for what it says.** Words can rise, be stamped, typed, wiped in, cast, or simply cut on: the entrance is part of the sentence. Hang it on the narration word that says the same thing.
- **Anything is allowed above the floors.** Masks, clip paths, SVG text on a path, a canvas or WebGL layer: write it in `series.py` or `gen.py`.

The floors are the same for every design. Mark each piece of type with `data-df-type="headline"` (or `name`, `label`, `caption`) on the element that holds its words, and `df audit` measures it while it holds still: letters at least 28 px on a 1080p screen (`min_type`), a contrast of 3:1 between the type and what is under it (`min_contrast`), held long enough to read (1 s plus 0.2 s a word), inside the frame, and never lying on the interface. Masked words need `data-layout-ignore` for HyperFrames' own layout check. Type drawn into a canvas or a video has no DOM: the audit cannot see it, so check it on frames yourself and say so in the report.

## One thing carries the film

Pick one real object of the product (a card, a file, a message) and let everything happen to it. It fills the first frame, large, with the headline. The camera pulls back and finds it in the product. It folds into the control that acts on it (`lens.fold`), comes out changed, and is what other people see at the end. The viewer follows a thing, not a tour of screens, and every transition has something to travel with.

Give that object something to look at. A board of grey text rows is dull at any zoom: use realistic content, with the images, colours and people the product really shows.

## Show only what the beat is about

Because the interface is parts, it can be taken apart. Frisket's `F.isolate(tl, t, parts)` sends the rest of the window away and leaves the inspector floating on the plate; `lens.held(...)` draws a panel above another world at the size a shot would give it. Prefer this to cropping into a full window: a crop cuts sentences in half at both edges. When the neighbours must stay, step them back (dim them).

Video facts the engine checks when it draws the worlds (`light.lint`, printed by `df gen`): a light that adds fewer than 8 brightness levels over the ground disappears or bands after compression (raise it to an atmosphere of 15–25 % or drop it); a gradient ground needs a little grain. The ground is always radial: a full-screen linear gradient on a dark ground bands in H.264.

| Competes with the product | Serves it |
| --- | --- |
| Blue-purple gradient behind a neutral canvas app | The app's own canvas tone, a shade darker at the edges |
| Every panel of the app on screen, untouched | Only the panel in use, the rest dimmed or framed out |
| A glow behind the whole window for the whole film | Light that follows the subject and fades when it is done |

## Recipes

Moves that recur are written once, tuned, and called: `from demofoundry import recipes`. Use a recipe before writing tweens by hand; hand-written versions of the same move lose the tuning and drift from film to film.

| Recipe | For | Call |
| --- | --- | --- |
| `move_card` | A card, row or node that travels to a real slot: lift, an arc through depth, seat with a press | `recipes.move_card(tl, '#es-hot', '#hot', t_lift, t_fly, dx, dy, ring=T.color('accent'))` |
| `lift` / `land` | The same when something else drives the travel (a cursor drag) | `recipes.lift(...)` on the press, `recipes.land(...)` on the drop |
| `accelerating` | Many things arriving: cue times whose gaps shrink, so they pour in rather than tick | `for p, t in zip(parts, recipes.accelerating(len(parts), start))` |
| `anticipate` | A pull-back before one big move per paragraph, sized to be seen on screen | `recipes.anticipate(tl, sel, t, dx=-30)` |
| `seam_html` + `land(seam=...)` | The visual click as something seats: a feathered line along its bottom edge | put `recipes.seam_html('seam', w)` in the card's layer |

The recipes come from a board of cards: use them when the product's objects travel. Rules the recipes already follow, so a hand-written move must too: the destination is a real slot in the layout, never a spot floating above it; the column makes room before the card lands; only the protagonist gets light.

## Finish

Choose eases by what the motion does: `polish.ROLE['enter']` for arrivals (long deceleration), `['move']` for camera and position moves, `['exit']` for departures, which also run shorter: `polish.exit_duration(enter_d)`, 40–50% less. Start the next motion part-way through this one (`polish.overlap(start, d)`), not after it ends, and space words or list items with `polish.stagger`. Every element on one `power2.out` 0.5 s is the clearest sign of a generated film. For finer choices use `polish.EASE` (snappy, out, smooth, swift, exit, anticip, overshoot) instead of picking a new ease per beat, and `polish.soft_shadow(elevation)` for anything that lifts or lands (0 flat, 4 resting, 16 hovering, 48 in flight). These are tuned values; a film that mixes ten hand-picked eases reads as unsteady.

## Beats

- One block per narration line; the comment names the word it hangs on.
- Product states change by class (`tl.set(sel, {className: ...})`) or by swapping two drawn states at one instant. Never two fades a few hundredths apart: that flickers.
- A thing the film moves on its own (a card that flies, a sheet that slides) is drawn outside the window as its own layer, at the same world position, and left out of the window (`skip=`).
- Something that enters uses `tl.enter(sel, from, to, t)`, never a bare `fromto` from `autoAlpha: 0`: that leaves it visible until its turn, so it flashes in place, vanishes, then enters. That covers its first entrance. If it left because its parent was hidden, set it to `autoAlpha: 0` before the parent shows again. `df audit` finds both.
- A panel that opens over a change of world is solid within 0.1 s. A half-clear panel over two worlds is mud. The same holds for parts that leave or arrive while the world changes behind them, and for anything solid that rises onto the place: opaque at once, then let it settle.
- Move by transforms (`x`, `y`, `scale`, `scaleX`), never by `left`, `top`, `width` or `height`: those snap to whole pixels and stutter, and HyperFrames' lint refuses them. A transform the markup already sets (a slider's fill drawn at its value) is tweened with `fromto`, so GSAP owns the whole transform.
- Keys pressed on a keyboard show as key caps (`look.keys`); a pointer action uses the cursor (`stage.Cursor(tl, rig)`), which resolves world points through the rig. The cursor needs its element in the screen layer (`stage.cursor_svg(fill, stroke)` in `OVER`, two tokens that contrast) and its style (`stage.cursor_css()`): without them it moves invisibly. Keep both in the series, as Frisket does.
- No `onUpdate`, timers or `Math.random`. A derived motion is a real tween, or seeking breaks.
- HyperFrames layout checks read masked or deliberately covered elements as faults. Mark the layer that covers on purpose (`data-layout-allow-overlap`, `data-layout-allow-occlusion`); never hide a real overlap that way. Text deliberately shaded behind an overlay still fails contrast: say so in the report rather than brightening the backdrop.

## Motion blur

HyperFrames can blur fast motion (`data-motion-blur="on"` on a composition's root), but it does not reach DemoFoundry's 3D camera rig: in a test on a rig-based film (HyperFrames 0.9.102) the renderer used its filter method and found no moving elements, because everything sits under 3D transforms, and asking for the `capture` method fell back to the filter. So leave it off for rig-based films. At 60 fps a card crossing a column moves a few pixels a frame and needs no blur; if a move is fast enough to strobe, shorten its distance or lengthen it rather than adding blur.

## Formats

Make one format: the first in `demofoundry.json` (16:9 unless the user said otherwise). Another format is a deliverable of its own: make it only when the user asks for it.

When they do, list both in `formats`, the main one first because the first is the default: `"formats": {"wide": [1920, 1080], "vertical": [1080, 1920]}`. Give the series a layout for it: headline position, toast, framing areas, and captions if it will be watched without sound. `df gen <ep> --format vertical` writes `<ep>/formats/vertical/`, its own HyperFrames project; `df render <ep> --format vertical` renders it. Never branch the story by format:

- Give shots several subjects with `lens.fit([...])`, most context first. A narrow frame then shows less UI, never smaller text.
- Areas are fractions of the canvas (`lens.area`) or come from the series (`F.above_toast`), never pixel rects.

## Sound

Cue interface sound at the moment its picture happens: `snd = sfx.Sound()`, `snd.at(t, 'key' | 'click' | 'pop' | 'whoosh' | 'tick' | 'chime' | 'spark', gain)`, and pass `snd` to the series' `write`. The sounds are synthesised, so they need no licence. Music still needs a licensed track (`demofoundry-audio`); without one there is none.

## Watch the motion, not only the frames

Snapshots show poses. After rendering, cut the busiest moments into strips and read them frame by frame: every entrance, every change of world, every landing.

```bash
ffmpeg -ss 12.8 -i renders/<ep>.mp4 -vf "fps=20,scale=480:-1,tile=5x4" -frames:v 1 strip.jpg
```

Look for: something that shows before it enters, two copies of one thing, a number that changes before its cause, a panel over the headline, a frame with nothing in it.

## Before you call a change done

List the earlier decisions it touches, then recheck the neighbouring shots, the confirmed wording and the sync. A fix that drops an earlier requirement is the commonest rework.
