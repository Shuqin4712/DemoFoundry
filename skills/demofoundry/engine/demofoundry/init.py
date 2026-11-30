"""Create ``demofoundry/`` in a product repo from the studio template.

  demofoundry init --product "Acme Notes" [--prefix acme] [--root .] [--no-upstream]

Installs the upstream HyperFrames skills next to it unless ``--no-upstream``.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from . import which

TEMPLATES = Path(__file__).resolve().parents[2] / 'templates'
SKILLS_CLI = 'skills@1.7.0'
UPSTREAM = 'heygen-com/hyperframes'
UPSTREAM_SKILLS = ('hyperframes', 'hyperframes-cli', 'media-use', 'figma')
RENAMED = {'_gitignore': '.gitignore', '_gitattributes': '.gitattributes'}


def prefix_from(product):
    """Class and variable prefix: lowercase letters and digits, starting with a letter."""
    p = re.sub(r'[^a-z0-9]', '', product.lower())[:12]
    if not p:
        sys.exit(f'✗ cannot make a prefix from {product!r}; pass --prefix')
    return p if p[0].isalpha() else f'p{p}'[:12]


def fill(text, subs, is_json):
    for key, value in subs.items():
        text = text.replace(key, json.dumps(value, ensure_ascii=False)[1:-1] if is_json else value)
    return text


def copy_template(src, dest, subs):
    """Copy a template folder, filling ``{{KEY}}`` placeholders. Text files stay UTF-8 / LF."""
    for path in sorted(src.rglob('*')):
        if path.is_dir() or path.name == '.DS_Store' or '__pycache__' in path.parts:
            continue
        rel = path.relative_to(src)
        out = dest / rel.with_name(RENAMED.get(rel.name, rel.name))
        out.parent.mkdir(parents=True, exist_ok=True)
        text = path.read_text(encoding='utf-8')
        out.write_text(fill(text, subs, path.suffix == '.json'), encoding='utf-8', newline='\n')


def upstream_command():
    return [*which.npx(), '--yes', SKILLS_CLI, 'add', UPSTREAM, '--skill', *UPSTREAM_SKILLS, '--agent', 'claude-code', 'codex', '-y']


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry init', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--product', required=True, help='product name')
    ap.add_argument('--prefix', help='kit prefix; never changes after init')
    ap.add_argument('--root', default='.', help='product repo (default: current folder)')
    ap.add_argument('--no-upstream', action='store_true', help='skip installing the upstream HyperFrames skills')
    a = ap.parse_args(argv)

    prefix = a.prefix or prefix_from(a.product)
    if not re.fullmatch(r'[a-z][a-z0-9]{0,11}', prefix):
        sys.exit(f'✗ prefix must be 1-12 lowercase letters or digits, starting with a letter: {prefix}')
    root = Path(a.root).resolve()
    dest = root / 'demofoundry'
    if dest.exists():
        if dest.is_dir() and not any(dest.iterdir()):
            pass  # Empty directory: initialise it normally (e.g. created first, or a half-stopped init).
        elif dest.is_dir():
            sys.exit(f'✗ already exists and is not empty: {dest}; remove it or run init with a different --root')
        else:
            sys.exit(f'✗ already exists and is not a directory: {dest}; remove it or run init with a different --root')
    copy_template(TEMPLATES / 'studio', dest, {'{{PRODUCT}}': a.product, '{{PREFIX}}': prefix})
    print(f'✓ created {dest} (prefix {prefix})')

    if a.no_upstream:
        return
    command = upstream_command()
    if subprocess.run(command, cwd=root).returncode:
        sys.exit(f'✗ upstream skills did not install. Retry from {root}:\n  {" ".join(command)}')
    print('✓ upstream HyperFrames skills installed')


if __name__ == '__main__':
    main()
