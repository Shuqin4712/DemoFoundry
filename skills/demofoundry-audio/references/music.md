# Music

A film with no music is better than a film with music nobody may use. Use a track only when its licence is known and recorded. No track means no music, in both modes.

## Where a track comes from

| Source | Needs | Notes |
| --- | --- | --- |
| The user's own track | The file and its licence | Best: the user already chose and paid for it |
| Upstream `media-use` library | `npx hyperframes auth login` (HeyGen account) | Search by mood and tempo; licence comes with the track |
| Upstream `media-use` generation | A configured music provider and its key | Generated tracks carry that provider's terms |
| A music MCP server the user configured | That server | Save the file, then register it like any other |
| A score written in code | Nothing: it is the kit's own code | Synthesised for each film's exact length and ducked under its narration, like interface sound; needs no licence beyond the repo's. Plainer than a produced track; Frisket's `series.py` (`score`) is one |

- **Review mode:** ask whether they want music and where it should come from, at the `voice` checkpoint. Paid or account-bound sources need their go-ahead before you spend.
- **Auto mode:** use a registered track if the product already has one, otherwise none. Say in the report that the film has no music and why.

A score written in code is written into the episode on every generate (gitignore it, as `assets/sfx/` is) and a variant or format gets its own; say in `assets/bgm/LICENSES.md` that the films' music is code, and where.

Never download a track from a site because it looks free. "Free to listen" is not a licence.

## Register, then fit

```bash
df bgm register <track> demofoundry/assets/bgm/licenses.json --source-url <url> --license "<licence>" --attribution "<credit line>"
df bgm trim <track> <episode seconds> <episode>/assets/bgm/track.wav [--from <s>]
df bgm extend <track> <seconds> <out> --loop-start <s> --loop-end <s>     # only if the track is too short
```

- Register every track before it is used. The ledger keeps the file hash, source, licence and credit line; the credit line goes into `publish/copy.md` if the licence asks for one.
- Always trim from the full source, never from another episode's trim. The fade-out is baked in, so a new episode length needs a new trim.
- Pick a flat track: steady loudness, no big drop. The film's shape comes from volume automation, not the music.
- After `extend`, listen to the seams (review) or name them in the report (auto).

## Mix

The music sits under the narration and the interface sound, never over them.

- **Level.** `demofoundry.json` `mix.bgm_vol` (about 0.3) sets the bed; the series passes the track to `hf.index_html(..., bgm=...)`.
- **Ducking under the voice.** Declarative, never baked into audio: run upstream `media-use`'s `carve.mjs` on the episode (its `references/mixing.md` has current usage), then `df gen <ep> --save-carve` once so regenerating keeps it (`hf.carve`).
- **Moments.** If a beat should land on a musical hit, move the beat in `gen.py` to the hit, never the music. This is optional; a tutorial's timing follows the narration first.

## Loudness

The whole film should land at -16 LUFS, peak -1 dBTP. Get there at the source, not by mastering: generated narration is quiet (Kokoro reads at about -25 LUFS), so the series lifts every narration clip with `vo_chain=hf.gain_limiter(<dB>)` in `hf.index_html` (Frisket: 7.9 dB with `mix.vo_bus` 0.75). Set it once on the first film, with `df render-check`, and every episode inherits it. `df render-check <ep>` fails after render when it is off and says by how many dB to change that gain. `df master <film> <out>` corrects a finished film instead, only in review mode and after the user says so.
