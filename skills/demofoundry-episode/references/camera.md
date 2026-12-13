# Camera

The UI is code, so every subject's box is known. Shots are **computed** from those boxes with `lens.frame`, never tuned by eye. This is what a screen recording cannot do, and it is how centring, legibility and no-crop are guaranteed instead of hoped for.

## Frame

```python
SHOT = {
    'cards': lens.frame([ui.col_rect(COLS, i) for i in (1, 2)], RULES, text=ui.TEXT_BODY, fill=1.0, keep=ui.col_rect(COLS, 2), name='cards'),
    'pal':   lens.frame(PAL_BOX, RULES, text=ui.TEXT_ROW, fill=.94, anchor='centre'),   # shown with lens.held, above the dark world
    'move':  lens.frame([...], RULES, within=(120, 60, 1680, 800)),   # leave the bottom band for a toast
}
```

- **Subject**: the boxes the viewer must see whole. Include a panel with its node.
- **`text`**: the smallest text the viewer must read in the subject. `frame` raises if it would be under `RULES.min_text` on screen; then frame less, never lower the rule.
- **`fill`**: how much of the area the subject takes. 0.8–0.95 for an action; lower when context matters.
- **`keep`**: the part the shot is really about. When a redesign makes the whole subject too big to read, the camera moves in on `keep` instead of failing, and `df regen` names the shot. Give it to every shot of more than one component.
- **`within`**: frame into part of the screen, e.g. under a headline or above a toast. Composition is a rectangle, not a guess.
- **`layers`**: boxes at a depth (lifted, exploded, an overlay at `z`). The fit uses their projection.
- **`rx`, `ry`**: tilt and turn. Leave them at 0 for interface: tilted text is small text. They are for an exploded view that explains structure.

The neighbours of a framed subject often show at the edges. Send them away (`F.isolate`) or step them back (`F.spotlight`) instead of widening the shot.

## Move

- `rig.glide(t, SHOT[...])` with a reason in the comment: the subject changed, or it was too small to read. Never to fill time. It follows a smooth zoom-and-pan route at constant perceived speed, pulls back by itself on long trips, settles long, and picks its own duration from the distance (`d=` overrides). `rig.move` tweens position and zoom separately: keep it for a pure slide or a tilt.
- Moves never overlap; `Rig` raises. The cursor works only on a still camera; `Rig.scr` raises while moving. Fix the timing, not the check.
- A held frame may stay still or push in slowly with `rig.drift`; decide per shot. Drift suits a hold where nothing on screen changes and the line runs long; stay still when the subject is acting, when the viewer must read, or when drift would only fill time. Never stack drift on every hold, and never during cursor work.
- While the subject performs (a card flies, a reveal plays), the camera does not move.
- Let a change of world hide a move: the camera can travel under the dark and already be where the result lands.

## Two cameras

A dialog over a covered world often needs its own move: the whole of it first, then the one switch. Give it a second rig above the cover, `dg = lens.Rig(tl, SHOT['dialog'], RULES, p='dg')`: put `dg.css()` in the style and `dg.html(...)` in the screen layer, and point the cursor at it while it works there (`cur.cam = dg`). What never needs a move is simpler as `lens.held`.

## Depth

The rig is real 3D: `#es-cam` → `#es-orbit` (tilt, turn, zoom) → `#es-world` → layers with `translateZ`. `lens.project` gives where any world point lands on screen, matching Chrome to 0.1 px. Use it for labels, pins and cursor targets in any shot.

A layer under `overflow: hidden` or a `filter` flattens its 3D. Apply a blur only while the board is flat behind an overlay, and set `filter: none` after.
