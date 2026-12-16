"""Regenerate the whole series after the product changed, and say what needs a look.

  demofoundry regen [--root .] [--variant NAME] [--check] [--json]

Change the kit (``kit/tokens.json``, a component, a word), then run this. Every episode is
generated again and compared with what it was, then every redesign in ``kit/variants/`` is drawn
on it in the same run, so a film and its variants never drift apart. Each film gets a verdict:

  same       nothing in this film changed
  updated    redrawn; nothing to decide
  look       redrawn, but a shot no longer held its subject at a readable size, so the camera
             moved in on the part it is about: look at that shot
  re-voice   the narration says a word the product no longer uses: the sentences are listed
  failed     the generator stopped, or ``--check`` found errors

A variant (``kit/variants/NAME.json``) is a redesign previewed on every film, written to
``<episode>/variants/NAME/`` beside the published one. ``--variant NAME`` draws only that one
(the published films are always drawn first). ``--check`` also runs ``hyperframes check`` on each result.
``kit/tokens.json`` remembers the words: an episode's narration is compared with the words it
was voiced for (``_build/words.json``, written the first time and after a new take).

Exits 1 when a film failed, 0 otherwise.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from . import episode, io, tokens

ORDER = ('same', 'updated', 'look', 're-voice', 'failed')
MARK = {'same': '=', 'updated': '✓', 'look': '◐', 're-voice': '♪', 'failed': '✗'}


def picture(out):
    """A digest of what a film draws: its compositions, index and the kit CSS it loads."""
    h = hashlib.sha256()
    files = [out / 'index.html', *sorted((out / 'compositions').rglob('*.html')), *sorted((out / 'assets' / 'kit' / 'css').glob('*.css'))]
    for f in files:
        if f.is_file():
            h.update(f.name.encode()); h.update(f.read_bytes())
    return h.hexdigest()


def spoken(ep):
    """{paragraph id: narration} from the episode's voice settings."""
    p = Path(ep) / 'voice' / 'voice.json'
    return json.loads(p.read_text(encoding='utf-8')).get('paragraphs', {}) if p.is_file() else {}


def voice_digest(ep):
    return hashlib.sha256(json.dumps(spoken(ep), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def says(text, label):
    return re.search(r'(?<!\w)' + re.escape(label) + r'(?!\w)', text, re.I) is not None


def stale_words(ep, words, remember=True):
    """[(old, new, [paragraph ids])] for labels the narration says and the product renamed."""
    p, voice = Path(ep) / '_build' / 'words.json', voice_digest(ep)
    old = json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None
    if old is None or old.get('voice') != voice:            # first run, or a new take: it was voiced for today's words
        if remember:
            io.write_json(str(ep), '_build/words.json', {'voice': voice, 'text': words}, indent=1)
        return []
    out = []
    for key, was in old['text'].items():
        now = words.get(key)
        if now and now != was:
            where = [pid for pid, text in spoken(ep).items() if says(text, was)]
            if where:
                out.append((was, now, where))
    return out


def run(ep, variant, check):
    """Generate one episode. Returns {name, verdict, notes}."""
    out = Path(ep) / 'variants' / variant if variant else Path(ep)
    before = picture(out) if (out / 'index.html').is_file() else None
    notes_file = out / '_build' / 'framing.json'
    if notes_file.is_file():
        notes_file.unlink()
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'DEMOFOUNDRY_VARIANT': variant or '', 'DEMOFOUNDRY_FRAMING': str(notes_file)}
    cmd = [sys.executable, '-m', 'demofoundry', 'gen', str(ep)]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        last = [x for x in r.stderr.strip().splitlines() if x.strip()]
        return {'name': Path(ep).name, 'verdict': 'failed', 'notes': [last[-1] if last else 'the generator stopped']}
    verdict, notes = ('same' if picture(out) == before else 'updated'), []
    for n in json.loads(notes_file.read_text(encoding='utf-8')) if notes_file.is_file() else []:
        notes.append(f'shot "{n["shot"]}" moved in on its subject ({n["why"]})')
        verdict = 'look'
    return {'name': Path(ep).name, 'verdict': verdict, 'notes': notes, 'out': str(out)} if not check else checked(Path(ep).name, verdict, notes, out)


def checked(name, verdict, notes, out):
    from .render import hf_command
    r = subprocess.run([*hf_command(), 'check', str(out)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        errors = [x.strip() for x in (r.stdout + r.stderr).splitlines() if x.strip().startswith('✗')]
        verdict = 'failed'
        notes = notes + [f'hyperframes check: {len(errors) or "some"} errors'] + [f'  {e[:160]}' for e in errors[:3]]
    return {'name': name, 'verdict': verdict, 'notes': notes, 'out': str(out)}


def variants(kit, only=None):
    """The redesigns in ``kit/variants/``, or just ``only``."""
    if only:
        if not os.path.isfile(os.path.join(kit, 'variants', f'{only}.json')):
            sys.exit(f'✗ no kit/variants/{only}.json')
        return [only]
    d = os.path.join(kit, 'variants')
    return sorted(f[:-5] for f in os.listdir(d) if f.endswith('.json')) if os.path.isdir(d) else []


def label(res):
    return f'{res["name"]} [{res["variant"]}]' if res['variant'] else res['name']


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry regen', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default='.')
    ap.add_argument('--variant', help='draw only this redesign beside the published films')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    root = episode.demofoundry_root(a.root)
    eps = [e for e in episode.episodes(root) if (e / 'gen.py').is_file()]
    if not eps:
        sys.exit('✗ no episode with a gen.py yet')
    kit = os.path.join(root, 'kit')
    has_tokens = os.path.isfile(os.path.join(kit, 'tokens.json'))
    if a.variant and not has_tokens:
        sys.exit('✗ --variant needs kit/tokens.json')
    names = variants(kit, a.variant) if has_tokens else []
    words = {v: tokens.load(kit, v).data['text'] if has_tokens else {} for v in ['', *names]}
    results = []
    for ep in eps:
        for v in ['', *names]:                              # the published film first: it remembers the words it was voiced for
            res = {**run(ep, v, a.check), 'variant': v}
            for was, now, where in stale_words(ep, words[v], remember=not v):
                res['notes'].append(f'says "{was}", the product now says "{now}": voice {", ".join(where)} again')
                if res['verdict'] != 'failed':
                    res['verdict'] = 're-voice'
            results.append(res)
            if not a.json:
                print(f'{MARK[res["verdict"]]} {label(res)}: {res["verdict"]}')
                for n in res['notes']:
                    print(f'    {n}')
    if a.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        count = {v: sum(r['verdict'] == v for r in results) for v in ORDER}
        print(f'{len(eps)} episodes, {len(results)} films: ' + ', '.join(f'{n} {v}' for v, n in count.items() if n))
    if any(r['verdict'] == 'failed' for r in results):
        sys.exit(1)


if __name__ == '__main__':
    main()
