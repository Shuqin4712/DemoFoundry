"""tokens, glide and regen: a redesign reaches every film, and the command says what needs a look."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENGINE = os.path.join(ROOT, 'skills', 'demofoundry', 'engine')
sys.path.insert(0, ENGINE)

from demofoundry import glide, hf, lens, light, regen, studio, tokens  # noqa: E402

EXAMPLE = os.path.join(ROOT, 'skills', 'demofoundry', 'examples', 'frisket')


class Tokens(unittest.TestCase):
    base = {'prefix': 'ac', 'color': {'ink': '#14231b'}, 'size': {'col_w': 280}, 'text': {'review': 'In review'}}

    def test_css_and_lookup(self):
        t = tokens.Tokens(self.base)
        self.assertIn('--ac-col-w: 280px;', t.css())
        self.assertEqual(t.var('col_w', 'size'), 'var(--ac-col-w)')
        self.assertEqual(t.rgba('ink', .5), 'rgba(20,35,27,0.5)')
        with self.assertRaisesRegex(KeyError, 'no color token'):
            t.color('inc')

    def test_variant_overrides_and_rejects_typos(self):
        self.assertEqual(tokens.merge(self.base, {'size': {'col_w': 320}})['size']['col_w'], 320)
        self.assertEqual(self.base['size']['col_w'], 280)
        with self.assertRaisesRegex(ValueError, 'col_width'):
            tokens.merge(self.base, {'size': {'col_width': 320}})


class Glide(unittest.TestCase):
    def test_ends_where_it_should(self):
        for a, b in (((0, 0, 1), (900, 300, 2.5)), ((50, 50, 3), (50, 50, 1)), ((0, 0, 2), (2000, 0, 2))):
            _, at = glide.route(a, b, 1920)
            for got, want in zip(at(0) + at(1), a + b):
                self.assertAlmostEqual(got, want, places=4)

    def test_long_trip_pulls_back(self):
        _, at = glide.route((0, 0, 3), (4000, 0, 3), 1920)
        self.assertLess(at(.5)[2], 2)

    def test_rig_lands_on_the_shot(self):
        tl = hf.Timeline()
        rig = lens.Rig(tl, lens.Shot(0, 0, 1))
        end = rig.glide(1.0, lens.Shot(400, 200, 2))
        self.assertEqual(rig.scr(400, 200, end), (960, 540))
        with self.assertRaises(ValueError):
            rig.scr(0, 0, 1.1)


class Keep(unittest.TestCase):
    def test_moves_in_instead_of_failing(self):
        lens.NOTES.clear()
        wide, part = (0, 0, 2600, 500), (0, 0, 500, 300)
        with self.assertRaises(ValueError):
            lens.frame(wide, text=15)
        shot = lens.frame(wide, text=15, keep=part, name='board')
        self.assertGreaterEqual(shot.s * 15, 28 - 1e-3)
        self.assertEqual([n['shot'] for n in lens.NOTES], ['board'])
        lens.NOTES.clear()

    def test_shows_the_subject_beside_the_part_not_empty_space(self):
        dialog, settings = (0, 0, 1178, 442), (797, 80, 340, 320)          # the part sits at the right edge
        shot = lens.frame(dialog, text=16, fill=1.0, keep=settings, name='dialog')
        sx, sy, sw, sh = lens.Frame().safe_rect
        x, y, w, h = lens.project_box(dialog, shot)
        self.assertAlmostEqual(x + w, sx + sw, delta=.1)                    # the dialog's edge is the frame's edge
        self.assertLess(x, sx)
        self.assertAlmostEqual(y + h / 2, sy + sh / 2, delta=.1)            # it fits on this axis: centred
        kx, _, kw, _ = lens.project_box(settings, shot)
        self.assertTrue(sx <= kx and kx + kw <= sx + sw)
        lens.NOTES.clear()


class Light(unittest.TestCase):
    def test_leaves_are_the_same_every_time(self):
        self.assertEqual(light.leaves('#1d3a2a', seed=3), light.leaves('#1d3a2a', seed=3))

    def test_flood_covers_the_corner_farthest_from_its_cause(self):
        tl = hf.Timeline()
        light.flood(tl, 'focus', 1, (0, 0))
        self.assertIn(f'circle({light._reach(0, 0, (1920, 1080))}px', tl.T[0])
        self.assertGreater(light._reach(0, 0, (1920, 1080)), 2202)


class Enter(unittest.TestCase):
    def test_hidden_from_the_first_frame(self):
        tl = hf.Timeline()
        tl.enter('#a', '{autoAlpha: 0}', '{autoAlpha: 1, duration: .3}', 2)
        self.assertEqual(tl.INIT, ['gsap.set("#a", {autoAlpha: 0});'])


def drawn(folder, names):
    """What a run leaves in an episode: renders, scratch, the redesigns drawn beside it (kit/variants stays)."""
    skip = {'renders', 'runtime-state', '.hyperframes'}
    return [n for n in names if n in skip or (n == 'variants' and os.path.basename(folder) != 'kit')]


class Redesign(unittest.TestCase):
    """The promise of the project, on the worked example: change the product, run one command."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='df-regen-')
        cls.root = os.path.join(cls.tmp, 'frisket', 'demofoundry')
        shutil.copytree(os.path.join(EXAMPLE, 'demofoundry'), cls.root, ignore=drawn)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def regen(self, *args):
        """{(episode number, variant): result}."""
        env = {**os.environ, 'PYTHONPATH': ENGINE, 'PYTHONIOENCODING': 'utf-8'}
        r = subprocess.run([sys.executable, '-m', 'demofoundry', 'regen', '--root', self.root, '--json', *args], env=env, capture_output=True, text=True, encoding='utf-8')
        self.assertTrue(r.stdout, r.stderr)
        return r.returncode, {(e['name'][:2], e['variant']): e for e in json.loads(r.stdout)}

    def test_redesign_reaches_every_film_in_one_run(self):
        self.regen()
        code, films = self.regen()
        self.assertEqual(code, 0, films)
        self.assertEqual(sorted(films), [('01', ''), ('01', 'night'), ('02', ''), ('02', 'night')])
        for (_, variant), film in films.items():
            if not variant:                                             # nothing changed: the published film is as it was
                self.assertEqual(film['verdict'], 'same')
                continue
            with open(os.path.join(film['out'], 'assets/kit/css/tokens.css'), encoding='utf-8') as f:
                self.assertIn('--fr-insp-w: 376px', f.read())
            self.assertTrue(os.path.isfile(os.path.join(film['out'], 'assets/score/score.wav')), film)    # the variant has its music
        self.assertEqual(films['02', 'night']['verdict'], 're-voice')   # the redesign renames a tab the narration says
        self.assertTrue(any('"Layouts"' in n and '"Previews"' in n for n in films['02', 'night']['notes']), films['02', 'night'])
        self.assertNotEqual(films['01', 'night']['verdict'], 're-voice')
        code, one = self.regen('--variant', 'night')                    # one redesign: still beside the published films
        self.assertEqual(sorted(one), sorted(films))
        self.assertEqual({e['verdict'] for k, e in one.items() if not k[1]}, {'same'})

    def test_a_variant_plays_the_films_music(self):
        ep = os.path.join(self.root, 'episodes', '01-tune')
        for rel, data in (('assets/bgm/track.wav', b'RIFF'), ('_build/bgm-carve.json', b'{}')):
            os.makedirs(os.path.dirname(os.path.join(ep, rel)), exist_ok=True)
            with open(os.path.join(ep, rel), 'wb') as f:
                f.write(data)
        try:
            os.environ['DEMOFOUNDRY_VARIANT'] = 'night'
            out = studio.Studio(ep).out
        finally:
            del os.environ['DEMOFOUNDRY_VARIANT']
            shutil.rmtree(os.path.join(ep, 'assets', 'bgm'))
            os.remove(os.path.join(ep, '_build', 'bgm-carve.json'))
        for rel in ('assets/bgm/track.wav', '_build/bgm-carve.json'):
            self.assertTrue(os.path.isfile(os.path.join(out, rel)), rel)

    def test_a_broken_generator_is_reported(self):
        bad = os.path.join(self.root, 'episodes', '03-broken')
        os.makedirs(bad)
        with open(os.path.join(bad, 'gen.py'), 'w', encoding='utf-8') as f:
            f.write('raise ValueError("no such card")\n')
        try:
            code, eps = self.regen()
        finally:
            shutil.rmtree(bad)
        self.assertEqual((code, eps['03', '']['verdict']), (1, 'failed'))
        self.assertIn('no such card', eps['03', '']['notes'][0])

    def test_says_matches_whole_labels(self):
        self.assertTrue(regen.says('lands in In review, and', 'In review'))
        self.assertFalse(regen.says('in reviewing', 'In review'))


class ExampleHasNoSecondCopies(unittest.TestCase):
    """What a redesign changes is written once."""

    def test_no_literal_colour_or_label_in_episodes(self):
        for ep in ('01-tune', '02-layouts'):
            with open(os.path.join(EXAMPLE, 'demofoundry', 'episodes', ep, 'gen.py'), encoding='utf-8') as f:
                code = '\n'.join(line.split('# ')[0] for line in f.read().split('"""', 2)[2].splitlines())
            self.assertNotRegex(code, r"'(Export poster|Export proofs|Save as style|Update style)'|>(Layouts|Fits)<")      # cue words are narration, not labels
            self.assertNotRegex(code.replace('#fff', ''), r'#[0-9a-fA-F]{6}\b')


if __name__ == '__main__':
    unittest.main()
