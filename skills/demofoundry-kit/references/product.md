# Understand the product

Every film rests on this file. A film made without understanding the product shows the steps the recording happened to show, in the order it happened to show them, and cannot say why any of them matter. The user assumes you already know their product. You do not, so find out before building or scripting anything.

The worked example is `<skills>/demofoundry/examples/frisket/demofoundry/kit/PRODUCT.md`. Read it before writing one.

## Look before asking

Read what is already in reach, and ask only for what it does not tell you:

- The product repo you are installed in: README, docs, routes or screens, UI strings, component names, design tokens.
- Anything the user already gave: recordings (speech in them is raw material: `npx hyperframes transcribe <file>`), screenshots, a Figma link, a URL.
- The product's public site or docs, if the user named it.

## Ask for two things

**Sources** show what the product looks like and how it is used. **Capabilities** say what it is for. Ask for both in one message, in plain words, and say what each is for. For example:

> Before I build anything I need to understand the product. Could you send:
>
> 1. **What it looks like and how it is used**: a screen recording of the features you want films about (best), screenshots, a Figma link, or a URL I can open (with a test account, if one is needed).
> 2. **What it is for**: who uses it, the features you want to show, the problem each one solves, and what users do with the result.
>
> I have already read the repo's README and the screen components, so I know the main screens; I am missing who it is for and which features matter most.

Never send a questionnaire. Ask only what is still missing, and say what you already know so the user does not repeat it.

Which source governs what, and how to store it: [evidence.md](evidence.md).

## Write `kit/PRODUCT.md`

Sections, in this order, as in Frisket: one line, who uses it, what they use it for, words, sources, selling points. Write it in the product's own language for the films (English unless the user says otherwise). What the interface shows (each feature's path and output, the evidence, what is not understood yet) goes in `map.json` beside it, once ([map.md](map.md)).

**A selling point is one problem a user has, solved by the product.** It is the unit of an episode. A feature that solves two problems is two selling points; three features that together solve one problem are one. Each one has:

| Field | Says |
| --- | --- |
| Problem | What goes wrong or is slow without it, concretely enough to show on screen |
| Why this feature | Why this way of solving it, against how people do it now |
| Feature | Its id in `map.json`, where its path (every step, UI text exact), its output and its evidence are. If no source shows the output itself (a file saved, a clipboard, a message sent), read the code that produces it before claiming what it contains |
| Then | What the user does with the result. This is where a film ends |

The difference between a useful entry and a useless one:

| Field | Useless | Useful |
| --- | --- | --- |
| Problem | "Users want to be more productive." | "A card reaches `In review` and sits there until someone remembers to ask a reviewer." |
| Why this feature | "It is powerful and flexible." | "The rule runs on every move, so nobody has to remember." |
| Path (map) | "Open the palette and run the command." | `card.selected` → `⌘K` → `palette.open` → type `move to review` → `palette.filtered` → `↵` → `card.in-review` |
| Output (map) | "The task is done." | "The card is in `In review`; a toast reads 'ORC-142 moved to In review · synced to 6 people'." |
| Then | "Saves time." | "Teammates see the move live, so nobody posts 'moved it' in chat and the reviewer can start." |

The useless versions could describe any product. If an entry could, it is not understood yet. Concrete detail belongs in the understanding and in the picture, not in the narration: the film shows the value or the toast, it does not read them out.

**Prefer selling points whose result shows.** A viewer with the sound off should see the screen before and after differ. A result that is invisible or happens later (a reminder that fires in three days, a setting saved) is a weaker film than one that changes the screen; if it is worth a film anyway, show its consequence, not the waiting.

**Order the selling points** by what a viewer needs first: a later episode may assume an earlier one's gesture, never the other way round.

**`unknown`** in the map lists what you saw but cannot explain: a sidebar item with no source, a button whose result nothing shows. Keeping it visible is how gaps get asked about instead of guessed.

## Modes

- **Review.** Ask for what is missing. Show the selling points and their order to the user, and change them until the user agrees. Read their corrections closely: they are the product's owner.
- **Auto.** Take everything from the sources. What cannot be read stays a state with no evidence or an `unknown` in the map, and goes in the report. Never fill a gap with a plausible guess. If the selling point the user asked for has no path you can show, stop and say what is needed.

In both modes, collecting more sources yourself (a URL, the product running locally) is better than guessing. A paid action, a real account's data, or anything that sends messages needs the user's go-ahead first.

## Keep it current

- An episode's script starts from its selling point here and its feature in the map. If the episode finds something new (a step, an exact label, a better "then"), update the file it belongs in, in the same change.
- A product change that alters a path changes the map first, then the kit, then the films that show that path (`df kit map` lists them under the feature).
