"""One place for what a redesign changes: colours, fonts, sizes and words.

``kit/tokens.json`` holds the product's design values. The kit's Python reads sizes and
words from it, the kit's CSS reads the same values as custom properties, and an episode
asks for colours and labels by role. Nothing downstream writes a hex value, a column width
or a button label a second time, so one edit reaches every film::

    {"prefix": "or",
     "color": {"accent": "#d9480f", "ink": "#14231b"},      → var(--or-accent)
     "font":  {"ui": "Inter, sans-serif"},                 → var(--or-font-ui)
     "size":  {"col_w": 288},                               → var(--or-col-w) = 288px
     "text":  {"review": "In review"}}                      → T.text('review')

A variant previews a redesign without touching the product as it is today:
``kit/variants/<name>.json`` overrides any of the values, and ``demofoundry gen <episode>
--variant <name>`` (or ``demofoundry regen --variant <name>``) writes the film into
``<episode>/variants/<name>/``.
"""
import json
import os
import re

GROUPS = ('color', 'font', 'size', 'text')


class Tokens:
    def __init__(self, data):
        self.prefix = data.get('prefix', 'ui')
        self.data = {g: dict(data.get(g, {})) for g in GROUPS}

    def _get(self, group, name):
        try:
            return self.data[group][name]
        except KeyError:
            raise KeyError(f'no {group} token {name!r} in kit/tokens.json; it has {", ".join(sorted(self.data[group]))}') from None

    def color(self, name): return self._get('color', name)
    def font(self, name): return self._get('font', name)
    def size(self, name): return self._get('size', name)
    def text(self, name): return self._get('text', name)

    def rgb(self, name):
        """``'217,72,15'``: for ``rgba()`` strings and ``Look`` lights."""
        return hex_rgb(self.color(name))

    def rgba(self, name, alpha):
        return f'rgba({self.rgb(name)},{alpha})'

    def var(self, name, group='color'):
        """The custom property carrying a token, for CSS and inline styles."""
        self._get(group, name)
        return f'var(--{self.prefix}-{"font-" if group == "font" else ""}{name.replace("_", "-")})'

    def css(self):
        """The tokens as custom properties, for every page that shows the kit."""
        out = [f'--{self.prefix}-{k.replace("_", "-")}: {v};' for k, v in self.data['color'].items()]
        out += [f'--{self.prefix}-font-{k.replace("_", "-")}: {v};' for k, v in self.data['font'].items()]
        out += [f'--{self.prefix}-{k.replace("_", "-")}: {v}px;' for k, v in self.data['size'].items()]
        return '/* generated from kit/tokens.json; edit that */\n:root {\n  ' + '\n  '.join(out) + '\n}\n'


def hex_rgb(h):
    if not re.fullmatch(r'#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})', h):
        raise ValueError(f'a colour token used as rgb must be #rgb or #rrggbb, not {h!r}')
    h = h[1:]
    h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    return ','.join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def merge(base, over):
    """``over`` laid on ``base``. A value the base does not have is a typo, not a new token."""
    out = {**base, **{g: dict(base.get(g, {})) for g in GROUPS}}
    for g in GROUPS:
        for k, v in over.get(g, {}).items():
            if k not in out[g]:
                raise ValueError(f'variant sets {g} token {k!r}, which kit/tokens.json does not have')
            out[g][k] = v
    return out


def variant_path(kit_dir, name):
    return os.path.join(kit_dir, 'variants', f'{name}.json')


def write_css(kit_dir, folder, variant=None):
    """``tokens.css`` in ``folder`` when the kit has tokens. Returns whether it has."""
    if not os.path.isfile(os.path.join(kit_dir, 'tokens.json')):
        return False
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, 'tokens.css'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(load(kit_dir, variant).css())
    return True


def load(kit_dir, variant=None):
    """The kit's tokens; ``variant`` defaults to ``DEMOFOUNDRY_VARIANT`` (set by ``--variant``)."""
    variant = variant if variant is not None else os.environ.get('DEMOFOUNDRY_VARIANT', '')
    with open(os.path.join(kit_dir, 'tokens.json'), encoding='utf-8') as f:
        data = json.load(f)
    if variant:
        p = variant_path(kit_dir, variant)
        if not os.path.isfile(p):
            raise SystemExit(f'✗ no variant {variant!r}: {p} does not exist')
        with open(p, encoding='utf-8') as f:
            data = merge(data, json.load(f))
    return Tokens(data)
