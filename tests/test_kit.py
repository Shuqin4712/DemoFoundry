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

from demofoundry import kit, productmap, tokens  # noqa: E402


def run(*args, cwd):
    env = {**os.environ, 'PYTHONPATH': str(ENGINE), 'PYTHONIOENCODING': 'utf-8'}
    return subprocess.run([sys.executable, '-m', 'demofoundry', *map(str, args)], cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8')


class Kit(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp(prefix='df-kit-'))
        self.addCleanup(shutil.rmtree, self.repo, True)
        run('init', '--product', 'Acme', '--no-upstream', cwd=self.repo)
        self.m = self.repo / 'demofoundry/kit'
        self.assertEqual(run('kit', 'new', 'editor', cwd=self.repo).returncode, 0)

    def data(self):
        return json.loads((self.m / 'kit.json').read_text(encoding='utf-8'))


class Library(Kit):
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
        data = self.data()
        data['libs']['editor'] = {'evidence': ['recording'], 'qc': 'pass', 'precision': 'behaviour', 'note': 'seen by eye', 'passed_over': ['nothing shown']}
        (self.m / 'kit.json').write_text(json.dumps(data), encoding='utf-8')
        r = run('kit', 'check', cwd=self.repo)
        self.assertEqual(r.returncode, 0)
        self.assertIn('not exactly measured: editor', r.stdout)
        self.assertIn('editor passed over nothing shown (seen by eye)', r.stdout)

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


class ProofVerdict(unittest.TestCase):
    SPEC = '<section class="spec" data-mode="side"><div class="stack"><img src="{}" width="10"></div><table>{}</table></section>'
    OK, BAD = '<tr class="pass"><td>width</td></tr>', '<tr class="fail"><td>title &amp; ink</td><td>17</td></tr>'

    def problems(self, dom, precision='exact'):
        return kit.proof_problems(dom, Path(__file__).parent, precision)

    def test_clean_page_passes(self):
        self.assertEqual(self.problems(self.SPEC.format('test_kit.py', self.OK)), [])

    def test_failing_rows_are_named(self):
        self.assertEqual(self.problems(self.SPEC.format('test_kit.py', self.OK + self.BAD)), ['1 of 2 measurements fail: title & ink'])

    def test_empty_page_proves_nothing(self):
        self.assertIn('no specimen', self.problems('<div id="sheet"></div><script>el.innerHTML=\'' + self.SPEC + '\'</script>')[0])

    def test_exact_needs_a_measurement_but_behaviour_does_not(self):
        dom = self.SPEC.format('test_kit.py', '')
        self.assertIn('nothing is measured', self.problems(dom)[0])
        self.assertEqual(self.problems(dom, 'behaviour'), [])

    def test_missing_evidence_image_is_named(self):
        self.assertEqual(self.problems(self.SPEC.format('gone.png', self.OK)), ['no such evidence image: gone.png'])


@unittest.skipUnless(os.environ.get('DF_HF_CHECK') == '1', 'set DF_HF_CHECK=1 to open proof pages')
class RecordReadsTheProof(Kit):
    def specimen(self, width):
        (self.m / 'ui.py').write_text('def card(i): return f\'<div class="acme-editor" id="{i}" style="position:absolute;width:120px;height:40px"></div>\'\n')
        gen = self.m / 'proof/editor.gen.py'
        gen.write_text(gen.read_text(encoding='utf-8').replace("# 'card': ui.card('c'),", "'card': ui.card('c'),"))
        (self.m / 'evidence/editor/card.png').write_bytes(b'')
        page = self.m / 'proof/editor.page.html'
        page.write_text(page.read_text(encoding='utf-8').replace('var SPECS = [', "var SPECS = [{id:'card',title:'Card',ref:'../evidence/editor/card.png',rw:400,rh:200,x:0,y:0,s:1,"
                        "metrics:[['card width', %d, (n,q)=>n.getBoundingClientRect().width]],html:()=>MARKUP.card}," % width), encoding='utf-8')

    def record(self, *extra):
        return run('kit', 'record', 'editor', '--evidence', 'screenshot', '--qc', 'pass', '--precision', 'exact', *extra, cwd=self.repo)

    def test_a_matching_page_passes(self):
        self.specimen(120)
        r = self.record()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn('passed_over', self.data()['libs']['editor'])

    def test_a_failing_page_is_refused_until_a_note_explains(self):
        self.specimen(124)
        r = self.record()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('1 of 1 measurements fail: card width', r.stderr)
        self.assertEqual(self.data()['libs']['editor']['qc'], 'unchecked')
        self.assertEqual(self.record('--note', 'the product changed it last week').returncode, 0)
        self.assertEqual(self.data()['libs']['editor']['passed_over'], ['1 of 1 measurements fail: card width'])


class TypedColours(unittest.TestCase):
    """A colour typed in the kit's CSS is what a theme flip misses."""

    def test_finds_hex_rgb_and_fallbacks_not_ids_or_comments(self):
        css = ('/* was #fff */\n#a1b2c3 .x { gap: 4px; }\n.card { color: #e5e5e5;\n  background: var(--ob-tint, rgba(255,255,255,.067)); }\n'
               '.ok { color: var(--or-ink); box-shadow: 0 1px 2px color-mix(in srgb, var(--or-shadow) 6%, transparent); }\n'
               '.h { fill: hsl(20 50% 50%); }\n')
        self.assertEqual([line for line, _ in tokens.typed_colours(css)], [3, 4, 6])
        self.assertIn('#e5e5e5', tokens.typed_colours(css)[0][1])

    def test_the_example_has_none(self):
        example = Path(__file__).resolve().parents[1] / 'skills/demofoundry/examples/frisket/demofoundry/kit'
        self.assertEqual(tokens.lint_kit(str(example)), [])

    def test_kit_check_names_the_line(self):
        repo = Path(tempfile.mkdtemp(prefix='df-lint-'))
        self.addCleanup(shutil.rmtree, repo, True)
        run('init', '--product', 'Acme', '--no-upstream', cwd=repo)
        css = repo / 'demofoundry/kit/css/editor.css'
        css.write_text('.ac-x { color: #fff; }\n', encoding='utf-8')
        r = run('kit', 'check', cwd=repo)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn('css/editor.css:1  color: #fff', r.stdout)


EXAMPLE_ROOT = Path(__file__).resolve().parents[1] / 'skills/demofoundry/examples/frisket/demofoundry'


class ProductMap(unittest.TestCase):
    """What the product can do, as states of its interface: read first, checked, counted per episode."""

    @classmethod
    def setUpClass(cls):
        cls.kit = str(EXAMPLE_ROOT / 'kit')
        cls.m = productmap.load(cls.kit)
        cls.comps = productmap.components(cls.kit)
        cls.libs = json.loads((EXAMPLE_ROOT / 'kit/kit.json').read_text(encoding='utf-8'))['libs']

    def test_the_example_is_whole(self):
        self.assertEqual(productmap.problems(self.m, self.comps, str(EXAMPLE_ROOT)), [])
        self.assertIn('axis_row', self.comps)
        self.assertNotIn('knob', self.comps)                                # geometry is not a component

    def test_each_episode_says_what_it_reused(self):
        order = productmap.episodes_in(str(EXAMPLE_ROOT))
        first, second = (productmap.reuse(self.m, ep, order) for ep in order)
        self.assertEqual((len(first['states']['new']), first['states']['reused']), (7, []))
        self.assertEqual(sorted(second['components']['new']), ['layout_chip', 'phone_article', 'poster_layout', 'proof', 'web_article'])
        self.assertEqual(sorted(second['components']['reused']), ['axis_row', 'specimen', 'style_row', 'toast', 'window'])
        self.assertEqual(sorted(second['states']['reused']), ['axis.dragging', 'specimen.default', 'specimen.tuned', 'styles.saved'])

    def test_overview_shows_paths_and_the_catalog(self):
        text = productmap.overview(self.m, self.comps, self.libs, 'Frisket')
        self.assertRegex(text, r'✓\s+axis.dragging\s+axis_row')
        self.assertIn('axis_row(wid, i, value, steps=None)', text)
        self.assertIn('states: layouts.phone-over, layouts.phone-fits', text)
        self.assertIn("Specimen view's size", text)

    def test_status_of_a_state(self):
        self.assertEqual(productmap.status({'ui': 'nope', 'evidence': 'x'}, self.comps, self.libs)[0], '✗')
        self.assertEqual(productmap.status({'ui': 'poster'}, self.comps, self.libs)[0], '✓?')
        loose = {'frisket': {**self.libs['frisket'], 'precision': 'behaviour'}}
        self.assertEqual(productmap.status({'ui': 'poster', 'evidence': 'x'}, self.comps, loose)[0], '◐')

    def test_wrong_references_are_problems(self):
        m = json.loads(json.dumps(self.m))
        m['states']['specimen.tuned']['screen'] = 'nowhere'
        m['features']['tune-axes']['path'].append(['axis.gone', None])
        for state in ('toast.exported', 'toast.proofs'):
            m['states'][state]['ui'] = 'toaster'                            # ep 01 still draws ui.toast
        found = productmap.problems(m, self.comps, str(EXAMPLE_ROOT))
        self.assertTrue(any("no screen 'nowhere'" in p for p in found), found)
        self.assertTrue(any("no state 'axis.gone'" in p for p in found), found)
        self.assertTrue(any('01-tune draws ui.toast' in p for p in found), found)

    def test_a_new_studio_has_an_empty_map_that_passes(self):
        repo = Path(tempfile.mkdtemp(prefix='df-map-'))
        self.addCleanup(shutil.rmtree, repo, True)
        run('init', '--product', 'Acme', '--no-upstream', cwd=repo)
        self.assertTrue((repo / 'demofoundry/kit/map.json').is_file())
        r = run('kit', 'check', cwd=repo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(run('kit', 'map', cwd=repo).returncode, 0)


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
