# Script · command-palette

## Message

Start from the selling point in `kit/PRODUCT.md`. Its problem, path, output and "then" are the spine of the film.

- Message, in the viewer's words: Move any card without touching the mouse.
- Audience, and what they already know: product teams who use a sprint board every day; they know cards, columns and dragging, so none of that is explained.
- Angle, the one real task that proves it: send the onboarding card to review the moment it is done.
- Story: hook and fix, because the feature replaces a habit (dragging) the viewer does every day; showing that habit first is what makes the palette feel faster.
- Demo case, and why it shows the feature clearly: ORC-142 in `In progress` to `In review`. One column apart, so the frame holds both ends of the move and every card stays readable; the target column already has cards, so the hand drag has to aim.
- Selling point in `kit/PRODUCT.md`: 1. Move any card without the mouse

## Narration

Order the rows problem → why this feature → steps → what you get → what you do with it.

32.1 s, 77 words: 2.4 words a second over the film, 3.2–3.9 in speech (Kokoro `af_heart`, speed 1.0).

| Para | Words | Narration | What happens on screen | Why (what the viewer now understands) | Camera (subject, reason) |
| --- | ---: | --- | --- | --- | --- |
| sec0 | 20 | On a full board, moving one card means finding it, grabbing it, and dropping it in exactly the right spot. | The onboarding card fills the frame under the headline; on "On a full board" the camera pulls back and the sprint pours in around it. On "finding" every other card steps back. A cursor grabs it on "grabbing"; `In review` opens a dashed slot on "dropping"; the hand aims too low, goes past, and lands it on "spot". Then the board takes it back. | Problem: doing it by hand means hunting and aiming. | The card, then the whole board, then the three columns the drag crosses. |
| sec1 | 15 | The command palette moves it by name instead. Select the card, and press Command K. | The top bar's `Search ⌘K` lights on "palette". Back on the card, it is selected on "card"; `⌘` `K` are pressed on "Command K". The keys open the dark world from where they are pressed; the card folds into the palette as `ORC-142`. | Why this feature, then the first step: one shortcut, from where you are. | The top bar, then the card. |
| sec2 | 11 | Type what should happen, like move to review, and press Enter. | `move to review` types letter by letter; five actions become two; `↵` is pressed on "Enter" and the row it runs turns solid. | The second step: say the action in words, no menus. | The palette alone, held on the dark world. |
| sec3 | 12 | The card moves itself to In review, and the board makes room. | The chip unfolds back into the card and the dark closes into it: day. Only the two columns are left. The card lifts on "card", flies on "moves"; `In review` makes room and `In progress` closes the gap; one light on "room". | What you get: the same result as the drag, without aiming. | Both columns, leaving and landing. |
| sec4 | 14 | Everyone on the sprint sees it land, so the reviewer can start right away. | On "Everyone" the column turns out to be Alex's screen; Maya's and Jo's slide out from behind it. On "land" the card lands on all of them, with the toast. The others leave; Alex opens the card on "right". | What you do with it: the move is the handoff. | Three screens, then the reviewer's. |
| sec5 | 7 | Orchard. Plan at the speed of thought. | Alex's click opens the dark world once more; the fruit drops into it, then the name and the line. | The product's name, tied to the promise. | None: the end card. |

## Explanatory motion

Motion the product does not have, approved with the script. It may fill the middle of a change, never alter a final UI state.

| Motion | In the product | What we add | Why |
| --- | --- | --- | --- |
| Hand drag, then taken back | Dragging a card | A wandering path to the slot; the board undoes it | Shows the problem without changing the board |
| Cards stepping back | Nothing | Every card but one at 38 % on "finding" and "card" | The eye goes to what is left |
| Lit `Search ⌘K` | Nothing | Accent outline and a pulse on the badge | Says where the palette lives without a second shortcut |
| Key caps | Keys pressed | `⌘` `K` and `↵` caps on screen | Keyboard actions are invisible in a UI |
| Day to dark and back | The palette opens over the board | The world floods from the keys, and drains into the card | Looking and acting are two places; the key is the door |
| Card to chip to card | The palette names the card | The card itself travels into the chip and out | It is the same thing all along |
| Card flight | The card moves instantly | Lift, arc to the slot, settle | Lets the eye follow the card between columns |
| Three screens | Everyone's board updates | The same column on three people's screens | "Synced to 6 people" made visible |

## Cues

Key words and the events they carry. One line each: `` - `clip` `word` → event ``. `df audit` checks them against the generated timeline.

- `sec0` `finding` → every other card steps back
- `sec0` `grabbing` → the cursor grabs the card
- `sec0` `dropping` → `In review` opens a gap and a dashed slot
- `sec0` `spot` → the card settles in the slot
- `sec1` `palette` → `Search ⌘K` lights
- `sec1` `card` → the card is selected
- `sec1` `Command` → `⌘` `K` caps
- `sec1` `K.` → the palette opens
- `sec2` `move` → typing starts
- `sec2` `Enter` → `↵` pressed, the palette closes
- `sec3` `moves` → the card flies to `In review`
- `sec3` `room` → the light on the landed card
- `sec4` `Everyone` → the column becomes one of three screens
- `sec4` `land` → the card lands on every screen
- `sec4` `right` → Alex opens the card

## Revisions

| Where | Before | After | Why (who, date) |
| --- | --- | --- | --- |
| All | 22 s, opens on the promise ("at the speed of your keyboard"), Kokoro at 0.92 | 33 s in teaching order: problem, why, steps, result, what next; speed 1.0 | Teaching order and denser narration (user feedback 2026-11-17) |
| sec0 | "…dragging it all the way across." | "…dropping it in exactly the right spot." | The onboarding card fills the frame under the headline; on "On a full board" the camera pulls back and the sprint pours in around it. On "finding" every other card steps back. A cursor grabs it on "grabbing"; `In review` opens a dashed slot on "dropping"; the hand aims too low, goes past, and lands it on "spot". Then the board takes it back. | Problem: doing it by hand means hunting and aiming. | The card, then the whole board, then the three columns the drag crosses. |
| sec1 | Nothing on screen during "The command palette moves it by name instead." | `Search ⌘K` lights in the top bar | The top bar's `Search ⌘K` lights on "palette". Back on the card, it is selected on "card"; `⌘` `K` are pressed on "Command K". The keys open the dark world from where they are pressed; the card folds into the palette as `ORC-142`. | Why this feature, then the first step: one shortcut, from where you are. | The top bar, then the card. |
| Picture | A black stage, a tilted window, one white board for 20 s | Two worlds (day, dark), one card that carries the film, three screens for "everyone" | Flat camera, weak colour, no premium feel (user feedback 2026-12-03) |
