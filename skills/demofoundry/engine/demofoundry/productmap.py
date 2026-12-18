"""The product's map: what it can do, drawn as states of its interface and the actions between them.

``kit/map.json``::

    {"screens":  {"layouts": {"name": "Layouts", "reach": "Layouts in the top bar", "evidence": "rec-02.mp4 0:03"}},
     "states":   {"layouts.phone-over": {"screen": "layouts", "ui": "phone_article", "evidence": "shot-04.png", "made_in": "02-layouts"}},
     "features": {"test-layouts": {"name": "Catch overflow before it ships",
                                   "path": [["chip.verdicts", "Phone"], ["layouts.phone-over", "drag Width to 42"], …],
                                   "output": "…", "episodes": ["02-layouts"]}},
     "unknown":  ["The specimen's size is shown; nothing shows how it changes"]}

A **state** is one thing the viewer sees: a component (``ui``: a function in ``ui.py`` marked
``@component``) in one condition, on one screen, backed by evidence. ``parts``: components an episode
passes into it (an overflow mark on a phone). A **feature** is a path through
states, each with the action that leads on (``null`` when the next follows by itself). An episode
walks the path of the features that list it. ``made_in`` names the episode that first built a
state, so every episode can say what it reused and what it made.

Facts the interface shows live here once: screens, states, paths, outputs, evidence, what is not
understood yet. ``PRODUCT.md`` keeps what the map cannot say: who uses the product, each selling
point's problem, why this feature and what the user does next, and its words. A selling point
names its feature (``Feature: `test-layouts```).

  demofoundry kit map                    the overview to read first: features, their states and whether each is built
  demofoundry kit map --episode <ep>     what one episode reused and what it made
"""
import importlib.util
import inspect
import json
import os
import re
import sys

BUILT, BEHAVIOUR, MISSING, NO_EVIDENCE = '✓', '◐', '✗', '?'


def component(fn):
    """Mark a function in ``ui.py`` as a component: it returns markup the films draw.
    Geometry functions (boxes, heights) stay unmarked. The map and its checks read this mark."""
    fn.df_component = True
    return fn


def load(kit_dir):
    p = os.path.join(kit_dir, 'map.json')
    if not os.path.isfile(p):
        return None
    with open(p, encoding='utf-8') as f:
        data = json.load(f)
    return {k: data.get(k, {} if k != 'unknown' else []) for k in ('screens', 'states', 'features', 'unknown')}


def components(kit_dir):
    """{name: (signature, first line of its docstring)} for the functions in ``ui.py`` marked ``@component``."""
    p = os.path.join(kit_dir, 'ui.py')
    if not os.path.isfile(p):
        return {}
    spec = importlib.util.spec_from_file_location('kit_ui_for_map', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {}
    for name, fn in vars(mod).items():
        if callable(fn) and getattr(fn, 'df_component', False):
            doc = (inspect.getdoc(fn) or '').split('\n')[0]
            out[name] = (f'{name}{inspect.signature(fn)}', doc)
    return out


def episodes_in(root):
    d = os.path.join(root, 'episodes')
    return sorted(e for e in os.listdir(d) if os.path.isfile(os.path.join(d, e, 'gen.py'))) if os.path.isdir(d) else []


def drawn_by(gen_text, comps):
    """The components a ``gen.py`` calls as ``ui.<name>(``."""
    return sorted({n for n in re.findall(r'\bui\.(\w+)\(', gen_text) if n in comps})


def problems(m, comps, root):
    """What makes the map wrong, as sentences. A state not built yet is not a problem: the map shows it."""
    out, eps = [], episodes_in(root)
    for sid, s in m['states'].items():
        if s.get('screen') not in m['screens']:
            out.append(f'state {sid}: no screen {s.get("screen")!r} in screens')
        if s.get('made_in') and s['made_in'] not in eps:
            out.append(f'state {sid}: made_in {s["made_in"]!r} is not an episode with a gen.py')
    for fid, f in m['features'].items():
        for step in f.get('path', []):
            if step[0] not in m['states']:
                out.append(f'feature {fid}: no state {step[0]!r} in states')
        for ep in f.get('episodes', []):
            if ep not in eps:
                out.append(f'feature {fid}: episode {ep!r} has no gen.py')
    named = {n for s in m['states'].values() for n in [s.get('ui'), *s.get('parts', [])]}
    for ep in eps:
        with open(os.path.join(root, 'episodes', ep, 'gen.py'), encoding='utf-8') as f:
            for name in drawn_by(f.read(), comps):
                if name not in named:
                    out.append(f'{ep} draws ui.{name}, which no state in the map names: add the state it shows')
    return out


def status(s, comps, libs):
    """(mark, why) for one state: built and exactly measured, built from behaviour only, or not built."""
    marks = ''
    if not s.get('evidence'):
        marks = NO_EVIDENCE
    if not s.get('ui') or s['ui'] not in comps:
        return MISSING + marks, 'not built'
    lib = s.get('lib') or (next(iter(libs)) if len(libs) == 1 else None)
    entry = libs.get(lib) if lib else None
    if entry is None:
        return MISSING + marks, f'library {lib!r} is not in kit.json' if lib else 'no lib named, and the kit has several'
    if entry.get('qc') != 'pass':
        return MISSING + marks, f'qc {entry.get("qc", "unchecked")}'
    return (BUILT if entry.get('precision') == 'exact' else BEHAVIOUR) + marks, ''


def overview(m, comps, libs, product=''):
    st = m['states']
    lines = [f'{product or "The product"}: {len(m["screens"])} screens, {len(st)} states, {len(m["features"])} features, '
             f'{len(comps)} components in ui.py',
             f'  {BUILT} built and measured  {BEHAVIOUR} built, sizes not measured  {MISSING} not built  {NO_EVIDENCE} no evidence', '']
    for fid, f in m['features'].items():
        eps = ', '.join(f.get('episodes', [])) or 'no episode yet'
        lines.append(f'{fid} · {f.get("name", "")} · {eps}')
        for sid, action in f.get('path', []):
            s = st.get(sid, {})
            mark, why = status(s, comps, libs) if s else (MISSING, 'not in states')
            where = m['screens'].get(s.get('screen'), {}).get('name', s.get('screen', ''))
            lines.append(f'  {mark:<2} {sid:<22} {s.get("ui") or "-":<11} {where:<14} {("→ " + action) if action else ""}{("  (" + why + ")") if why else ""}')
        if f.get('output'):
            lines.append(f'    gives: {f["output"]}')
        lines.append('')
    lines.append('Components (ui.py, @component) and the states that show them:')
    for name, (sig, doc) in sorted(comps.items()):
        shows = [sid for sid, s in st.items() if s.get('ui') == name] + [f'{sid} (part)' for sid, s in st.items() if name in s.get('parts', [])]
        lines.append(f'  {sig}')
        lines.append(f'      {doc}' if doc else '      (no docstring)')
        lines.append(f'      states: {", ".join(shows) if shows else "none (drawn inside another component)"}')
    if m['unknown']:
        lines += ['', 'Not understood yet (ask, never guess):'] + [f'  - {u}' for u in m['unknown']]
    return '\n'.join(lines)


def reuse(m, ep, order):
    """What episode ``ep`` showed: {states: {new, reused}, components: {new, reused}} over the paths of its features.
    A component is new in the episode that made its first state, in ``order`` (the episode folders)."""
    rank = {e: i for i, e in enumerate(order)}
    sids = []
    for f in m['features'].values():
        if ep in f.get('episodes', []):
            sids += [s for s, _ in f.get('path', []) if s not in sids]
    st = m['states']
    new = [s for s in sids if st.get(s, {}).get('made_in') == ep]
    first = {}
    for s in st.values():
        if s.get('ui') and s.get('made_in') in rank:
            first[s['ui']] = min(first.get(s['ui'], s['made_in']), s['made_in'], key=rank.get)
    comps = sorted({st[s]['ui'] for s in sids if st.get(s, {}).get('ui')})
    made = [c for c in comps if first.get(c) == ep]
    return {'states': {'new': new, 'reused': [s for s in sids if s not in new]},
            'components': {'new': made, 'reused': [c for c in comps if c not in made]}}


def reuse_line(ep, r):
    s, c = r['states'], r['components']
    return (f'{ep}: {len(s["new"]) + len(s["reused"])} states ({len(s["new"])} new, {len(s["reused"])} reused), '
            f'{len(c["new"]) + len(c["reused"])} components ({len(c["new"])} new: {", ".join(c["new"]) or "none"}; '
            f'{len(c["reused"])} reused: {", ".join(c["reused"]) or "none"})')


def main(root, episode=None):
    kit_dir = os.path.join(str(root), 'kit')
    m = load(kit_dir)
    if m is None:
        sys.exit('✗ no kit/map.json: draw the product\'s map first (demofoundry-kit, Understand)')
    comps = components(kit_dir)
    with open(os.path.join(kit_dir, 'kit.json'), encoding='utf-8') as f:
        libs = json.load(f).get('libs', {})
    if episode:
        ep = os.path.basename(os.path.normpath(episode))
        print(reuse_line(ep, reuse(m, ep, episodes_in(str(root)))))
        return
    product = ''
    cfg = os.path.join(str(root), 'demofoundry.json')
    if os.path.isfile(cfg):
        with open(cfg, encoding='utf-8') as f:
            product = json.load(f).get('product', '')
    print(overview(m, comps, libs, product))
    wrong = problems(m, comps, str(root))
    for p in wrong:
        print(f'  ✗ {p}')
    if wrong:
        sys.exit(1)
