"""Open a new episode and read or change its state.

  demofoundry new-episode <slug> [--mode review|auto] [--root .]
"""
import argparse
import os
from pathlib import Path
import re
import sys

from . import init, io
from .studio import Studio

STAGES = ('script', 'kit', 'voice', 'visuals', 'review', 'publish')
MODES = ('review', 'auto')


def demofoundry_root(start):
    """The folder holding ``demofoundry.json``, from a repo root or anywhere inside the studio."""
    start = Path(start).resolve()
    nested = start / 'demofoundry'
    return str(nested) if (nested / 'demofoundry.json').is_file() else Studio.find_root(str(start))


def episodes(root):
    d = Path(root) / 'episodes'
    return sorted(p for p in d.iterdir() if p.is_dir() and re.match(r'\d{2}-', p.name)) if d.is_dir() else []


def load_state(ep):
    return io.load_json(str(ep), 'episode.json')


SERIES_VOICE = ('engine', 'voice_id', 'voice_name', 'speed', 'dash_pause_ms', 'end_hold',
                'aliases', 'tempo', 'language', 'voice_settings')


def carry_voice(existing, dest):
    """The voice is the series': copy the latest episode's voice settings into a new episode."""
    for prev in sorted(existing, reverse=True):
        src = prev / 'voice' / 'voice.json'
        if not src.is_file():
            continue
        old = io.load_json(str(prev), 'voice/voice.json')
        new = io.load_json(str(dest), 'voice/voice.json')
        new.update({k: old[k] for k in SERIES_VOICE if k in old})
        io.write_json(str(dest), 'voice/voice.json', new)
        return prev.name
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry new-episode', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('slug')
    ap.add_argument('--mode', choices=MODES, default='review')
    ap.add_argument('--root', default='.')
    a = ap.parse_args(argv)
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a.slug):
        sys.exit(f'✗ slug must be lowercase letters, digits and hyphens: {a.slug}')
    root = demofoundry_root(a.root)
    existing = episodes(root)
    number = max((int(p.name[:2]) for p in existing), default=0) + 1
    if number > 99:
        sys.exit('✗ episode numbers stop at 99')
    name = f'{number:02d}-{a.slug}'
    prefix = io.load_json(root, 'kit/kit.json')['prefix']
    dest = Path(root) / 'episodes' / name
    init.copy_template(init.TEMPLATES / 'episode', dest,
                       {'{{SLUG}}': a.slug, '{{NAME}}': f'{prefix}-{name}', '{{MODE}}': a.mode})
    kit = Path(root) / 'kit'
    if (kit / 'series.py').is_file():     # the look is already set for the product
        state = load_state(dest)
        state['checkpoints']['look'] = 'not_needed'
        io.write_json(str(dest), 'episode.json', state)
    carried = carry_voice(existing, dest)
    print(f'✓ {os.path.relpath(dest)}' + (f' (series voice from {carried})' if carried else ''))


if __name__ == '__main__':
    main()
