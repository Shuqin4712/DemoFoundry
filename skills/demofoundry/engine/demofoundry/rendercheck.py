"""Check a rendered film: is every narration clip complete, and is the loudness in range?

  demofoundry render-check <episode> [film.mp4]

Without a film it takes the newest file in ``renders/``. A preview left open can
remember an old clip length and cut a re-recorded take short; the source files
look fine and only the film is wrong, so compare the film itself.
"""
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

from . import which

SR, WIN = 16000, 160          # 10 ms windows
SILENCE = 30                  # int16 RMS
TOLERANCE = 0.3               # sentence ends trail off by up to 0.2 s
LUFS = -16.0                  # the film's loudness, within 1
PEAK_MAX = -1.0


def pcm(path):
    r = subprocess.run([which.ffmpeg(), '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(float)


def last_loud(a):
    n = len(a) // WIN
    if n == 0:
        return None
    rms = np.sqrt((a[:n * WIN].reshape(n, WIN) ** 2).mean(1))
    idx = np.where(rms > SILENCE)[0]
    return None if len(idx) == 0 else (idx[-1] + 1) * WIN / SR


def loudness(path):
    err = subprocess.run([which.ffmpeg(), '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    i, p = re.findall(r'I:\s+(-?[\d.]+) LUFS', err), re.findall(r'Peak:\s+(-?[\d.]+) dBFS', err)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None)


def level_problem(lufs):
    """Why the film's loudness is wrong and what fixes it, or None."""
    if lufs is None or lufs <= -69:                 # ffmpeg reports silence as -70
        return 'the film has no sound: check that the narration is in index.html, then render again'
    if abs(lufs - LUFS) <= 1:
        return None
    return (f'loudness {lufs} LUFS is outside {LUFS:g} ±1: change the narration gain in kit/series.py by about {LUFS - lufs:+.1f} dB '
            '(hf.gain_limiter) and render again, or run demofoundry master <film> <out>')


def peak_note(peak):
    return f'true peak {peak} dBFS is above {PEAK_MAX:g}' if peak is not None and peak > PEAK_MAX else None


def compare(film, layout, clip_dir):
    """Clips whose narration is missing or cut short in the film."""
    a = pcm(film)
    bad = []
    for c in layout['clips']:
        s, e = c['start'], c['start'] + c['dur']
        got = last_loud(a[int(s * SR):int(e * SR)])
        want = last_loud(pcm(os.path.join(clip_dir, c['clip'] + '.wav')))
        if want is None:
            continue
        if got is None:
            bad.append(f'{c["clip"]}: silent, should start at {s:.2f}s')
        elif want - got > TOLERANCE:
            bad.append(f'{c["clip"]}: cut short, ends {s + got:.2f}s instead of {s + want:.2f}s')
    return bad


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ('-h', '--help'):
        sys.exit(__doc__)
    ep = os.path.abspath(argv[0])
    films = glob.glob(os.path.join(ep, 'renders/*.mp4'))
    if len(argv) < 2 and not films:
        sys.exit(f'✗ no film in {ep}/renders')
    film = argv[1] if len(argv) > 1 else max(films, key=os.path.getmtime)
    final = os.path.join(ep, 'voice', 'final')
    with open(os.path.join(final, 'layout.json'), encoding='utf-8') as f:
        layout = json.load(f)
    bad = compare(film, layout, os.path.join(final, 'clips'))
    for line in bad:
        print(f'  ✗ {line}')
    print(f'narration: {len(layout["clips"])} clips, ' + (f'{len(bad)} with problems' if bad else 'all complete ✓'))
    lufs, peak = loudness(film)
    level = level_problem(lufs)
    print(f'loudness: {lufs} LUFS, true peak {peak} dBFS' + ('' if level else ' ✓'))
    if level:
        print(f'  ✗ {level}')
    if peak_note(peak):
        print(f'  ⚠ {peak_note(peak)}')
    sys.exit(1 if bad or level else 0)


if __name__ == '__main__':
    main()
