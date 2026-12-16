# Orchard

> Orchard is made up for this example, so its kit is its only source and every `evidence` in `map.json` points into `kit/`. In a real product each one names a recording and second, a screenshot, a Figma node, a source file or a URL.
>
> What the interface shows (screens, states, each feature's path and output, evidence) is in `map.json`; `df kit map` prints it. This file says what the map cannot: who, why, and what happens next.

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

- **Problem.** On a full board, moving a card means finding it, dragging it across columns and dropping it on the right spot. Someone who works from the keyboard leaves it every time.
- **Why this feature.** The command palette runs any card action by name, so the hands stay on the keys and the action is the same from any screen.
- **Feature.** `move-card` in `map.json`.
- **Then.** Teammates see the move live, so nobody posts "moved it" in chat and the reviewer can start.

### 2. The board follows up for you

- **Problem.** A card reaches `In review` and sits there until someone remembers to ask a reviewer. Reviews wait on reminders.
- **Why this feature.** An automation turns the team's habit into a rule that runs on every move, so nobody has to remember it.
- **Feature.** `automations` in `map.json`.
- **Then.** The reviewer hears about the work the moment it is ready, so cards spend less time waiting in `In review`.

## Not understood yet

In `map.json`, under `unknown`.
