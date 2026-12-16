"""The ``demofoundry/`` folder in a product repo: config, kit, episodes.

    demofoundry/
      demofoundry.json        settings: formats, fps, language, mix. No colour or font: those are kit/tokens.json
      kit/ui.py              the product's markup functions and anchors
      kit/series.py          what every film shares: look, framing rules, opening, closing
      kit/css/, kit/icons/, kit/fonts/
      episodes/<NN>-<slug>/   one HyperFrames project per episode (gen.py writes it)

HyperFrames serves only the episode folder, so ``sync_kit`` copies the kit's theme,
css, icons and fonts into ``<episode>/assets/kit/`` on every generate (no
symlinks: they need developer mode on Windows).

Formats: ``demofoundry.json`` lists ``"formats": {"wide": [1920, 1080], "vertical": [1080, 1920]}``;
the first is the default. ``demofoundry gen <ep> --format vertical`` sets ``DEMOFOUNDRY_FORMAT``.
The default format is written into the episode folder; any other into its own HyperFrames
project at ``<episode>/formats/<name>/`` (``out``), with the narration and project files copied
in, so preview, check, snapshot and render work on it unchanged.

Variants: ``--variant <name>`` draws the same films with ``kit/variants/<name>.json`` laid over
``kit/tokens.json`` (see ``tokens.py``), into ``<episode>/variants/<name>/``: a redesign previewed
on every film while the published ones stay as they are.
"""
import importlib.util
import json
import os
import shutil

from . import tokens

KIT_ASSETS = ('theme', 'css', 'icons', 'fonts')


class Studio:
    def __init__(self, episode_root):
        self.episode = os.path.abspath(episode_root)
        self.root = self.find_root(self.episode)
        with open(os.path.join(self.root, 'demofoundry.json'), encoding='utf-8') as f:
            self.config = json.load(f)
        self.kit_dir = os.path.join(self.root, 'kit')
        self.formats = {k: tuple(v) for k, v in self.config['formats'].items()}
        self.default_format = next(iter(self.formats))
        self.format = os.environ.get('DEMOFOUNDRY_FORMAT') or self.default_format
        if self.format not in self.formats:
            raise SystemExit(f'✗ format {self.format!r} is not in demofoundry.json formats {list(self.formats)}')
        self.canvas = self.formats[self.format]
        self.vertical = self.canvas[1] > self.canvas[0]
        self.out = self.episode if self.format == self.default_format else \
            os.path.join(self.episode, 'formats', self.format)
        self.variant = os.environ.get('DEMOFOUNDRY_VARIANT', '')
        if self.variant:
            self.out = os.path.join(self.out, 'variants', self.variant)
        if self.out != self.episode:
            self._prepare_out()
        self.mix = {'vo_bus': 0.75, 'bgm_vol': 0.32, **self.config.get('mix', {})}

    @staticmethod
    def find_root(start):
        d = start
        while True:
            if os.path.isfile(os.path.join(d, 'demofoundry.json')):
                return d
            parent = os.path.dirname(d)
            if parent == d:
                raise SystemExit(f'✗ no demofoundry.json above {start}')
            d = parent

    def kit_module(self, rel):
        """Import a Python file from the kit, e.g. ``series.py``."""
        p = os.path.join(self.kit_dir, rel)
        name = os.path.splitext(os.path.basename(rel))[0]
        spec = importlib.util.spec_from_file_location(f'kit_{name}', p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def ui(self):
        """Import the kit's ``ui.py`` as a module."""
        return self.kit_module('ui.py')

    def _prepare_out(self):
        """A format's or variant's own project: project files, the final narration and the film's music, copied fresh.
        A variant is the same film in another design: same words, same clock, so the same music and its ducking."""
        os.makedirs(self.out, exist_ok=True)
        for f in ('hyperframes.json', 'package.json', 'meta.json'):
            src = os.path.join(self.episode, f)
            if os.path.isfile(src):
                with open(src, encoding='utf-8') as fh:
                    text = fh.read()
                name = os.path.basename(self.episode)
                with open(os.path.join(self.out, f), 'w', encoding='utf-8', newline='\n') as fh:
                    fh.write(text.replace(f'-{name}"', f'-{name}-{self.variant or self.format}"'))
        for rel in (('voice', 'final'), ('assets', 'media'), ('assets', 'bgm')):          # narration, the episode's own media, its music
            src, dst = os.path.join(self.episode, *rel), os.path.join(self.out, *rel)
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
        src, dst = os.path.join(self.episode, '_build', 'bgm-carve.json'), os.path.join(self.out, '_build', 'bgm-carve.json')
        if os.path.isfile(dst):
            os.remove(dst)
        if os.path.isfile(src):                                          # the music's ducking under the voice (hf.carve)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)

    def sync_kit(self):
        """Copy kit theme, css, icons and fonts into ``<out>/assets/kit/`` (replaced each time)."""
        dst_root = os.path.join(self.out, 'assets', 'kit')
        if os.path.isdir(dst_root):
            shutil.rmtree(dst_root)
        for d in KIT_ASSETS:
            src = os.path.join(self.kit_dir, d)
            if os.path.isdir(src):
                shutil.copytree(src, os.path.join(dst_root, d))
        tokens.write_css(self.kit_dir, os.path.join(dst_root, 'css'))      # the design values, beside the kit's own CSS
        # kit/assets/<x> lands at <out>/assets/<x>, for component libraries whose CSS uses fixed paths
        extra = os.path.join(self.kit_dir, 'assets')
        if os.path.isdir(extra):
            for name in sorted(os.listdir(extra)):
                src, dst = os.path.join(extra, name), os.path.join(self.out, 'assets', name)
                if os.path.isdir(dst):
                    shutil.rmtree(dst)
                if os.path.isdir(src):
                    shutil.copytree(src, dst)
        return 'assets/kit'
