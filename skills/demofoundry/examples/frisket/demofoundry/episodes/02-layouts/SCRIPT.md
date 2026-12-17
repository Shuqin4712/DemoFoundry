# Script · layouts

## Message

Start from the selling point in `kit/PRODUCT.md` and its feature in `kit/map.json` (`df kit map`). Its problem, path, output and "then" are the spine of the film.

- Message, in the viewer's words: Test a style in real pages and fix the overflow before it ships.
- Audience, and what they already know: the same designers and developers, who have a style of their own now (Film 1); they know what overflow is, so it is shown, not explained.
- Angle, the one real task that proves it: Headline Tight on a magazine's article, on the web, on a phone and on its poster.
- Story: hook and fix, because the feature catches a failure; the hook is the failure itself, on the phone, in the first five seconds.
- Demo case, and why it shows the feature clearly: "The unforgettable overture", one word a line, as the magazine's app sets its article headers. "unforgettable" is the one word too long for a 390 px phone: at 68 px, weight 860, slant −8, optical size 96 it is 382.7 px wide at width 62, in a 346 px column, so 37 px over; at width 42 it is 345.6 px and fits. Measured in Chrome with the kit's Roboto Flex, in the generated film itself. The web article and the poster fit at both widths (at width 62 the poster's headline, 88 px, has 17 px to spare in its column), so only one page needs the fix and the fix breaks nothing.
- Selling point in `kit/PRODUCT.md`: 4. Catch overflow before it ships; feature in `kit/map.json`: `test-layouts`

## Narration

27.6 s, 53 words (Kokoro `af_bella`, speed 1.0). The narration says only what the picture cannot: the excess and the verdicts are on screen, so they are not read out, and nothing is summed up.

| Para | Words | Narration | What happens on screen | Why (what the viewer now understands) | Camera (subject, reason) |
| --- | ---: | --- | --- | --- | --- |
| sec0 | 12 | Headline Tight looks right on the specimen. On a phone, it breaks. | "One style. Every page." arrives in Headline Tight at width 151, running off the frame, and pulls in to fit on "Tight". Under it the specimen. On "On" a hard cut to the phone: "unforgettable" runs past its column, and Frisket's red edge, hatching and "+37 px" are already there; on "breaks" the line is marked. | Problem, in four seconds. | The specimen; then the phone. |
| sec1 | 10 | Layouts sets your style in real pages before anything ships. | The camera pulls back to Layouts: the tab lights on "Layouts", the three pages light in turn on "real". | Why this feature: every page, at its real width, gives its verdict. | One held shot: the tabs, the three verdicts, the open page. |
| sec2 | 10 | The article fits. So does the poster. The phone doesn't. | Each page is clicked on its word, in the same held shot: the article and the poster open with Fits; the phone opens with its overflow. | Which pages break, at a glance. | Held. |
| sec3 | 8 | Narrow the width until the long word fits. | The hand pulls Width down; the word narrows while the hatching shrinks and the excess counts down, on the mark and on the chip. On "fits" the mark goes, the line turns green, the chip says Fits. | The fix. | The word, its slider and Update style, together. |
| sec4 | 11 | Update style keeps it. Export proofs sends every page for review. | Update style is clicked: the edited mark clears. Export proofs is clicked; one proof a page fans out; the toast: 3 proofs · Exported for review. | Then: the style is fixed once, and the pages go to review. | The button, then the proofs. |
| sec5 | 6 | Frisket. Tune the type you have. | The end card from the series. | The product's name, tied to the promise. | None: the end card. |

## Explanatory motion

| Motion | In the product | What we add | Why |
| --- | --- | --- | --- |
| A headline that overflows the frame and is pulled in | Nothing | The film's own headline arrives at width 151, off the frame, and narrows to fit | The film's subject, said by its own type |
| Lines marked | The overflow is drawn at the column | The long line washes red while it is the subject, green once it fits | Points at the word the narration names |
| The edge stretches on "breaks" | The column edge | A brief stretch of the red edge | Points at where it breaks |
| A countdown on two places | The overflow mark and the chip | Both count the excess down while the slider moves | The fix is seen working, not announced |
| Proofs fanning out | The files are written | Three sheets, one per page, each saying Fits | "All three pages" made visible |

## Cues

- `sec0` `Tight` → the headline pulls in to fit the frame
- `sec0` `On` → hard cut to the phone: the long word runs past its column
- `sec0` `breaks.` → the long word is marked
- `sec1` `Layouts` → the Layouts tab lights
- `sec1` `real` → the three pages light in turn
- `sec2` `article` → Web article opens; it fits
- `sec2` `poster.` → Poster opens; it fits
- `sec2` `phone` → Phone opens: the overflow
- `sec3` `Narrow` → the hand takes the Width knob
- `sec3` `fits.` → the word fits: the mark goes, the verdict turns to Fits
- `sec4` `Update` → Update style is clicked; the edited mark clears
- `sec4` `Export` → Export proofs is clicked
- `sec4` `every` → one proof a page fans out
- `sec4` `review.` → the toast: three proofs exported

## Revisions

| Where | Before | After | Why (who, date) |
| --- | --- | --- | --- |
| Product | Kerfline | Frisket | Quoin is taken by a type-tester plugin; Frisket is clear (user, 2026-12-17) |
| Narration, camera | 103 words: "37 pixels past its column", "from 62 down to 42", "the weight stays at 860", "All three layouts now fit, with one style"; a glide to each page | 53 words, no values, nothing summed up; one held shot for the three pages; the excess counts down on the mark and the chip | Padded, repeated, machine-sounding narration (user, 2026-12-17) |
| Poster layout | Headline at 112 px: about 630 px in a 512 px column, an overflow the film called a fit | 88 px: 17 px to spare at width 62, measured | The film contradicted its own picture (user, 2026-12-17) |
