"""Build and track the product's kit.

  demofoundry kit new <lib> [--root-sel .x-card]    start a library: css, evidence notes, proof pages
  demofoundry kit proof <lib>                       regenerate its proof page from ui.py
  demofoundry kit record <lib> --evidence figma recording --qc pass --precision exact
  demofoundry kit check [lib ...]                   what is not ready for an episode, and colours typed in the kit's CSS
  demofoundry kit map [--episode <ep>]              the product's map: features as paths of states, components; or what an episode reused
  demofoundry kit scope <in.css> <out.css> --scope .acme-x

Run from the product repo or give ``--root``. ``--precision`` is ``exact`` when sizes were
measured from Figma, source or screenshots, ``behaviour`` when only a recording backs them.
``--qc pass`` opens the proof page and reads its table: a page that fails, or shows nothing,
is refused unless ``--note`` says why it passes anyway.
"""
import argparse
import datetime
import html
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys

from . import episode, init, io, productmap, tokens, which

QC = ('pass', 'fail', 'unchecked')
PRECISION = ('exact', 'behaviour')
EVIDENCE = ('figma', 'source', 'recording', 'screenshot')


def page_json(value):
    """JSON safe inside a <script>."""
    return json.dumps(value, ensure_ascii=False).replace('</', '<\\/')


def write_proof(gen_file, markup, anchors=None):
    """Called by ``proof/<lib>.gen.py``: fill the page with markup from ui.py."""
    gen = Path(gen_file).resolve()
    lib = gen.name[:-len('.gen.py')]
    page = gen.with_name(f'{lib}.page.html').read_text(encoding='utf-8')
    page = page.replace('__MARKUP__', page_json(markup)).replace('__ANCHORS__', page_json(anchors or {}))
    gen.with_name(f'{lib}.html').write_text(page, encoding='utf-8', newline='\n')


def scope_css(css, scope):
    """Prefix each selector with ``scope``. Handles nested @media; leaves @font-face and @keyframes."""
    out, i, n = [], 0, len(css)

    def block_end(start):
        depth, j = 0, start
        while j < n:
            depth += (css[j] == '{') - (css[j] == '}')
            j += 1
            if depth == 0:
                return j
        raise ValueError('unbalanced braces')

    while i < n:
        if css.startswith('/*', i):
            end = css.find('*/', i)
            end = n if end < 0 else end + 2
            out.append(css[i:end])
            i = end
            continue
        brace, semi = css.find('{', i), css.find(';', i)
        if brace < 0:
            out.append(css[i:])
            break
        head = css[i:brace]
        stripped = head.strip()
        if stripped.startswith('@') and 0 <= semi < brace:      # @import, @charset
            out.append(css[i:semi + 1])
            i = semi + 1
            continue
        end = block_end(brace)
        if re.match(r'@(media|supports|container|layer)\b', stripped):
            out.append(head + '{' + scope_css(css[brace + 1:end - 1], scope) + '}')
        elif stripped.startswith('@'):
            out.append(css[i:end])
        else:
            parts = []
            for sel in head.split(','):
                s = sel.strip()
                s = scope if s in (':root', 'html', 'body') else f'{scope} {s}'
                parts.append(s)
            lead = head[:len(head) - len(head.lstrip())]
            out.append(lead + ', '.join(parts) + ' ' + css[brace:end])
        i = end
    return ''.join(out)


def not_ready(kit, names=None):
    """(blocking problems, sizes not measured exactly) for the named libraries, or all of them."""
    libs = kit.get('libs', {})
    blocking, inexact = [], []
    for name in names or libs:
        lib = libs.get(name)
        if lib is None:
            blocking.append(f'{name}: not in the kit')
        elif lib.get('qc') != 'pass':
            blocking.append(f'{name}: qc {lib.get("qc", "unchecked")}' + (f' ({lib["note"]})' if lib.get('note') else ''))
        elif lib.get('precision') != 'exact':
            inexact.append(name)
    return blocking, inexact


def new(root, lib, root_sel):
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', lib):
        sys.exit(f'✗ library name must be lowercase letters, digits and hyphens: {lib}')
    data = io.load_json(root, 'kit/kit.json')
    if lib in data['libs']:
        sys.exit(f'✗ already in the kit: {lib}')
    prefix = data['prefix']
    kit_dir = Path(root) / 'kit'
    css = kit_dir / 'css' / f'{lib}.css'
    if not css.exists():
        css.write_text(f'/* {lib}: scoped under .{prefix}-{lib}. Every constant gives its value and source. */\n', encoding='utf-8', newline='\n')
    sel = root_sel or f'.{prefix}-{lib}'
    subs = {'__LIB__': lib, '__LIB_DIR__': '../', '__LIB_FILES__': json.dumps(['theme/base', *(['css/tokens'] if tokens.write_css(str(kit_dir), str(kit_dir / 'css')) else []), f'css/{lib}']), '__ROOT_SEL__': sel, '__LIB_JS__': '[]',
            '__STAGE_BG__': '#09090b', '__PROOF_PAGE__': f'{lib}.html'}
    source = init.TEMPLATES / 'proof'

    def fill(name):
        text = (source / name).read_text(encoding='utf-8')
        for key, value in subs.items():
            text = text.replace(key, value)
        return text

    proof = kit_dir / 'proof'
    (proof / f'{lib}.page.html').write_text(fill('page.html'), encoding='utf-8', newline='\n')
    (proof / f'{lib}.gen.py').write_text(fill('gen.py'), encoding='utf-8', newline='\n')
    if not (proof / 'gallery.html').exists():
        (proof / 'gallery.html').write_text(fill('gallery.html'), encoding='utf-8', newline='\n')
    notes = kit_dir / 'evidence' / lib / 'README.md'
    notes.parent.mkdir(parents=True, exist_ok=True)
    if not notes.exists():
        notes.write_text(fill('evidence.md'), encoding='utf-8', newline='\n')
    data['libs'][lib] = {'evidence': [], 'qc': 'unchecked', 'precision': None}
    io.write_json(root, 'kit/kit.json', data)
    print(f'✓ {lib}: css/{lib}.css, proof/{lib}.page.html, proof/{lib}.gen.py, evidence/{lib}/README.md')


def proof(root, lib):
    gen = Path(root) / 'kit' / 'proof' / f'{lib}.gen.py'
    if not gen.is_file():
        sys.exit(f'✗ no {gen}')
    kit_dir = os.path.join(str(root), 'kit')
    tokens.write_css(kit_dir, os.path.join(kit_dir, 'css'))
    runpy.run_path(str(gen), run_name='__main__')
    print(f'✓ {gen.with_name(lib + ".html")}')


def proof_problems(dom, folder, precision):
    """What a rendered proof page says against a pass. ``dom``: the page after it measured."""
    dom = re.sub(r'<script\b.*?</script>', '', dom, flags=re.S)          # the page's own code spells the same rows
    if 'class="spec"' not in dom:
        return ['the proof page shows no specimen']
    failed = [html.unescape(m) for m in re.findall(r'<tr class="fail"><td>(.*?)</td>', dom)]
    passed = dom.count('<tr class="pass">')
    out = []
    if failed:
        out.append(f'{len(failed)} of {len(failed) + passed} measurements fail: {", ".join(failed)}')
    if precision == 'exact' and not failed and not passed:
        out.append('nothing is measured, so it cannot be exact')
    refs = {html.unescape(m) for m in re.findall(r'<div class="stack"><img src="([^"]*)"', dom)}
    out += [f'no such evidence image: {r}' for r in sorted(refs) if not (Path(folder) / r).is_file()]
    return out


def judge(root, lib, precision):
    """Open the library's proof page as it is now and return what speaks against a pass."""
    page = Path(root) / 'kit' / 'proof' / f'{lib}.html'
    proof(root, lib)
    try:
        dom = which.headless(page, '--dump-dom').decode('utf-8', errors='replace')
    except subprocess.CalledProcessError as e:
        return [f'the proof page did not open: {e.stderr.decode(errors="replace")[-200:]}']
    return proof_problems(dom, page.parent, precision)


def record(root, a):
    data = io.load_json(root, 'kit/kit.json')
    if a.lib not in data['libs']:
        sys.exit(f'✗ not in the kit: {a.lib}')
    if a.qc == 'pass' and not a.precision:
        sys.exit('✗ a passing library needs --precision')
    if a.precision == 'exact' and not set(a.evidence) & {'figma', 'source', 'screenshot'}:
        sys.exit('✗ exact precision needs figma, source or screenshot evidence')
    problems = judge(root, a.lib, a.precision) if a.qc == 'pass' else []
    if problems and not a.note:
        sys.exit(f'✗ {a.lib} does not pass:\n' + '\n'.join(f'  {p}' for p in problems) + '\n  Fix it, record --qc fail, or pass it anyway with --note "<why>"')
    entry = {'evidence': a.evidence, 'qc': a.qc, 'precision': a.precision, 'at': datetime.date.today().isoformat()}
    if a.failed:
        entry['failed'] = a.failed
    if a.note:
        entry['note'] = a.note
    if problems:
        entry['passed_over'] = problems
    data['libs'][a.lib] = entry
    io.write_json(root, 'kit/kit.json', data)
    print(f'✓ {a.lib}: qc {a.qc}, precision {a.precision}')
    for p in problems:
        print(f'  ⚠ passed over: {p}')


def check(root, names):
    blocking, inexact = not_ready(io.load_json(root, 'kit/kit.json'), names)
    kit_dir = os.path.join(str(root), 'kit')
    if os.path.isfile(os.path.join(kit_dir, 'tokens.json')):
        blocking += [f'colour typed instead of a token (a redesign misses it): {c}' for c in tokens.lint_kit(kit_dir)]
    for line in blocking:
        print(f'  ✗ {line}')
    if inexact:
        print(f'  · sizes not exactly measured: {", ".join(inexact)}')
    for name, lib in io.load_json(root, 'kit/kit.json')['libs'].items():
        if lib.get('passed_over') and (not names or name in names):
            print(f'  ⚠ {name} passed over {"; ".join(lib["passed_over"])} ({lib["note"]})')
    kit_dir = os.path.join(str(root), 'kit')
    product_map = productmap.load(kit_dir)
    if product_map is None:
        print('  · no kit/map.json yet: draw the product\'s map (demofoundry-kit, Understand)')
    else:
        wrong = productmap.problems(product_map, productmap.components(kit_dir), str(root))
        for line in wrong:
            print(f'  ✗ map: {line}')
        blocking = blocking + wrong
    if blocking:
        sys.exit(1)
    print('✓ kit ready')


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry kit', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default='.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('new')
    p.add_argument('lib')
    p.add_argument('--root-sel')
    sub.add_parser('proof').add_argument('lib')
    p = sub.add_parser('record')
    p.add_argument('lib')
    p.add_argument('--evidence', nargs='+', choices=EVIDENCE, required=True)
    p.add_argument('--qc', choices=QC, required=True)
    p.add_argument('--precision', choices=PRECISION)
    p.add_argument('--failed', type=int)
    p.add_argument('--note')
    sub.add_parser('check').add_argument('libs', nargs='*')
    sub.add_parser('map').add_argument('--episode')
    p = sub.add_parser('scope')
    p.add_argument('source')
    p.add_argument('output')
    p.add_argument('--scope', required=True)
    a = ap.parse_args(argv)
    if a.cmd == 'scope':
        io.write(os.getcwd(), a.output, scope_css(Path(a.source).read_text(encoding='utf-8'), a.scope))
        print(f'✓ {a.output}')
        return
    root = episode.demofoundry_root(a.root)
    if a.cmd == 'new':
        new(root, a.lib, a.root_sel)
    elif a.cmd == 'proof':
        proof(root, a.lib)
    elif a.cmd == 'record':
        record(root, a)
    elif a.cmd == 'map':
        productmap.main(root, a.episode)
    else:
        check(root, a.libs)


if __name__ == '__main__':
    main()
