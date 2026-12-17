"""Regression and unit tests for the engine.

  uv run --locked --project skills/demofoundry/engine python -m unittest discover -s tests -v

Regression: both Frisket episodes are regenerated in a temp copy and compared byte for byte with the
committed files. An intended change shows up as a diff: regenerate, review the diff, commit it with the change.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ENGINE = os.path.join(REPO, 'skills', 'demofoundry', 'engine')
sys.path.insert(0, ENGINE)

from demofoundry import cues, fx, hf, lens, stage, voice  # noqa: E402

EPISODES = os.path.join(REPO, 'skills', 'demofoundry', 'examples', 'frisket', 'demofoundry', 'episodes')
GENERATED = ('index.html', 'compositions/frames/01-story.html')


def read_bytes(p):
    with open(p, 'rb') as f:
        return f.read()


class FrisketRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='df-frisket-')
        root = os.path.join(cls.tmp, 'demofoundry')
        shutil.copytree(os.path.dirname(EPISODES), root, ignore=shutil.ignore_patterns('renders', '_build', '.hyperframes', '_takes', 'assets', 'variants'))
        cls.eps = os.path.join(root, 'episodes')
        cls.names = sorted(os.listdir(cls.eps))
        env = {**os.environ, 'PYTHONPATH': ENGINE, 'PYTHONIOENCODING': 'utf-8'}
        cls.runs = {}
        for ep in cls.names:
            for rel in GENERATED:
                os.remove(os.path.join(cls.eps, ep, rel))
            cls.runs[ep] = subprocess.run([sys.executable, '-m', 'demofoundry', 'gen', os.path.join(cls.eps, ep)], env=env,
                                          capture_output=True, text=True, encoding='utf-8')

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_episodes_regenerate_unchanged(self):
        for ep in self.names:
            self.assertEqual(self.runs[ep].returncode, 0, self.runs[ep].stderr)
            for rel in GENERATED:
                with self.subTest(episode=ep, file=rel):
                    got = read_bytes(os.path.join(self.eps, ep, rel))
                    self.assertEqual(got, read_bytes(os.path.join(EPISODES, ep, rel)), f'{ep}/{rel} changed: regenerate and review it')
                    self.assertNotIn(b'\r\n', got)

    def test_no_light_or_grain_warning(self):
        self.assertEqual([r.stderr for r in self.runs.values()], ['', ''])

    def test_kit_assets_synced(self):
        for ep in self.names:
            for rel in ('css/frisket.css', 'css/tokens.css', 'theme/base.css', 'theme/fonts/RobotoFlex.woff2'):
                self.assertTrue(os.path.isfile(os.path.join(self.eps, ep, 'assets', 'kit', rel)), f'{ep}: {rel}')


class Cues(unittest.TestCase):
    words = [{'text': 'Start', 'start': 0.1}, {'text': 'with,', 'start': 0.4}, {'text': 'Character', 'start': 0.9}, {'text': 'with', 'start': 1.5}]

    def test_punctuation_ignored_and_offset(self):
        self.assertAlmostEqual(cues.word_time(self.words, 'with', 10.0), 10.4)

    def test_nth_occurrence(self):
        self.assertAlmostEqual(cues.word_time(self.words, 'with', 10.0, n=2), 11.5)

    def test_missing_word_raises(self):
        with self.assertRaises(KeyError):
            cues.word_time(self.words, 'nope')

    def test_layout(self):
        W = cues.Cues(os.path.join(EPISODES, '01-tune'), 'voice/final')
        self.assertEqual([c['clip'] for c in W.clips()], [f'sec{i}' for i in range(6)])
        self.assertGreater(W('sec0', 'hundreds'), W.start['sec0'])


class Cursor(unittest.TestCase):
    def test_tip_lands_on_the_world_point(self):
        tl = hf.Timeline()
        cur = stage.Cursor(tl, lens.Rig(tl, lens.Shot(100, 100, 2.0)))
        sx, sy = cur.to(0.0, 110, 100, 0.5)
        self.assertEqual((sx, sy), (980, 540))
        self.assertIn(f'x: {980 - cur.tipx}', tl.T[-1])

    def test_parks_below_any_canvas(self):
        tl = hf.Timeline()
        cur = stage.Cursor(tl, lens.Rig(tl, lens.Shot(0, 0, 1.0), lens.Frame(canvas=(1080, 1920))))
        cur.init_state()
        self.assertEqual((cur.park_x, cur.below, cur.off), (480, 2020, (1240, 2040)))
        self.assertIn('{x: 480, y: 2020, autoAlpha: 0}', tl.INIT[-1])       # whole numbers print without decimals


class Effects(unittest.TestCase):
    def test_typing_markup(self):
        self.assertEqual(fx.typing_html('a b', 'p').count('class="p-ch"'), 3)


class Voice(unittest.TestCase):
    def test_tokens_split_dashes(self):
        self.assertEqual(voice.tokens('Type a title — it saves.'), ['type', 'a', 'title', 'it', 'saves'])

    def test_verify(self):
        words = [{'text': t} for t in ['Type', 'a', 'title', '—', 'it', 'saves.']]
        self.assertTrue(voice.verify('p', 'Type a title — it saves.', words))

    def test_align_aliases(self):
        heard = [{'text': 'Open', 'start': 0, 'end': .3}, {'text': 'Jaht', 'start': .3, 'end': .6}]
        _, notes = voice.align('p', 'Open Jot', heard, aliases={'jaht': 'jot'})
        self.assertEqual(notes, [])


class Fingerprint(unittest.TestCase):
    def test_refuses_to_overwrite_real_file(self):
        from demofoundry import fingerprint
        d = tempfile.mkdtemp()
        try:
            src, out = os.path.join(d, 'a.html'), os.path.join(d, 'b.html')
            for p in (src, out):
                with open(p, 'w', encoding='utf-8') as f:
                    f.write('<div data-composition-id="x"></div>')
            with self.assertRaises(SystemExit):
                fingerprint.main([src, out])
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
