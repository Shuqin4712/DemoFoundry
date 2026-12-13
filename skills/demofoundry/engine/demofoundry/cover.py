"""Render an episode's cover from the product's own template.

  demofoundry cover <episode>

Reads ``kit/cover/template.html`` and the ``cover`` block of ``publish/publish.json``.
Each ``{{KEY}}`` is filled from a key of the same name in lower case. The engine ships
no template: each product designs its own, linking ``../css/tokens.css`` for its colours and fonts. Writes ``publish/<episode>-cover.png``.
"""
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from . import tokens, which
from .studio import Studio

CANVAS = (1920, 1080)


def fill(template, values):
    keys = set(re.findall(r'\{\{(\w+)\}\}', template))
    missing = sorted(k for k in keys if k.lower() not in values)
    if missing:
        sys.exit(f'✗ publish.json cover is missing: {", ".join(k.lower() for k in missing)}')
    return re.sub(r'\{\{(\w+)\}\}', lambda m: html.escape(str(values[m.group(1).lower()])), template)


def render(ep):
    ep = Path(ep).resolve()
    studio = Studio(str(ep))
    template = Path(studio.kit_dir) / 'cover' / 'template.html'
    if not template.is_file():
        sys.exit(f'✗ no {template}: design one for this product first')
    with (ep / 'publish' / 'publish.json').open(encoding='utf-8') as f:
        values = json.load(f).get('cover', {})
    tokens.write_css(studio.kit_dir, os.path.join(studio.kit_dir, 'css'))
    page = template.with_name('.cover.rendered.html')
    page.write_text(fill(template.read_text(encoding='utf-8'), values), encoding='utf-8', newline='\n')
    hi = ep / 'publish' / f'.{ep.name}-cover@2x.png'
    out = ep / 'publish' / f'{ep.name}-cover.png'
    try:
        subprocess.run([which.headless_chrome(), '--headless', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--force-device-scale-factor=2', f'--window-size={CANVAS[0]},{CANVAS[1]}', '--virtual-time-budget=6000',
                        f'--screenshot={hi}', page.as_uri()], check=True, capture_output=True)
        subprocess.run([which.ffmpeg(), '-v', 'error', '-y', '-i', str(hi), '-vf', f'scale={CANVAS[0]}:{CANVAS[1]}:flags=lanczos', str(out)], check=True)
    finally:
        page.unlink(missing_ok=True)
        hi.unlink(missing_ok=True)
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ('-h', '--help'):
        sys.exit(__doc__)
    print(f'✓ {os.path.relpath(render(argv[0]))}')


if __name__ == '__main__':
    main()
