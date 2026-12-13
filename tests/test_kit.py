"""Kit commands: libraries, proof pages from ui.py, QC records, CSS scoping."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ENGINE = Path(__file__).resolve().parents[1] / 'skills/demofoundry/engine'
sys.path.insert(0, str(ENGINE))

from demofoundry import kit  # noqa: E402


def run(*args, cwd):
    env = {**os.environ, 'PYTHONPATH': str(ENGINE), 'PYTHONIOENCODING': 'utf-8'}
    return subprocess.run([sys.executable, '-m', 'demofoundry', *map(str, args)], cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8')


class Library(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp(prefix='df-kit-'))
        self.addCleanup(shutil.rmtree, self.repo, True)
        run('init', '--product', 'Acme', '--no-upstream', cwd=self.repo)
        self.m = self.repo / 'demofoundry/kit'
        self.assertEqual(run('kit', 'new', 'editor', cwd=self.repo).returncode, 0)

    def data(self):
        return json.loads((self.m / 'kit.json').read_text(encoding='utf-8'))

    def test_new_lays_out_library(self):
        for rel in ('css/editor.css', 'proof/editor.page.html', 'proof/editor.gen.py', 'proof/gallery.html', 'evidence/editor/README.md'):
            self.assertTrue((self.m / rel).is_file(), rel)
        page = (self.m / 'proof/editor.page.html').read_text(encoding='utf-8')
        self.assertIn('"css/editor"', page)
        self.assertIn(".acme-editor", page)
        self.assertEqual(self.data()['libs']['editor']['qc'], 'unchecked')

    def test_rejects_duplicate(self):
        self.assertNotEqual(run('kit', 'new', 'editor', cwd=self.repo).returncode, 0)

    def test_proof_uses_ui_markup_and_anchors(self):
        (self.m / 'ui.py').write_text("BTN = (10, 20)\ndef card(i): return f'<div id=\"{i}\"></script></div>'\n")
        gen = self.m / 'proof/editor.gen.py'
        gen.write_text(gen.read_text(encoding='utf-8').replace("# 'card': ui.card('c'),", "'card': ui.card('c'),").replace("# 'button': ui.BUTTON,", "'button': ui.BTN,"))
        r = run('kit', 'proof', 'editor', cwd=self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (self.m / 'proof/editor.html').read_text(encoding='utf-8')
        self.assertIn('var ANCHORS = {"button": [10, 20]};', html)
        self.assertIn('<\\/script>', html)                     # markup cannot close the page's script
        self.assertNotIn('__MARKUP__', html)

    def test_pass_needs_precision(self):
        self.assertNotEqual(run('kit', 'record', 'editor', '--evidence', 'recording', '--qc', 'pass', cwd=self.repo).returncode, 0)

    def test_recording_cannot_claim_exact(self):
        r = run('kit', 'record', 'editor', '--evidence', 'recording', '--qc', 'pass', '--precision', 'exact', cwd=self.repo)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('exact precision', r.stderr)

    def test_check_blocks_until_passed_and_names_inexact(self):
        self.assertNotEqual(run('kit', 'check', cwd=self.repo).returncode, 0)
        run('kit', 'record', 'editor', '--evidence', 'recording', '--qc', 'pass', '--precision', 'behaviour', cwd=self.repo)
        r = run('kit', 'check', cwd=self.repo)
        self.assertEqual(r.returncode, 0)
        self.assertIn('not exactly measured: editor', r.stdout)

    def test_check_names_missing_library(self):
        r = run('kit', 'check', 'panels', cwd=self.repo)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('panels: not in the kit', r.stdout)

    def test_tokens_reach_the_episode(self):
        (self.m / 'tokens.json').write_text(json.dumps({'prefix': 'acme', 'color': {'ink': '#111111'}, 'font': {'ui': 'Inter'}}), encoding='utf-8')
        from demofoundry.studio import Studio
        ep = self.repo / 'demofoundry/episodes/01-x'
        ep.mkdir(parents=True)
        Studio(str(ep)).sync_kit()
        self.assertTrue((ep / 'assets/kit/theme/base.css').is_file())
        css = (ep / 'assets/kit/css/tokens.css').read_text(encoding='utf-8')
        self.assertIn('--acme-ink: #111111;', css)
        self.assertIn('--acme-font-ui: Inter;', css)


class Scope(unittest.TestCase):
    def test_selectors_and_lists(self):
        self.assertEqual(kit.scope_css('.a, .b > c { x: 1 }', '.s'), '.s .a, .s .b > c { x: 1 }')

    def test_root_becomes_scope(self):
        self.assertEqual(kit.scope_css(':root { --a: 1 }', '.s'), '.s { --a: 1 }')

    def test_media_is_nested_and_at_rules_kept(self):
        css = '@media (min-width: 1px) { .a { x: 1 } } @font-face { font-family: F } @keyframes k { from { x: 0 } }'
        out = kit.scope_css(css, '.s')
        self.assertIn('@media (min-width: 1px) {', out)
        self.assertIn('.s .a {', out)
        self.assertIn('@font-face { font-family: F }', out)
        self.assertIn('@keyframes k { from { x: 0 } }', out)

    def test_comments_and_imports_survive(self):
        self.assertEqual(kit.scope_css('/* note */@import "x.css";.a{y:1}', '.s'), '/* note */@import "x.css";.s .a {y:1}')


if __name__ == '__main__':
    unittest.main()


class Formats(unittest.TestCase):
    """Only the first format is made by default; another one is asked for by name."""

    def test_non_default_format_writes_its_own_project(self):
        import json as _json
        from demofoundry.studio import Studio
        root = Path(tempfile.mkdtemp(prefix='df-fmt-'))
        self.addCleanup(shutil.rmtree, root, True)
        (root / 'demofoundry.json').write_text(_json.dumps({'formats': {'wide': [1920, 1080], 'vertical': [1080, 1920]}}))
        ep = root / 'episodes' / '01-x'
        ep.mkdir(parents=True)
        s = Studio(str(ep))
        self.assertEqual((s.format, s.canvas, s.out), ('wide', (1920, 1080), str(ep)))
        os.environ['DEMOFOUNDRY_FORMAT'] = 'vertical'
        self.addCleanup(os.environ.pop, 'DEMOFOUNDRY_FORMAT', None)
        s = Studio(str(ep))
        self.assertTrue(s.vertical)
        self.assertEqual(s.out, str(ep / 'formats' / 'vertical'))
