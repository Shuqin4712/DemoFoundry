# Technique cards

Numbered so the user and the agent share a vocabulary: "use ③ there". Take the numbers as written. Do not reinvent a technique from memory. To see ①–⑦ move:

```bash
df serve 8777 --root <skills>/demofoundry/techniques
```

Then open `http://127.0.0.1:8777/motion.html`.

## Motion ①–⑦

| No. | Technique | Parameters | Use for |
| --- | --- | --- | --- |
| ① | Zoom-through | Z+ 1→1.2, then 0.75→1 · blur 10 px · power3.in → expo.out · 0.20 + 0.50 s | deeper into the same thought, within a scene |
| ② | Inverse zoom | Z− 1→0.8, then 1.25→1 · blur 10 px · 30/70 split | arrival and payoff only |
| ③ | Cut the curve | X ±230 px (12% of frame) · power4.in → power4.out · 0.34 / 0.30 s · fade done by about 25% of the travel (0.24 s) | every scene boundary, in the current's direction |
| ④ | Waterfall cut | per word · exit stagger 0.022 s · entry gaps 0.05 × 0.84 · ignite at opacity 0.35 | big text to big text |
| ⑤ | Rack focus | hard cut at the 10 px blur peak · power2.in / power2.out · 1.06 lens breathing | the one cut meant to be seen, at most every 8 s |
| ⑥ | Waterfall entry | from below · binary opacity · offset 46–78 px by weight · gaps × 0.82 | title cards, segment openers, step labels |
| ⑦ | Nudge curve | distance 10/65/25 % · time 20/18/62 % · power3.in → linear → power4.out | moving a group to make room; flying a thumbnail into a slot (`fx.fly`) |

## Composition ⑧–⑪

| No. | Technique | Parameters | Use for |
| --- | --- | --- | --- |
| ⑧ | Punch and sweep | from a detail, push in about 2.6× within 0.5 s, sweep across at peak speed, ease back wide, hold, pull back. Push with translateZ, not scale. The canvas stays still. | one shot that walks a whole workflow |
| ⑨ | Canvas to surface | lock the camera, dim the canvas to 0.62 over 0.35 s, outputs fly with ⑦ (1.0 s each, 0.06 s apart), the surface fades in behind them 0.3 s later (scale 0.97 → 1), the first landing shows the main image | outputs flying into where they are used: a product page, a timeline |
| ⑩ | Half-push close | the camera pulls the canvas into the left half while a layout pushes in from the right, on the same power3.inOut, 0.9 s | closing on "one input, several uses" |
| ⑪ | Keyword spotlight | lit group at 1, others at 0.22, 0.35 s power2.out, 0.12 s before the word; light everything for 0.6 s at the end (a series method, like Orchard's `F.spotlight`) | a static wide shot with nothing happening; no camera move |

## Teaching marks

Quiet marks that explain. They are ours, not product UI: thin, and never in the product's own colours.

| Mark | How | Use for |
| --- | --- | --- |
| Dashed outline drawn on, with a pulse | `fx.ellipse_pts` + `fx.draw`; about 2 px on screen at any zoom | "this is the part": an error, a face, a detail |
| Dim cover | a cover layer at about 0.62 | "this one is wrong" or "not this one" |
| Wipe reveal with a glowing edge | `fx.wipe` | a result appearing; before → after on one frame |
| Light per word | opacity per part, 0.2 s | front / side / back, nine cells, prompt lines |
| Keycap | screen-layer label | a key press the recording cannot show |
| Step label | screen-layer text, words entering as ⑥ | sections of a long film, top left |
| Same-crop comparison | two equal crops, played in sync | upscale and edit results; no sharpening or grading |
| Output enlarged at the centre | the canvas dims, then the output returns to its node | real product video or sound that must be seen or heard |
