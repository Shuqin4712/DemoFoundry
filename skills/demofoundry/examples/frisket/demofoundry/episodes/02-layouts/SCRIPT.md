# Script · layouts

## Message

Start from the selling point in `kit/PRODUCT.md` and its feature in `kit/map.json` (`df kit map`). Its problem, path, output and "then" are the spine of the film.

- Message, in the viewer's words: Test a style in real pages and fix the overflow before it ships.
- Audience, and what they already know: the same designers and developers, who have a style of their own now (Film 1); they know what overflow is, so it is shown, not explained.
- Angle, the one real task that proves it: Headline Tight on a magazine's article, on the web, on a phone and on its poster.
- Story: hook and fix, because the feature catches a failure; the hook is the failure itself, on the phone, in the first five seconds.
- Demo case, and why it shows the feature clearly: "The unforgettable overture", one word a line, as the magazine's app sets its article headers. "unforgettable" is the one word too long for a 390 px phone: at 68 px, weight 860, slant −8, optical size 96 it is 382.7 px wide at width 62, in a 346 px column, so 37 px over; at width 42 it is 345.6 px and fits. Measured in Chrome with the kit's Roboto Flex, in the generated film itself. The web article and the poster fit at both widths, so only one page needs the fix and the fix breaks nothing.
- Selling point in `kit/PRODUCT.md`: 4. Catch overflow before it ships; feature in `kit/map.json`: `test-layouts`

## Narration

48.6 s, 103 words: 2.1 words a second over the film, 2.2–3.4 in speech (Kokoro `af_bella`, speed 1.0; six numbers are read out, so the counts run low).

| Para | Words | Narration | What happens on screen | Why (what the viewer now understands) | Camera (subject, reason) |
| --- | ---: | --- | --- | --- | --- |
| sec0 | 18 | Headline Tight looks right on the specimen. On a phone, one long word can run off the screen. | "One style. Every page." arrives in Headline Tight at width 151, running off the frame, and pulls in to fit on "Tight". Under it the specimen. On "On" a hard cut to the phone, where "unforgettable" runs past its column; on "run" the line is marked, on "screen" the phone's verdict lights. | Problem, in five seconds: a style can fit one place and break another. | The specimen; then the phone. |
| sec1 | 15 | Layouts sets your style in real pages, so the problem shows here, not after launch. | The camera pulls back: the Layouts tab lights on "Layouts", the three pages light in turn on "real", the phone's overflow lights on "shows". | Why this feature: every page, at its real width, says whether it fits. | The tabs and the three pages. |
| sec2 | 11 | The web article at 1280 pixels fits. So does the A2 poster. | Web article is clicked on "web"; its page opens; its Fits lights on "fits". Poster is clicked on "A2"; its Fits lights on "poster". | The steps: open each page; two already fit. | Each page beside its verdict. |
| sec3 | 14 | The phone is 390 pixels wide, and unforgettable runs 37 pixels past its column. | Phone is clicked; the long word is marked on "unforgettable"; on "37" the overflow is drawn: a red edge at the column, hatching over the excess, "+37 px"; on "column" the edge stretches. | The one that does not, by exactly how much. | The phone and its verdict. |
| sec4 | 18 | Pull Width from 62 down to 42. The word comes back inside, and the weight stays at 860. | The hand pulls Width from 62 to 42; the word narrows while the hatching shrinks and the excess counts down to +0 px. On "inside" the mark goes, the line turns green, the chip says Fits. On "weight" the 860 lights. | The fix, and that it changes only width. | The word and the slider that fixes it, in one shot. |
| sec5 | 8 | All three layouts now fit, with one style. | Three hard cuts on "three", "layouts" and "fit": web, poster, phone; on "one" every chip's Fits lights. | What you get: one style, every page. | One shot a page. |
| sec6 | 14 | Update style keeps the change, and Export proofs sends all three pages for review. | Update style is clicked; the CSS reads width 42; Headline Tight's row changes to 860 · 42 · −8 · 96 on "keeps". Export proofs is clicked; three proof sheets fan out on "three"; the toast on "review": 3 proofs · Exported for review. | Then: the style is fixed once, everywhere, and the pages go to review. | The button, the row, the proofs. |
| sec7 | 6 | Frisket. Tune the type you have. | The end card from the series. | The product's name, tied to the promise. | None: the end card. |

## Explanatory motion

| Motion | In the product | What we add | Why |
| --- | --- | --- | --- |
| A headline that overflows the frame and is pulled in | Nothing | The film's own headline arrives at width 151, off the frame, and narrows to fit | The film's subject, said by its own type |
| Lines marked | The overflow is drawn at the column | The long line washes red while it is the subject, green once it fits | Points at the word the narration names |
| The edge stretches on "column" | The column edge | A brief stretch of the red edge | Names the column the number is measured against |
| Hard cuts through the pages | Clicking each chip | One shot a page, cut on its word | Three pages in under two seconds |
| Proofs fanning out | The files are written | Three sheets, one per page, each saying Fits | "All three pages" made visible |

## Cues

- `sec0` `Tight` → the headline pulls in to fit the frame
- `sec0` `On` → hard cut to the phone, where the long word runs off
- `sec0` `run` → the long word runs past the column
- `sec0` `screen.` → the phone's verdict lights: the overflow
- `sec1` `Layouts` → the Layouts tab lights
- `sec1` `real` → the three pages light in turn
- `sec1` `shows` → the phone's overflow is the one that shows
- `sec2` `web` → Web article opens
- `sec2` `fits.` → the web article fits
- `sec2` `A2` → Poster opens
- `sec2` `poster.` → the poster fits
- `sec3` `phone` → Phone opens
- `sec3` `unforgettable` → the long word is marked
- `sec3` `37` → the overflow is drawn: +37 px
- `sec3` `column.` → the column edge is drawn down the headline
- `sec4` `Width` → the hand takes the Width knob
- `sec4` `42.` → Width lands on 42
- `sec4` `inside,` → the phone fits: the mark goes, the chip says Fits
- `sec4` `weight` → Weight still reads 860
- `sec5` `three` → hard cut: the web page, and Fits
- `sec5` `layouts` → hard cut: the poster page, and Fits
- `sec5` `fit,` → hard cut: the phone page, and Fits
- `sec5` `one` → every page says Fits, with one style
- `sec6` `Update` → Update style is clicked
- `sec6` `keeps` → Headline Tight's numbers change to 42
- `sec6` `Export` → Export proofs is clicked
- `sec6` `three` → the three proofs fan out
- `sec6` `review.` → the toast: three proofs exported

## Revisions

| Where | Before | After | Why (who, date) |
| --- | --- | --- | --- |
| Product | Kerfline | Frisket | Quoin is taken by a type-tester plugin; Frisket is clear (user, 2026-12-17) |
