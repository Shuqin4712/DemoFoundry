"""Check the machine: what DemoFoundry needs, and which optional routes are ready.

  demofoundry doctor [--root .] [--json]
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from .tts import LOCAL

MIN_NODE = 22
MIN_PYTHON = (3, 10)


def node_check():
    node = shutil.which('node')
    if not node:
        return False, 'missing'
    out = subprocess.run([node, '--version'], capture_output=True, text=True).stdout.strip()
    m = re.match(r'v(\d+)', out)
    return bool(m and int(m.group(1)) >= MIN_NODE), out or 'unknown version'


def program(name):
    path = shutil.which(name)
    return bool(path), path or 'missing'


def heygen():
    """Whether upstream's TTS will find a credential, looking where it looks. Never reads out the value."""
    if any(os.environ.get(k) for k in ('HEYGEN_API_KEY', 'HYPERFRAMES_API_KEY', 'HEYGEN_ACCESS_TOKEN')):
        return True, 'credential in environment'
    folder = Path(os.environ.get('HYPERFRAMES_CONFIG_DIR', Path.home() / '.hyperframes'))
    if not (folder / 'credentials').is_file():
        return False, 'not signed in'
    try:
        expires = (json.loads((folder / 'credentials').read_text(encoding='utf-8')).get('oauth') or {}).get('expires_at')
    except (OSError, ValueError):
        return False, 'credentials unreadable'
    if expires and datetime.fromisoformat(str(expires).replace('Z', '+00:00')) <= datetime.now(timezone.utc):
        return False, 'sign-in expired, run: npx hyperframes auth refresh'
    return True, 'signed in'


def kokoro():
    from .tts import SIZE, models_ready
    import importlib.util
    if not all(importlib.util.find_spec(m) for m in ('kokoro_onnx', 'faster_whisper')):
        return False, f'not seen: this run has no --extra local (downloads {SIZE})'
    have = models_ready()
    return have, 'models cached' if have else f'not downloaded ({SIZE})'


def upstream_skill(root, name):
    found = any((Path(root) / d / 'skills' / name / 'SKILL.md').is_file() for d in ('.claude', '.agents'))
    return found, 'installed' if found else 'missing'


def collect(root):
    py = sys.version_info[:2]
    required = [
        ('node', *node_check(), f'Install Node {MIN_NODE}+ from https://nodejs.org'),
        ('npx', *program('npx'), 'Ships with Node'),
        ('ffmpeg', *program('ffmpeg'), 'Install ffmpeg from https://ffmpeg.org/download.html'),
        ('ffprobe', *program('ffprobe'), 'Ships with ffmpeg'),
        ('python', py >= MIN_PYTHON, '.'.join(map(str, py)), 'uv picks a suitable Python; run through uv'),
    ]
    optional = [
        ('heygen voice', *heygen(), 'Run: npx hyperframes auth login'),
        ('kokoro voice', *kokoro(), f'Run: {LOCAL} setup'),
        ('media-use skill', *upstream_skill(root, 'media-use'), 'Run: demofoundry init, or install it with the skills CLI'),
    ]
    row = lambda r: dict(zip(('name', 'ok', 'detail', 'fix'), r))
    return {'required': [row(r) for r in required], 'optional': [row(r) for r in optional]}


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry doctor', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default='.')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    report = collect(a.root)
    if a.json:
        print(json.dumps(report, indent=2))
    else:
        for group, bad in (('required', '✗'), ('optional', '·')):
            print(group)
            for r in report[group]:
                print(f'  {"✓" if r["ok"] else bad} {r["name"]}: {r["detail"]}' + ('' if r['ok'] else f'  → {r["fix"]}'))
    if not all(r['ok'] for r in report['required']):
        sys.exit(1)


if __name__ == '__main__':
    main()
