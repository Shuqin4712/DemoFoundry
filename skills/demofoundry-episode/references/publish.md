# Publish

Only after the user accepts the preview, in both modes. The result is one folder, `<episode>/publish/`, with everything a channel needs.

## What goes in it

| File | Made by | Notes |
| --- | --- | --- |
| `<episode>.mp4` | `df render`, copied by `df publish` with fast start | The film |
| `<episode>.srt` | `df publish` | From the same word times the picture uses |
| `<episode>-cover.png` | `df cover` | From the product's own `kit/cover/template.html` |
| `<episode>-clip.mp4` | `df publish` | 5–15 s, the single best moment, for social posts |
| `<episode>-clip.gif` | `df publish` | 3–8 s, for READMEs and docs |
| `copy.md` | You | Title, description, chapters, tags |
| `manifest.json` | `df publish` | What is there, loudness, and what is missing |

## Steps

```bash
df render <episode> --quality high
df render-check <episode>              # narration complete, loudness
df cover <episode>
df publish <episode>
```

1. **Render and check.** `render-check` measures the film, not the sources. It fails when a clip is missing or cut, or the loudness is outside -16 LUFS ±1, and names the gain to change in `kit/series.py`; fix that and render again. `df master <film> <out>` is for a film that cannot be rendered again, in review mode, on the user's say.
2. **Cover.** The first cover of a product is designed with the product, like its opening: `kit/cover/template.html`, a 1920×1080 page whose `{{KEY}}` fields `df cover` fills from the `cover` block of `publish/publish.json`. Make it a still from the film's world (the product's real UI, its accent, one short headline in the viewer's words), not a generic template. Later episodes reuse the template and change only its fields. Look at the PNG before moving on.
3. **Clip and GIF.** In `publish/publish.json`, `clip` and `gif` each take `start` and `end`. Pick the moment where the result appears, not the opening.
4. **Copy.** `publish/copy.md`, each part in its own fenced block so it can be copied cleanly:
   - **Title:** at most 100 characters, 70 preferred, saying the benefit in the viewer's words ("Move any card without touching the mouse"), not the feature name alone.
   - **Description:** two or three sentences: the problem, what the feature does, what the viewer gets. Do not repeat the narration. Credit the music here if its licence asks.
   - **Chapters:** only if there are three or more, each at least 10 s, starting at `0:00`.
   - **Tags:** the product, the feature, the task.
5. **Assemble.** `df publish <episode>` copies, cuts and exports, then lists anything missing. Fix what it lists; never invent a missing piece to make the list empty.

Watch the published film once from start to end (review: with the user; auto: look at a contact sheet of the published file). A render can be wrong when every source file is right.
