# Narration

Every source ends the same way: an audio file plus optional word times in `voice/`.

## Pick a source

Use the first that applies. `df doctor` shows what is ready.

1. The user's own recording, or audio files already provided: `engine: "import"`. A person reading the script is usually the best voice there is. Ask them to record each paragraph as one take (one file per paragraph, named after it, e.g. `p1.wav`), in a quiet room, at a steady pace. One take of the whole script works too: name it for the paragraphs it covers (`p0-5.wav`, numbered paragraphs in a row) and leave a clear pause between them; import splits it there, and stops if a pause is missing. The pipeline transcribes, aligns every word to the script and cuts at real silences, so small slips are caught, not hidden. Use `tempo` (e.g. 1.04) to tighten a slow read without re-recording.
2. A source the user configured (a key, or an MCP server): generate through it. For an MCP source, call it yourself, save one file per paragraph named after the paragraph id, then import. The engine does not know about MCP.
3. Local Kokoro: `engine: "kokoro"`, the default; set `voice_id` (Frisket: `af_bella`). Free and on this machine. Run `df tts setup` once (with the `local` extra); say first that it downloads about 820 MB: the voice, and the transcriber that times its words.

HeyGen (`engine: "heygen"`) counts as a configured source only when the user has a paid HyperFrames plan or an API key: `npx hyperframes auth status` shows the plan, and a Free account is refused.

When HeyGen refuses or the allowance runs out, tell the user and offer another source. Never subscribe or top up for them, and do not switch free accounts.

## The series voice

The voice belongs to the product, not to one episode: engine, voice, speed, dash pause and aliases are set on the first episode and `df new-episode` copies them from the latest episode. Change them for every episode at once, or not at all.

- **Speed.** A slow voice makes a film feel thin. `df voice measure` reports words a second of speech per paragraph: about 3.2–3.8 suits a tutorial (Kokoro `af_heart` at speed 1.0 measures about 3.6; its speed setting changes this only a little). Below 3 reads as dragging. Fill time with things happening on screen, never with a slower voice.
- **Names.** If a generated voice says the product's name or a term wrong, respell it in the paragraph text the voice reads (`Frisket` → `Fris-ket`) and add the transcriber's spelling to `aliases` (`{"fris ket": "Frisket"}`) so the word check still matches. Keep the correct spelling in `SCRIPT.md`.

## Fill `voice/voice.json`

`paragraphs` holds whole paragraphs. `clips` cuts them in order, and clip texts must add up to the paragraph. Give each clip a `gap_before` and a `gap_reason`.

Read paragraphs whole, never stitched sentence by sentence. Add pauses only where it is crowded.

## Make it

`<ep>` is the episode's folder.

```bash
df tts generate <ep>/voice/voice.json --take t01                 # generated sources
df voice import <ep>/voice/voice.json --take t01 --src <folder>  # recordings
df voice measure <ep>/voice/voice.json --take t01                # report only
df voice layout <ep>/voice/voice.json --take t01                 # gaps changed, nothing regenerated
df voice build <ep>/voice/voice.json --take t01                  # dash pause or clip splits changed
df voice promote <ep>/voice/voice.json --take t01                # approved: take → final
```

HeyGen word times are estimates. The pipeline checks them against the script and cuts at real silence. If it reports no real silence at a cut, merge those clips or change the punctuation and regenerate that paragraph. A dash read with no pause needs a colon or full stop.

## Feedback

Turn listening notes into `voice.json` changes, then rerun. Generating again spends allowance; the others do not.

| Note | Change | Run |
| --- | --- | --- |
| A pause is long or short | `gap_before`, with the reason | `layout` |
| Dashes run together | `dash_pause_ms` | `build` |
| Split or merge | `clips` | `build` |
| All too fast or slow | `speed`, new take | `tts generate` |
| One paragraph too fast | `para_speed`, new take | `tts generate` |
| Wrong word or pronunciation | `paragraphs` and `clips`, plus `SCRIPT.md` | `tts generate` |
| One word needs air | `df voice-pause gap` or `stretch`, then | `build` |

Report what changed, the preview path, total length and anything the script flagged.

## You cannot hear it

An agent cannot listen. What can be measured, measure: `df voice measure` reports missing or extra words, pace and the pause at each punctuation mark, and `df render-check` reports narration completeness and loudness. What cannot (tone, a mispronounced name, a strange stress):

- **Review mode:** the `voice` checkpoint exists for this. Give the user the preview path and ask them to listen before visuals start.
- **Auto mode:** say in the report, plainly, that the voice was checked by measurement only and not by ear.
