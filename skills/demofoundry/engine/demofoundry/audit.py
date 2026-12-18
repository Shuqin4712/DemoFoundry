"""Picture audits: what ``hyperframes check`` cannot see. Auto runs them before the preview.

  demofoundry audit <episode> [--only still,gaps,overlap,framing,flash,cues,type] [--step 0.5] [--max-hold 1.5] [--min-gap 1.0]

  still    the picture barely changes for longer than --max-hold, from real frames
  gaps     narration plays while no animation runs, from the real timelines
  overlap  elements cover each other on screen, from projected bounding boxes
  framing  a shot's subject is too small on screen to read, or sits off centre (needs ``subjects``)
  flash    something shows, vanishes and then enters, from real frames around each entrance
  cues     a cue listed in SCRIPT.md has no picture event on its word (gen.py's w.event)
  type     the film's own type (anything marked data-df-type) is too small, too faint, too brief to read,
           cut off by the frame, or covers the interface, from the DOM and real frames

The type floors are the same for every film, however its type is designed: they are measured
on each piece while it holds still (entrances and exits move through anything), and every piece
must hold still somewhere, long enough to be read.

A full run records the result in ``episode.json`` against the generated files, so
regenerating asks for a new audit. A failure stops the episode; ``--only`` records nothing.

Rules are in ``<episode>/audit-rules.json``, in episode time:
  holds:       [[t0, t1, "reason"], …]      stillness that is meant (a result to read, the end card)
  categories:  {name: [css selectors]}      elements to measure; at least one is required
  static:      {name: [[x, y, w, h], …]}    screen elements outside the compositions
  static_hide: [[t0, t1], …]                windows where those are faded out
  allow:       [[a, b], …]                  categories that may overlap ("*" = any)
  skip:        [[t0, t1], …]                not audited (3D poses: tilted boxes overlap by nature)
  peripheral:  [category, …]                may cover a "node" that is not this shot's subject
  subjects:    [[t0, t1, [ids]], …]         what each shot is about; covering one still fails
  min_area:    px² of intersection that counts (default 300)
  min_subject: smallest share of the frame the subjects' box may fill, on its larger side (default 0.3)
  max_offset:  px (at 1080p) the subjects' box centre may sit from the optical centre (default 48)
  off_centre:  [[t0, t1, "reason"], …]       subjects placed off centre on purpose (room for a toast, a label)
  min_type:    px (at 1080p) the smallest letters of the film's type may be on screen (default 28)
  min_contrast: lightest to darkest luminance across a piece of type, as a contrast ratio (default 3)
  min_read:    seconds a piece of type holds still, plus 0.2 s a word (default 1.0)
  bleed:       [ids]                         type that runs off the frame's edge on purpose
  covered:     [[t0, t1, "reason"], …]      a world or a sheet hides the interface: type may lie where it was
  The interface type may not lie on is the categories; ``allow`` with "type" lets it lie on one.

It sees that nothing moved or that boxes collide, not whether a shot is good. Passing
does not replace looking at the film.
"""
import argparse
import functools
import hashlib
import http.server
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading

import numpy as np

from . import episode, io, plan, serve, which
from .render import hf_command

KINDS = ('still', 'gaps', 'overlap', 'framing', 'flash', 'cues', 'type')
RULES = 'audit-rules.json'
PX_DELTA = 10                # a pixel counts as changed above this
STILL_PCT = 0.6              # % of pixels changed; a cursor moving alone is about 0.5
SET_ACTIVE = 0.3             # a zero-length tl.set reads as a change for this long
FAILED = 'audit failed'
MIN_SUBJECT = 0.3            # subjects fill at least this much of the frame's larger side
MAX_OFFSET = 48              # px at 1080p a subject group's centre may sit from the optical centre (talkcraft layout P1)
CUE_TOL = 1.0                # an event this close to its word counts as landing on it
TYPE_STEP = 0.1              # s between type samples
MIN_TYPE = 28                # px at 1080p: the film's smallest type, the size lens.Frame asks of interface text
MIN_CONTRAST = 3.0           # WCAG's floor for large text
MIN_READ, READ_WORD = 1.0, 0.2
SETTLED_PX = 3               # a piece moving less than this between samples holds still


# ───────────────────────── measures ─────────────────────────
def changed_pct(frames):
    """% of pixels changed between consecutive greyscale frames; the first frame scores 0."""
    f = frames.astype(np.int16)
    return [0.0] + list((np.abs(np.diff(f, axis=0)) > PX_DELTA).mean(axis=(1, 2)) * 100)


def holds(times, scores, step, max_hold, threshold=STILL_PCT):
    """Spans where the picture stays under ``threshold`` for longer than ``max_hold``."""
    spans, run = [], None
    for t, s in zip(times, scores):
        if s < threshold:
            run = t - step if run is None else run
            continue
        if run is not None and t - run > max_hold:
            spans.append((round(run, 2), round(t, 2)))
        run = None
    if run is not None and times[-1] - run > max_hold:
        spans.append((round(run, 2), times[-1]))
    return spans


def reason_for(span, allowed):
    return next((h[2] for h in allowed if span[0] >= h[0] - .25 and span[1] <= h[1] + .25), None)


def gaps(intervals, clips, minimum, step=0.05):
    """Spans during narration with no animation running."""
    out, start = [], None
    end = max((c['start'] + c['dur'] for c in clips), default=0)
    for t in (i * step for i in range(int(end / step) + 2)):
        spoken = any(c['start'] <= t < c['start'] + c['dur'] for c in clips)
        moving = any(a <= t <= b for a, b in intervals)
        if spoken and not moving:
            start = t if start is None else start
            continue
        if start is not None and t - start >= minimum:
            out.append((round(start, 2), round(t, 2)))
        start = None
    return out


def spans(hits, step):
    """Merge per-sample collisions into [{pair, t0, t1, max}] spans."""
    last, out = {}, []
    for h in hits:
        pair = ' × '.join(sorted((h['a'], h['b'])))
        s = last.get(pair)
        if s and h['t'] - s['t1'] <= step + 1e-6:
            s['t1'], s['max'] = h['t'], max(s['max'], h['area'])
        else:
            last[pair] = {'pair': pair, 't0': h['t'], 't1': h['t'], 'max': h['area']}
            out.append(last[pair])
    return sorted(out, key=lambda s: s['t0'])


# ───────────────────────── episode ─────────────────────────
def digest(ep):
    """Hash of the generated picture; a new generate invalidates an old audit."""
    h = hashlib.sha256()
    for p in [Path(ep) / 'index.html', *sorted(Path(ep).glob('compositions/frames/*.html'))]:
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def scenes(index):
    tags = re.findall(r'<div[^>]*data-composition-src="[^"]+"[^>]*>', index)
    get = lambda tag, a: re.search(a + r'="([^"]*)"', tag).group(1)
    return [{'id': get(t, 'data-composition-id'), 'src': get(t, 'data-composition-src'),
             'start': float(get(t, 'data-start')), 'duration': float(get(t, 'data-duration'))} for t in tags]


def film(ep):
    if not (Path(ep) / 'index.html').is_file():
        sys.exit(f'✗ no index.html in {ep}: generate first')
    index = io.read(ep, 'index.html')
    root = re.search(r'<div id="root"[^>]*>', index).group(0)
    return {'index': index, 'duration': float(re.search(r'data-duration="([\d.]+)"', root).group(1)),
            'canvas': [int(re.search(r'data-width="(\d+)"', root).group(1)), int(re.search(r'data-height="(\d+)"', root).group(1))],
            'gsap': re.search(r'<script src="([^"]*gsap[^"]*)"', index).group(1), 'scenes': scenes(index)}


def load_rules(ep):
    p = Path(ep) / RULES
    if not p.is_file():
        sys.exit(f'✗ no {RULES} in {ep}')
    return json.loads(p.read_text(encoding='utf-8'))


def clip_layout(ep):
    p = Path(ep) / 'voice/final/layout.json'
    if not p.is_file():
        sys.exit(f'✗ no {p}: promote a take first')
    return json.loads(p.read_text(encoding='utf-8'))['clips']


# ───────────────────────── runs ─────────────────────────
def frames_at(ep, times, work, size=(480, 270)):
    """Greyscale frames at ``times``, one array per time, ``size`` pixels."""
    r = subprocess.run([*hf_command(), 'snapshot', str(ep), '--at', ','.join(map(str, times)), '--no-end', '--keep',
                        '--describe', 'false', '-o', str(work)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        sys.exit(f'✗ snapshot failed:\n{r.stderr[-1500:]}')
    grey = []
    for t in times:
        name = f'at-{t:g}s.png'
        raw = subprocess.run([which.ffmpeg(), '-v', 'error', '-i', str(Path(work) / name), '-vf', f'scale={size[0]}:{size[1]}',
                              '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
        grey.append(np.frombuffer(raw, np.uint8).reshape(size[1], size[0]))
    return np.stack(grey)


def cue_events(ep):
    p = Path(ep) / '_build' / 'cues.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else []


def explain(span, rules, events):
    """Why a still span is fine: a written hold, a skipped range, or a cued event inside it.
    A cued state change (a switch flips, a chip fills) is an event even when it changes
    too few pixels to register as motion."""
    why = reason_for(span, rules.get('holds', []))
    if why:
        return why
    for sk in rules.get('skip', []):
        if span[0] >= sk[0] - .25 and span[1] <= sk[1] + .25:
            return 'skipped' + (f': {sk[2]}' if len(sk) > 2 else '')
    inside = [e for e in events if span[0] - .25 <= e['t'] <= span[1] + .25]
    if inside:
        return 'cued: ' + '; '.join(f'"{e["word"]}" → {e["what"]}' for e in inside)
    return None


def run_still(ep, info, a, rules):
    work = Path(ep) / '_build/runtime-state/audit/still'
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    times = [round(i * a.step, 3) for i in range(1, int(info['duration'] / a.step) + 1)]
    found = holds(times, changed_pct(frames_at(ep, times, work)), a.step, a.max_hold)
    events, bad = cue_events(ep), []
    print(f'still: {len(found)} hold(s) over {a.max_hold}s, {sum(t1 - t0 for t0, t1 in found):.1f}s of {info["duration"]}s')
    for s in found:
        why = explain(s, rules, events)
        print(f'  {s[0]:7.2f}–{s[1]:7.2f}  ' + (f'ok: {why}' if why else 'UNEXPLAINED'))
        if why is None:
            bad.append(s)
    return bad


def probe(ep, info, rules, step, categories, type_job=None):
    """Load every composition in headless Chrome: tween intervals and raw collisions."""
    handler = functools.partial(serve.Handler, directory=str(ep))
    with http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        job = {'base': f'http://127.0.0.1:{server.server_address[1]}/', 'gsap': info['gsap'], 'scenes': info['scenes'],
               'canvas': info['canvas'], 'step': step, 'rules': {**rules, 'categories': categories}, 'type': type_job}
        script = Path(__file__).with_name('probe.mjs')
        env = {**os.environ, 'PUPPETEER_MODULE': which.puppeteer(), 'CHROME_BIN': which.headless_chrome()}
        r = subprocess.run([which.node(), str(script)], input=json.dumps(job), capture_output=True, text=True,
                           encoding='utf-8', errors='replace', env=env)
        server.shutdown()
    if r.returncode:
        sys.exit(f'✗ picture probe failed:\n{r.stderr[-1500:]}')
    return json.loads(r.stdout)


def run_gaps(result, clips, a, rules, events=()):
    found = gaps(result['motion'], clips, a.min_gap)
    print(f'gaps: {len(found)} span(s) of narration over a still timeline, {a.min_gap}s or longer')
    bad = []
    for s in found:
        why = explain(s, rules, events)
        print(f'  {s[0]:7.2f}–{s[1]:7.2f}  ' + (f'ok: {why}' if why else 'UNEXPLAINED'))
        if why is None:
            bad.append(s)
    return bad


def small(samples, minimum):
    """Times when the shot's subjects fill less than ``minimum`` of the frame."""
    return [s for s in samples if s['size'] < minimum]


def small_spans(samples, step):
    """Merge neighbouring small samples of the same subjects into [{subjects, t0, t1, smallest}]."""
    out = []
    for s in samples:
        ids = ','.join(s['ids'])
        last = out[-1] if out else None
        if last and last['subjects'] == ids and s['t'] - last['t1'] <= step + 1e-6:
            last['t1'], last['smallest'] = s['t'], min(last['smallest'], round(s['size'], 2))
        else:
            out.append({'subjects': ids, 't0': s['t'], 't1': s['t'], 'smallest': round(s['size'], 2)})
    return out


def off_centre(samples, limit):
    """Merge samples whose subjects' centre sits more than ``limit`` px from the optical centre."""
    out = []
    for s in samples:
        dx, dy = s.get('off', (0, 0))
        if max(abs(dx), abs(dy)) <= limit:
            continue
        ids, last = ','.join(s['ids']), out[-1] if out else None
        if last and last['subjects'] == ids and s['t'] - last[1] <= 0.75:
            last[1] = s['t']; last['worst'] = max(last['worst'], max(abs(dx), abs(dy)))
        else:
            out.append({0: s['t'], 1: s['t'], 'subjects': ids, 'worst': max(abs(dx), abs(dy)), 'off': (dx, dy)})
    return out


def run_framing(result, rules, step, height=1080):
    minimum = rules.get('min_subject', MIN_SUBJECT)
    found = small_spans(small(result.get('subjects', []), minimum), step)
    print(f'framing: {len(found)} span(s) where the subject fills under {minimum:.0%} of the frame')
    for s in found:
        print(f'  {s["t0"]:7.2f}–{s["t1"]:7.2f}  {s["subjects"]} fills {s["smallest"]:.0%}')
    limit = rules.get('max_offset', MAX_OFFSET) * height / 1080
    allowed, bad = rules.get('off_centre', []), []
    spans = off_centre(result.get('subjects', []), limit)
    print(f'centre: {len(spans)} span(s) where the subject sits over {limit:.0f}px from the optical centre')
    for s in spans:
        why = reason_for((s[0], s[1]), allowed)
        print(f'  {s[0]:7.2f}–{s[1]:7.2f}  {s["subjects"]} off by {s["off"][0]:+d},{s["off"][1]:+d} px  ' + (f'ok: {why}' if why else 'UNEXPLAINED'))
        if why is None:
            bad.append(s)
    return found + bad


def missing_cues(wanted, events, tol=CUE_TOL):
    """Acceptance cues with no recorded event on (or near) their word."""
    out = []
    for clip, word, what in wanted:
        hits = [e for e in events if e['clip'] == clip and e['word'].strip('.,') == word.strip('.,')]
        if not any(abs(e['t'] - e['word_t']) <= tol for e in hits):
            out.append(f'{clip} `{word}` → {what}' + (' (event too far from the word)' if hits else ''))
    return out


def run_cues(ep):
    wanted = plan.cues(ep)
    p = Path(ep) / '_build/cues.json'
    events = json.loads(p.read_text(encoding='utf-8')) if p.is_file() else []
    if wanted and not events:
        sys.exit('✗ no _build/cues.json: hang picture events on words with w.event(...) and call w.write_timeline(ROOT) in gen.py')
    found = missing_cues(wanted, events)
    print(f'cues: {len(wanted) - len(found)} of {len(wanted)} cues land on their word')
    for line in found:
        print(f'  MISSING  {line}')
    return found


def run_overlap(result, step):
    found = spans(result['hits'], step)
    print(f'overlap: {len(found)} span(s)')
    for s in found:
        print(f'  {s["t0"]:7.2f}–{s["t1"]:7.2f}  {s["pair"]} ({s["max"]}px²)')
    return found


def blinks(before, after, box, canvas, share=0.2):
    """Whether what sat in ``box`` (px on the canvas) is gone from one greyscale frame to the next: an element under
    a cover has the same numbers in the DOM, but nothing on screen changes."""
    h, w = before.shape
    x0, y0, x1, y1 = (int(round(v * s)) for v, s in zip(box, (w / canvas[0], h / canvas[1]) * 2))
    a, b = before[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)], after[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]
    return bool(a.size) and (np.abs(a.astype(np.int16) - b) > PX_DELTA).mean() >= share


def run_flash(ep, info, result):
    found = []
    if result.get('entries'):
        work = Path(ep) / '_build/runtime-state/audit/flash'
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        pairs = {e['t']: (round(e['t'] - .02, 3), round(e['t'] + .001, 3)) for e in result['entries']}
        times = sorted({t for p in pairs.values() for t in p})
        frames = dict(zip(times, frames_at(ep, times, work)))
        found = [e for e in result['entries'] if blinks(*(frames[t] for t in pairs[e['t']]), e['box'], info['canvas'])]
    print(f'flash: {len(found)} element(s) that show before they enter')
    for e in found:
        print(f'  {e["t"]:7.2f}  #{e["id"]} is on screen, vanishes, then fades in: hide it before its parent shows (Timeline.enter covers its first entrance only)')
    return found


def settled(samples, step=TYPE_STEP):
    """[(t0, t1, [samples])] for the stretches in which one piece of type holds still: its box moves at most
    SETTLED_PX and its size at most 2 % from one sample to the next."""
    still = lambda a, b: (abs(b['t'] - a['t']) <= step + 1e-6 and max(abs(x - y) for x, y in zip(a['box'], b['box'])) <= SETTLED_PX
                          and abs(a['size'] - b['size']) <= .02 * a['size'])
    out, cur = [], []
    for i, s in enumerate(samples):
        ok = (i and still(samples[i - 1], s)) or (i + 1 < len(samples) and still(s, samples[i + 1]))
        if ok and cur and s['t'] - cur[-1]['t'] <= step + 1e-6:
            cur.append(s)
        else:
            if cur:
                out.append(cur)
            cur = [s] if ok else []
    if cur:
        out.append(cur)
    return [(c[0]['t'], round(c[-1]['t'] + step, 3), c) for c in out]


def contrast(grey, box, canvas):
    """Contrast ratio between the light and the dark of the pixels a piece of type covers (5th and 95th percentile)."""
    h, w = grey.shape
    x0, y0, x1, y1 = (int(round(v * s)) for v, s in zip(box, (w / canvas[0], h / canvas[1]) * 2))
    crop = grey[max(0, y0):max(y1, y0 + 1), max(0, x0):max(x1, x0 + 1)].astype(float) / 255
    if not crop.size:
        return 0.0
    lo, hi = np.percentile(crop ** 2.2, [5, 95])
    return round((hi + .05) / (lo + .05), 2)


def type_problems(samples, rules, canvas):
    """What keeps each piece of type from being read, and the moment to check its contrast at.
    ``samples``: the probe's ``type``. Returns ({id: {kind, problems, at, box}}, …)."""
    unit = canvas[1] / 1080
    min_type = rules.get('min_type', MIN_TYPE) * unit
    min_area, bleed, out = rules.get('min_area', 300), set(rules.get('bleed', [])), {}
    covered = lambda t: any(a <= t <= b for a, b, *_ in rules.get('covered', []))
    allowed = lambda cat: any({'type', cat} == set(p) or ('type' in p and '*' in p) for p in rules.get('allow', []))
    per = {}
    for s in samples:
        for p in s['pieces']:
            per.setdefault(p['id'], []).append({**p, 't': s['t'], 'boxes': s['boxes']})
    for pid, seq in per.items():
        spans = settled(seq)
        piece = {'kind': seq[0]['kind'], 'problems': [], 'at': None, 'box': None}
        out[pid] = piece
        if not spans:
            piece['problems'].append('never holds still, so it cannot be read')
            continue
        t0, t1, longest = max(spans, key=lambda s: s[1] - s[0])
        need = rules.get('min_read', MIN_READ) + READ_WORD * longest[0]['words']
        if t1 - t0 < need - 1e-6:
            piece['problems'].append(f'holds still {t1 - t0:.1f} s, {need:.1f} s needed for {longest[0]["words"]} words')
        mid = longest[len(longest) // 2]
        piece['at'], piece['box'] = mid['t'], mid['box']
        smallest, cut, covers = min(s['size'] for _, _, c in spans for s in c), set(), {}
        for _, _, c in spans:
            for s in c:
                x0, y0, x1, y1 = s['box']
                if pid not in bleed and (x0 < -1 or y0 < -1 or x1 > canvas[0] + 1 or y1 > canvas[1] + 1):
                    cut.add(s['t'])
                for b in ([] if covered(s['t']) else s['boxes']):
                    w = min(x1, b['box'][2]) - max(x0, b['box'][0])
                    h = min(y1, b['box'][3]) - max(y0, b['box'][1])
                    if w > 0 and h > 0 and w * h >= min_area and not allowed(b['cat']):
                        k = f'{b["cat"]}:{b["id"]}'
                        covers.setdefault(k, [s['t'], s['t']])[1] = s['t']
        if smallest < min_type - 1e-6:
            piece['problems'].append(f'letters {smallest / unit:.0f} px on screen, {min_type / unit:.0f} px at least')
        if cut:
            piece['problems'].append(f'cut off by the frame\'s edge at {min(cut):.1f}–{max(cut):.1f} s')
        for k, (a, b) in covers.items():
            piece['problems'].append(f'lies on {k} at {a:.1f}–{b:.1f} s')
    return out


def run_type(ep, info, result, rules):
    pieces = type_problems(result.get('type', []), rules, info['canvas'])
    looks = sorted({p['at'] for p in pieces.values() if p['at'] is not None})
    if looks:
        work = Path(ep) / '_build/runtime-state/audit/type'
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        frames = dict(zip(looks, frames_at(ep, looks, work, size=(960, 540))))
        floor = rules.get('min_contrast', MIN_CONTRAST)
        for p in pieces.values():
            if p['at'] is not None:
                p['contrast'] = contrast(frames[p['at']], p['box'], info['canvas'])
                if p['contrast'] < floor:
                    p['problems'].append(f'contrast {p["contrast"]}:1 at {p["at"]:.1f} s, {floor}:1 at least')
    bad = [pid for pid, p in pieces.items() if p['problems']]
    print(f'type: {len(pieces)} piece(s) of type, {len(bad)} that cannot be read as they are')
    for pid, p in pieces.items():
        head = f'  {pid} ({p["kind"]})' + (f', contrast {p["contrast"]}:1' if 'contrast' in p else '')
        print(head + ('' if p['problems'] else '  ok'))
        for line in p['problems']:
            print(f'      {line}')
    return [{'id': pid, **p} for pid, p in pieces.items() if p['problems']]


def record(ep, passed, summary):
    state = episode.load_state(ep)
    state['audit'] = {'passed': passed, 'digest': digest(ep), 'summary': summary}
    if not passed:
        state['failure'] = f'{FAILED}: {summary}'
    elif (state.get('failure') or '').startswith(FAILED):
        state['failure'] = None
    io.write_json(str(ep), 'episode.json', state)


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry audit', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--only', help=f'comma-separated: {",".join(KINDS)}')
    ap.add_argument('--step', type=float, default=.5)
    ap.add_argument('--max-hold', type=float, default=1.5)
    ap.add_argument('--min-gap', type=float, default=1.0)
    a = ap.parse_args(argv)
    ep = Path(a.episode).resolve()
    kinds = a.only.split(',') if a.only else list(KINDS)
    if set(kinds) - set(KINDS):
        sys.exit(f'✗ unknown audit in {a.only!r}; use {", ".join(KINDS)}')
    info, rules = film(ep), load_rules(ep)
    categories = rules.get('categories') or {}
    if 'overlap' in kinds and not categories:
        sys.exit(f'✗ {RULES} has no categories, so overlap would measure nothing. List the kit\'s elements.')
    clips = clip_layout(ep) if 'gaps' in kinds else []
    found = {}
    if 'still' in kinds:
        found['still'] = run_still(ep, info, a, rules)
    if {'gaps', 'overlap', 'framing', 'flash', 'type'} & set(kinds):
        job = {**rules, 'subjects': rules.get('subjects', []) if 'framing' in kinds else []}
        result = probe(ep, info, job, a.step, categories if 'overlap' in kinds else {},
                       {'step': TYPE_STEP, 'categories': categories} if 'type' in kinds else None)
        if 'gaps' in kinds:
            found['gaps'] = run_gaps(result, clips, a, rules, cue_events(ep))
        if 'overlap' in kinds:
            found['overlap'] = run_overlap(result, a.step)
        if 'framing' in kinds:
            found['framing'] = run_framing(result, rules, a.step)
        if 'flash' in kinds:
            found['flash'] = run_flash(ep, info, result)
        if 'type' in kinds:
            found['type'] = run_type(ep, info, result, rules)
    if 'cues' in kinds:
        found['cues'] = run_cues(ep)
    bad = {k: v for k, v in found.items() if v}
    summary = ', '.join(f'{len(v)} {k}' for k, v in bad.items()) or 'clean'
    if not a.only:
        io.write_json(str(ep), '_build/runtime-state/audit/report.json', found, indent=1)
        record(ep, not bad, summary)
    print(f'{"✗" if bad else "✓"} audit: {summary}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
