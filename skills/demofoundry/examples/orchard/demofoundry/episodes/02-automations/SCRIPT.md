# Script · automations

## Message

Start from the selling point in `kit/PRODUCT.md`. Its problem, path, output and "then" are the spine of the film.

- Message, in the viewer's words: Reviews start themselves; nobody has to remember to ask.
- Audience, and what they already know: the same product teams; they have seen episode 1, so they know the board and moving a card. Rules and triggers are new to them.
- Angle, the one real task that proves it: make "moved to In review" ask Alex and tell the review channel, then move a real card.
- Story: hook and recall, because the feature removes a wait: the hook shows a card waiting days, the end shows the next card's review asked for in the same second.
- Demo case, and why it shows the feature clearly: ORC-128 waiting in `In review` for the hook; the onboarding card dragged from `In progress` for the proof. The rule's three lines are each one spoken clause, so it fills in as it is said.
- Selling point in `kit/PRODUCT.md`: 2. The board follows up for you

## Narration

Order the rows problem → why this feature → steps → what you get → what you do with it.

35.8 s, 86 words: 2.4 words a second over the film, 2.7–3.7 in speech (Kokoro `af_heart`, speed 1.0).

| Para | Words | Narration | What happens on screen | Why (what the viewer now understands) | Camera (subject, reason) |
| --- | ---: | --- | --- | --- | --- |
| sec0 | 18 | A card lands in In review, and then it waits, until someone remembers to ask for a review. | The report card fills the frame; the camera pulls back to the board it sits on, then comes close. "Waiting 1 day" appears on "waits"; the light leaves and comes back twice, and it is 3 days. | Problem: review depends on someone's memory. | The card, the board, then the column it waits in. |
| sec1 | 14 | An automation turns that reminder into a rule. Open Automations from the top bar. | On "turns" the badge becomes a rule chip, "Ask a reviewer, every time". The cursor clicks `Automations` in the top bar; the click opens the dark world and the `New automation` sheet. | Why this feature: a reminder becomes a rule. And where it lives. | The card, then the top bar. |
| sec2 | 18 | When a card moves to In review, assign Alex, and notify the review channel. Then save the rule. | Each chip fills on its word: `Card moves to`, `In review`, `Assign`, `Alex Lee`, `Notify`, `#review`. `Save rule` is clicked on "save" and the toggle turns on. | The steps: the rule is the sentence you would say. | The sheet alone, held on the dark world. |
| sec3 | 13 | Now drag any card into review, and the rule runs on its own. | The sheet goes into the column it now watches; day again. The cursor drags the onboarding card into `In review`; "Automation ran" pops on "runs". | What you get: an ordinary drag now carries the follow-up. | Both columns, leaving and landing. |
| sec4 | 16 | Alex is asked right away, and the channel hears about it, with no reminder from anyone. | The assignee flips to Alex on "asked". `#review` slides in beside the card; on "channel" Orchard posts in it; Alex answers "On it." On "reminder" the card says "Review asked just now"; the report card below still says "Waiting 3 days". | What you do with it: nothing. The wait is gone, and the hook's card shows what it was. | The card and the channel, side by side. |
| sec5 | 7 | Orchard. Plan at the speed of thought. | Series closing, from Alex's avatar. | The product's name. | None: the end card. |

## Explanatory motion

| Motion | In the product | What we add | Why |
| --- | --- | --- | --- |
| "Waiting N days" and two nights | Nothing | A badge on the waiting card; the light leaves and comes back per day | Makes an invisible wait visible; the badge turning into a chip says the rule replaces the reminder |
| Day to dark and back | The sheet opens over the board | The world floods from the click, and drains into the column the rule watches | Looking and acting are two places |
| Chips filling on words | Chips are picked from menus | Each chip appears filled on its spoken word | The rule reads as the sentence the narration says; the menus would add steps that teach nothing |
| Assignee flip | The avatar changes | It turns over and swells once | The proof is 24 px wide in the product |
| "Review asked just now" | Nothing | A badge on the moved card, above the one that waited 3 days | Recall: before and after in one frame |

## Cues

- `sec0` `waits,` → the waiting badge appears
- `sec1` `turns` → the waiting badge becomes a rule
- `sec1` `Automations` → Automations clicked in the top bar
- `sec2` `moves` → chip fills: When Card moves to
- `sec2` `review,` → chip fills: In review
- `sec2` `assign` → chip fills: Then Assign
- `sec2` `Alex,` → chip fills: Alex Lee
- `sec2` `notify` → chip fills: And Notify
- `sec2` `channel.` → chip fills: #review
- `sec2` `save` → the rule switches on and Save rule is pressed
- `sec3` `drag` → the cursor grabs the onboarding card
- `sec3` `runs` → Automation ran on the card
- `sec4` `asked` → the card is assigned to Alex
- `sec4` `channel` → Orchard posts in the channel
- `sec4` `reminder` → recall: asked just now, against three days

## Revisions

| Where | Before | After | Why (who, date) |
| --- | --- | --- | --- |
| All | 24 s, opens on the slogan, the sheet appears without an entry point | 36 s in teaching order; the problem is shown (a card waiting), `Automations` is clicked in the top bar | Teaching order and a real path (user feedback 2026-11-17; `PRODUCT.md` listed the missing entry point) |
| Kit | No way into Automations | `Automations` button in the top bar (`ui.AUTO_BTN`) | The path must be one a user can take |
| Picture | A black stage, a tilted window, the wait told only by a badge | Two worlds, nights passing over the waiting card, the channel shown instead of a toast | Flat camera, weak colour, no premium feel (user feedback 2026-12-03) |
