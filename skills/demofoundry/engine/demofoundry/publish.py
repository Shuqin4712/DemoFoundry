"""Assemble an episode's publish folder after the user accepts the film.

  demofoundry publish <episode> [--film renders/x.mp4]

Copies the film with faststart, exports captions, cuts the clip and GIF named in
``publish/publish.json``, and writes ``manifest.json``. Loudness outside the target
is reported, never changed. ``publish.json``:

  {"cover": {...}, "clip": {"start": 12.0, "end": 20.0}, "gif": {"start": 13.0, "end": 18.0}}

``cover`` and ``copy.md`` are the agent's work; a missing one is listed, not invented.
"""
import argparse
import datetime
import json
import os
from pathlib import Path
import sys

from . import __version__, av, io, rendercheck, srt, which

GIF_MAX = 10 * 1024 * 1024


def ffmpeg(*args):
    av.run([which.ffmpeg(), '-y', '-v', 'error', *map(str, args)])


def clip(film, out, start, end):
    ffmpeg('-ss', start, '-to', end, '-i', film, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', out)


def gif(film, out, start, end):
    """Two-pass palette keeps UI text sharp. Narrows until it fits GitHub's 10 MB limit."""
    for width in (960, 720, 480):
        chain = f'fps=15,scale={width}:-1:flags=lanczos'
        ffmpeg('-ss', start, '-to', end, '-i', film, '-filter_complex',
               f'[0:v]{chain},split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', out)
        if os.path.getsize(out) <= GIF_MAX:
            return width
    return None


def voice_record(ep):
    path = ep / 'voice' / 'voice.json'
    if not path.is_file():
        return {'source': 'unknown'}
    with path.open(encoding='utf-8') as f:
        spec = json.load(f)
    return {'source': spec.get('engine', 'import'), 'detail': spec.get('voice_name', '')}


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry publish', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode')
    ap.add_argument('--film')
    a = ap.parse_args(argv)
    ep = Path(a.episode).resolve()
    if io.load_json(str(ep), 'episode.json')['checkpoints']['acceptance'] != 'approved':
        sys.exit('✗ waiting for user approval: acceptance')
    films = sorted(ep.glob('renders/*.mp4'), key=os.path.getmtime)
    film = Path(a.film).resolve() if a.film else (films[-1] if films else None)
    if not film or not film.is_file():
        sys.exit('✗ no film: run demofoundry render first')
    pub = ep / 'publish'
    pub.mkdir(exist_ok=True)
    name = ep.name
    spec = json.loads((pub / 'publish.json').read_text(encoding='utf-8')) if (pub / 'publish.json').is_file() else {}

    out = pub / f'{name}.mp4'
    ffmpeg('-i', film, '-c', 'copy', '-movflags', '+faststart', out)
    info = av.probe(str(out))
    lufs, peak = rendercheck.loudness(str(out))
    files = {out.name: {'w': info['w'], 'h': info['h'], 'fps': info['fps'], 'duration': info['dur'], 'lufs': lufs, 'true_peak': peak}}
    notes = []
    if lufs is None or not rendercheck.LUFS_RANGE[0] <= lufs <= rendercheck.LUFS_RANGE[1]:
        notes.append(f'loudness {lufs} LUFS is outside -16 ±1; demofoundry master fixes it')
    if peak is not None and peak > rendercheck.PEAK_MAX:
        notes.append(f'true peak {peak} dBFS is above -1')

    srt_out = pub / f'{name}.srt'
    files[srt_out.name] = {'cues': srt.export(ep / 'voice' / 'final', srt_out)}
    if 'clip' in spec:
        clip(film, pub / f'{name}-clip.mp4', spec['clip']['start'], spec['clip']['end'])
        files[f'{name}-clip.mp4'] = {'duration': spec['clip']['end'] - spec['clip']['start']}
    if 'gif' in spec:
        width = gif(film, pub / f'{name}-clip.gif', spec['gif']['start'], spec['gif']['end'])
        if width is None:
            notes.append('GIF is over 10 MB even at 480 wide; shorten it')
        files[f'{name}-clip.gif'] = {'width': width}
    for label, path in (('cover', pub / f'{name}-cover.png'), ('copy', pub / 'copy.md')):
        if path.is_file():
            files[path.name] = {}
        else:
            notes.append(f'{label} missing: {path.name}')

    version = film.with_suffix('.run.json')
    hf_version = json.loads(version.read_text(encoding='utf-8')).get('hyperframes') if version.is_file() else None
    licences = ep.parents[1] / 'assets' / 'bgm' / 'LICENSES.md'
    manifest = {'episode': name, 'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                'engine': {'demofoundry': __version__, 'hyperframes': hf_version}, 'files': files, 'voice': voice_record(ep),
                'music': {'licences': str(licences.relative_to(ep.parents[1]))} if (ep / 'assets' / 'bgm').is_dir() else None}
    io.write_json(str(pub), 'manifest.json', manifest)
    for line in notes:
        print(f'  ⚠ {line}')
    print(f'✓ {os.path.relpath(pub)}')


if __name__ == '__main__':
    main()
