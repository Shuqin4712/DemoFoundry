"""Where the studio stands: whether the product is understood, kit libraries, each episode's stage.

  demofoundry status [--root .] [--json]
"""
import argparse
import json
from pathlib import Path

from . import episode, io, productmap


def collect(root):
    config = io.load_json(root, 'demofoundry.json')
    kit = io.load_json(root, 'kit/kit.json')
    eps = []
    for path in episode.episodes(root):
        state = episode.load_state(path)
        eps.append({'name': path.name, 'generator': (path / 'gen.py').is_file(), **state})
    understood = (Path(root) / 'kit' / 'PRODUCT.md').is_file()
    m = productmap.load(str(Path(root) / 'kit'))
    pmap = None
    if m is not None:
        comps, libs = productmap.components(str(Path(root) / 'kit')), kit.get('libs', {})
        built = sum(productmap.status(s, comps, libs)[0].startswith(productmap.BUILT) or productmap.status(s, comps, libs)[0].startswith(productmap.BEHAVIOUR)
                    for s in m['states'].values())
        pmap = {'features': len(m['features']), 'states': len(m['states']), 'built': built,
                'without_episode': [f for f, v in m['features'].items() if not v.get('episodes')]}
    return {'product': config.get('product'), 'prefix': kit.get('prefix'), 'understood': understood, 'map': pmap,
            'libs': kit.get('libs', {}), 'episodes': eps}


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry status', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default='.')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    s = collect(episode.demofoundry_root(a.root))
    if a.json:
        print(json.dumps(s, indent=2, ensure_ascii=False))
        return
    print(f'{s["product"]} (prefix {s["prefix"]})')
    if not s['understood']:
        print('product: not understood yet (no kit/PRODUCT.md). Ask for sources and capabilities first: demofoundry-kit, Understand')
    pm = s['map']
    print(f'map: {pm["features"]} features, {pm["built"]} of {pm["states"]} states built'
          + (f'; no episode yet: {", ".join(pm["without_episode"])}' if pm['without_episode'] else '') if pm
          else 'map: none yet (kit/map.json). Draw it while understanding the product: demofoundry-kit, Understand')
    print(f'kit: {len(s["libs"])} libraries' + ''.join(f'\n  {k}: qc {v.get("qc", "unchecked")}' for k, v in s['libs'].items()))
    print(f'episodes: {len(s["episodes"])}')
    for e in s['episodes']:
        waiting = [k for k, v in e['checkpoints'].items() if v == 'pending'] if e['mode'] == 'review' else []
        note = f'  ✗ {e["failure"]}' if e['failure'] else (f'  waiting: {", ".join(waiting)}' if waiting else '')
        print(f'  {e["name"]}: {e["stage"]} ({e["mode"]}){note}')


if __name__ == '__main__':
    main()
