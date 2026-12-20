# Opening, closing and cover

These are designed for this product and kept in its kit, so later episodes reuse or vary them. The engine ships none, and there is no default to fall back on.

On the first episode the kit has no `series.py` yet. Design the opening and closing there (as `opening(...)` and `closing(...)`, see Frisket's), then stop at the `look` checkpoint in review mode. In auto mode decide and tell the user what you chose. Episodes load it with `S.kit_module('series.py')`.

## Design

- Build from the product: its real components, colours, type and motion. An intro that could open any product has failed.
- Open on the film's one object, filling the frame under the headline, already moving at frame 0. Pull back as the narration starts, and let the product pour in around it. No logo, no empty first frame.
- Close from the last click: it opens another world, and the name or the mark lands in it doing something only this product would do (Frisket's end card is a poster Frisket would print, its name tuned in through its weights).
- Intro under about 4 s, and tied to the narration's first words through cues. The name at 10–20 % of the frame height. End card about 4 s, holding at least 1.5 s after the last word.
- One idea each. No star fields, lens flares or stock transitions unless the product's look calls for them.
- Cover: `kit/cover/template.html`, 1920×1080, `{{KEY}}` placeholders filled from `publish.json`. Use a real frame of the product, never an illustration of it.
