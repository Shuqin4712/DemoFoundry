"""Add a pause or slow a stretch of one take paragraph. Originals stay in ``raw-orig/``.

  demofoundry voice-pause gap     <take dir> <paragraph> <sec>:<pause sec> [...]
  demofoundry voice-pause stretch <take dir> <paragraph> <from sec> <speed>

Then run ``demofoundry voice build``. Each run starts again from the original.
``gap`` only inserts into a real pause: it looks within 0.06 s for the quietest
10 ms and refuses if that is still speech, because a cut inside a word sounds
like a glitch. Use ``stretch`` there. Pauses of 0.08-0.22 s sound natural.
"""
import array
import math
import os
import shutil
import subprocess
import sys
import wave

from . import io, which


def load(path):
    with wave.open(path) as w:
        params = w.getparams()
        samples = array.array('h', w.readframes(w.getnframes()))
    return params, samples


def rms(s, ch, a, b):
    seg = s[a * ch:b * ch]
    return math.sqrt(sum(v * v for v in seg) / max(1, len(seg)))


def originals(td, para):
    raw, orig = os.path.join(td, 'raw'), os.path.join(td, 'raw-orig')
    os.makedirs(orig, exist_ok=True)
    for ext in ('.wav', '.words.json'):
        if not os.path.exists(os.path.join(orig, f'para-{para}{ext}')):
            shutil.copy(os.path.join(raw, f'para-{para}{ext}'), orig)
    return raw, orig


def gap(td, para, cuts):
    raw, orig = originals(td, para)
    params, s = load(os.path.join(orig, f'para-{para}.wav'))
    sr, ch = params.framerate, params.nchannels
    peak = max(abs(v) for v in s) or 1
    points = []
    for t, pause in cuts:
        best = min((rms(s, ch, k, k + int(sr * .01)), k) for k in range(int((t - .06) * sr), int((t + .06) * sr), int(sr * .005)))
        if best[0] > 0.012 * peak:          # a real pause sits at 0.5% of peak or less; dips inside a word reach 2-3%
            sys.exit(f'✗ no real pause near {t}s (quietest {best[0] / peak:.0%} of peak): it would cut a word, use stretch')
        points.append((best[1], pause))
    points.sort()
    fade, out, prev, shifts = int(sr * .01), array.array('h'), 0, []
    for k, pause in points:
        seg = s[prev * ch:k * ch]
        n = len(seg) // ch
        for i in range(fade):
            for c in range(ch):
                seg[(n - fade + i) * ch + c] = int(seg[(n - fade + i) * ch + c] * (1 - i / fade))
        out.extend(seg)
        out.extend(array.array('h', [0] * int(sr * pause) * ch))
        shifts.append((k / sr, pause))
        prev = k
        for i in range(fade):
            for c in range(ch):
                s[(prev + i) * ch + c] = int(s[(prev + i) * ch + c] * i / fade)
    out.extend(s[prev * ch:])
    with wave.open(os.path.join(raw, f'para-{para}.wav'), 'wb') as o:
        o.setparams(params)
        o.writeframes(out.tobytes())
    data = io.load_json(orig, f'para-{para}.words.json')
    for w in data['words'] if isinstance(data, dict) else data:
        shift = sum(d for t, d in shifts if w['start'] >= t - 1e-3)
        w['start'] = round(w['start'] + shift, 3)
        w['end'] = round(w['end'] + shift, 3)
    io.write_json(raw, f'para-{para}.words.json', data, indent=1)
    print(f'✓ {para}: inserted', [(round(t, 3), d) for t, d in shifts])


def stretch(td, para, t0, speed):
    raw, orig = originals(td, para)
    src = os.path.join(orig, f'para-{para}.wav')
    params, _ = load(src)
    subprocess.run([which.ffmpeg(), '-y', '-loglevel', 'error', '-i', src, '-filter_complex',
                    f'[0]atrim=0:{t0},asetpts=PTS-STARTPTS[a];[0]atrim={t0},asetpts=PTS-STARTPTS,atempo={speed}[b];[a][b]concat=n=2:v=0:a=1',
                    '-ar', str(params.framerate), '-ac', str(params.nchannels), '-c:a', 'pcm_s16le', os.path.join(raw, f'para-{para}.wav')], check=True)
    data = io.load_json(orig, f'para-{para}.words.json')
    for w in data['words'] if isinstance(data, dict) else data:
        for key in ('start', 'end'):
            if w[key] > t0:
                w[key] = round(t0 + (w[key] - t0) / speed, 3)
    io.write_json(raw, f'para-{para}.words.json', data, indent=1)
    print(f'✓ {para}: {speed}× from {t0}s (start inside a real pause)')


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 4:
        sys.exit(__doc__)
    cmd, td, para = argv[:3]
    if cmd == 'gap':
        gap(td, para, [tuple(float(v) for v in x.split(':')) for x in argv[3:]])
    elif cmd == 'stretch' and len(argv) == 5:
        stretch(td, para, float(argv[3]), float(argv[4]))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
