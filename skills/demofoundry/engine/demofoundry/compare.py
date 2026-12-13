"""Film frames beside the real product in the same state.

  demofoundry compare <episode>            make compare.json from the cue events, or render the pairs it lists
  demofoundry compare <episode> --init     (re)write compare.json from _build/cues.json, keeping refs already filled

``compare.json`` in the episode lists the moments to judge:

  [{"t": 16.75, "state": "palette open, 'move to review' typed", "ref": "../../kit/evidence/palette/screenshots/typed.png"}, ...]

``ref`` is a screenshot of the product in that state (relative to the episode). For a close shot add
``"crop": [x, y, w, h]``, the same part of the screenshot in its own pixels, or the detail is lost. Each pair is written
to ``_build/compare/NN.png`` (film left, product right, same height) and all of them to
``_build/compare/sheet.jpg``. A moment with no ``ref`` is listed: say why there is none.

Component proof pages compare parts in isolation. This compares the film: the arrow that
starts inside a box, a selection drawn the wrong way, a stroke style that does not match.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from . import which
from .audit import hf_command

H = 540                                           # each half is scaled to this height


def init(ep):
    cues = Path(ep) / '_build' / 'cues.json'
    if not cues.is_file():
        sys.exit('✗ no _build/cues.json: hang events with w.event(...), call w.write_timeline(S.out) and generate')
    out = Path(ep) / 'compare.json'
    old = {round(r['t'], 2): r for r in json.loads(out.read_text(encoding='utf-8'))} if out.is_file() else {}
    rows = []
    for e in json.loads(cues.read_text(encoding='utf-8')):
        t = round(e['t'] + 0.5, 2)                      # half a second in: the state has landed
        rows.append({**old.get(t, {}), 't': t, 'state': e['what'], 'ref': old.get(t, {}).get('ref', '')})
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f'✓ {out}: {len(rows)} moments. Fill "ref" with a screenshot of the product in each state, drop moments that show nothing of the product')


def render(ep):
    ep = Path(ep).resolve()
    spec = ep / 'compare.json'
    if not spec.is_file():
        init(ep)
        return
    rows = json.loads(spec.read_text(encoding='utf-8'))
    if not rows:
        sys.exit('✗ compare.json is empty')
    work = ep / '_build' / 'compare'
    shots = work / 'film'
    shots.mkdir(parents=True, exist_ok=True)
    times = [r['t'] for r in rows]
    r = subprocess.run([*hf_command(), 'snapshot', str(ep), '--at', ','.join(f'{t:g}' for t in times), '--no-end', '--keep',
                        '--describe', 'false', '-o', str(shots)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        sys.exit(f'✗ snapshot failed:\n{r.stderr[-1500:]}')
    made, missing = [], []
    for i, row in enumerate(rows):
        film = shots / f'at-{row["t"]:g}s.png'
        out = work / f'{i:02d}.png'
        ref = (ep / row['ref']).resolve() if row.get('ref') else None
        if ref and ref.is_file():
            crop = 'crop={2}:{3}:{0}:{1},'.format(*row['crop']) if row.get('crop') else ''
            graph = f'[0:v]scale=-2:{H}[a];[1:v]{crop}scale=-2:{H}[b];[a][b]hstack=inputs=2'
            subprocess.run([which.ffmpeg(), '-v', 'error', '-y', '-i', str(film), '-i', str(ref), '-filter_complex', graph, str(out)], check=True)
        else:
            missing.append(f'{row["t"]:g}s {row["state"]}' + (f' (ref not found: {row["ref"]})' if row.get('ref') else ''))
            subprocess.run([which.ffmpeg(), '-v', 'error', '-y', '-i', str(film), '-vf', f'scale=-2:{H}', str(out)], check=True)
        made.append(out)
    inputs = [a for p in made for a in ('-i', str(p))]
    pads = ''.join(f'[{k}:v]scale=1920:-2,pad=1920:ih+8:0:0:black[p{k}];' for k in range(len(made)))
    stack = ''.join(f'[p{k}]' for k in range(len(made))) + f'vstack=inputs={len(made)}' if len(made) > 1 else '[p0]null'
    subprocess.run([which.ffmpeg(), '-v', 'error', '-y', *inputs, '-filter_complex', pads + stack, '-q:v', '4', str(work / 'sheet.jpg')], check=True)
    print(f'✓ {len(made)} pairs in {work.relative_to(ep)}/, sheet.jpg')
    for m in missing:
        print(f'  ! no product reference: {m}')
    print('Look at every pair: does the film show the product as the product shows itself? Note each difference.')


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry compare', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--init', action='store_true')
    a = ap.parse_args(argv)
    init(a.episode) if a.init else render(a.episode)


if __name__ == '__main__':
    main()
