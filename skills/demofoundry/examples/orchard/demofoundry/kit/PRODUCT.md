# Orchard

> Orchard is made up for this example, so its kit is its only source and every "Evidence" line points into `kit/`. In a real product each one names a recording and second, a screenshot, a Figma node, a source file or a URL.

## In one line

A sprint board for software teams that you can drive from the keyboard.

## Who uses it

Product teams of five to thirty people running two-week sprints: engineers, designers and product managers. They already know boards, columns, cards and sprints, so the films never explain those. They care about not leaving the keyboard and not chasing people for updates.

## What they use it for

Plan a sprint, move work through `Backlog`, `In progress`, `In review` and `Done`, and hand work to whoever acts next. What comes out is a board everyone trusts: when a card moves, the right people already know.

## Words

- Product name: **Orchard**. Tagline: **Plan at the speed of thought.**
- UI terms, exactly as the product writes them: board, card, column, `Backlog`, `In progress`, `In review`, `Done`, `Automations`, `Save rule`.
- Cards are named by their title, never by their id. Narration says "the onboarding card", not "ORC-142".

## Sources

| Source | Gave | Where |
| --- | --- | --- |
| The kit's components | Every screen, label and state in the films | `kit/ui.py`, `kit/css/orchard.css` |
| The kit's authors | Users, problems, what results are used for | This file |

## Selling points

One selling point is one problem a user has, solved by the product. Each becomes one episode. They are listed in the order to make them: the first teaches the gesture the rest assume.

### 1. Move any card without the mouse

Episode: `episodes/01-command-palette`.

- **Problem.** On a full board, moving a card means finding it, dragging it across columns and dropping it on the right spot. Someone who works from the keyboard leaves it every time.
- **Why this feature.** The command palette runs any card action by name, so the hands stay on the keys and the action is the same from any screen.
- **Path.** Select the card → press `⌘K` (the same palette as `Search ⌘K` in the top bar) → the palette opens with `Type a command or search…` → type `move to review` → `Move to In review` is selected → press `↵`.
- **Output.** The card is in `In review`. A toast reads "ORC-142 moved to In review · synced to 6 people".
- **Then.** Teammates see the move live, so nobody posts "moved it" in chat and the reviewer can start.
- **Evidence.** `ui.palette()` (rows, placeholder, `esc`, footer), `ui.top()` (`Search ⌘K`), `ui.card()`, the board in `series.py`.
- **Missing.** Nothing for this episode.

### 2. The board follows up for you

Episode: `episodes/02-automations`.

- **Problem.** A card reaches `In review` and sits there until someone remembers to ask a reviewer. Reviews wait on reminders.
- **Why this feature.** An automation turns the team's habit into a rule that runs on every move, so nobody has to remember it.
- **Path.** `Automations` in the top bar → `New automation` → `When` `Card moves to` `In review` → `Then` `Assign` `Alex Lee` → `And` `Notify` `#review` → `Save rule`. Then drag any card into `In review`.
- **Output.** The rule is saved and runs on every board in `Product`. On the drag, the card is assigned to Alex and Orchard posts "@Alex Redesign the onboarding checklist is ready for your review" in `#review`.
- **Then.** The reviewer hears about the work the moment it is ready, so cards spend less time waiting in `In review`.
- **Evidence.** `ui.top()` (`Automations`), `ui.automation()` (chips, `Save rule`, footer), `ui.channel()`, `ui.card()`.
- **Missing.** Nothing for this episode.

## Not understood yet

- `Cycles` and `Views` are in the sidebar (`ui.sidebar()`), but nothing shows what they do. They are not selling points until a source shows them; ask, never guess.
