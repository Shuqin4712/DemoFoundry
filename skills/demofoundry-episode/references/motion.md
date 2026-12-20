# Motion

Read upstream `hyperframes/references/motion.md` for motion craft in general: eases by role, timing, holds, transitions with a cause, and defaults that look generated. This file adds the rules particular to product tutorials. Parameters for numbered techniques are in [techniques.md](techniques.md).

## Rules

- **One current.** Every ordinary seam moves the same way (default: left). Other directions mean something: up is a reveal, Z forward goes deeper into the same thought, Z backward is an arrival.
- **Exit decides entry.** Same axis, same direction, matched speed, cut mid-motion on both sides. On Z, the sign of the scale change must match.
- **Carry the eye.** A cursor mid-path, a node that docks, a frame that flies into its slot. Never crossfade between scenes.
- **The click causes the next thing, on the same frame.** A menu opens, typing starts, a node appears.
- **Every motion has a reason.** No breathing, floating or pulsing loops; only the place's own light may drift (`light.sway`). Motion that does not serve what the viewer is watching gets in its way, so moving is never the default. What moves is one of five routes:
  - staged reveals
  - a camera with intent
  - the product UI acting
  - an animated sequence
  - a cursor-led action

  Pause at any second: whatever is moving, you can say why. A continuous operation (a drag, typing, a value changing) is the motion; the camera holds still while it happens, and several operations in one panel happen in one locked shot, not a cut or a move each. A hold while the viewer reads or watches the product act is not a stall. A stretch where nothing happens and nothing is being read is fixed in the script, not with motion.
- **Stillness before the payoff:** 0.3–0.75 s between the action and its result.
- **Transitions with a cause, named in the series.** Every change of view is caused by something on screen: a click opens a sheet and the camera follows it, the narration names the next place and the camera travels there, a result is carried into the next view. The series defines three to five of them once, with fixed durations and eases (Frisket's `plate_in`, `plate_out`, `assemble`, `isolate`, `rejoin`, plus opening and closing), and episodes call those instead of writing camera moves with their own timings. No crossfade between scenes; hard cuts at most a third of scene changes. ③ is the default boundary between separate scenes.
- **Similar things share one ease and duration.** No bounce or elastic on UI.

## Premium, the way that worked

When asked for a more premium feel, these were accepted:

- the showcase output flies into its canvas node (FLIP), bridging the opening into the tutorial
- light dots flow along wires into the target while it generates (a short dash travelling along each wire's path)
- a soft glow in the result's dominant colour behind the node as the result lands
- very slow background light and fixed-seed film grain, at low strength

For that product these were dropped: a tilted 2.5D platform under operation segments, side-rotating results, glass highlights on cards, and a WebGL denoise reveal. They are a record of one film's taste, not a ban: another product may want any of them. What decides is whether the interface can still be read while it moves.

## Where 3D goes

Interface the viewer must read is shown flat: a tilted window makes every word smaller, and reading is a floor. Around that, 3D is open: an exploded view that explains structure, depth between flat layers (a card lifted toward the camera, its shadow growing), a world built in three.js or on the GPU behind the interface, a camera that travels through a scene before it lands flat on the product.

## Signature motion

Four motions do what a recording cannot. They are the film's highlights, each with one job. Their eases and durations below are tuned defaults: start from them, change them when the product's own motion is different, and invent others when none fits. Kit components carry `data-depth` so they can come apart.

| Motion | Job | Rules |
| --- | --- | --- |
| Exploded view | Explain structure | Lift layers apart on Z by `data-depth`, oblique from above, so no layer covers another. The layer being named is lit and labelled with a leader line, the others dim. Then close back into the flat UI. |
| Change of world | An action takes over, and ends | Starts at the key or click that caused it and ends in what changed, in this product's own manner ([visuals.md](visuals.md), Place); `light.flood` and `light.drain` are the plain version. The object being acted on travels across both. |
| UI assembly | Open the film | Start on the film's one object, large. Pull back while the rest of the product pours in around it, the window last. |
| State morph | Show a state change, or before and after a redesign | The same component morphs from one state to the other. Use the real final state, never an invented one. |

Rules for all four:

- Build from the product's real components.
- Map each spatial move to one narrated idea, and stop when still.
- Move between space and flat UI by flattening or lifting, never a hard cut.
- Keep the subject readable. Cursor work happens on flat interface only.

Set the parameters per product the first time, and keep them. Show the user a short sample before the first film uses them.
