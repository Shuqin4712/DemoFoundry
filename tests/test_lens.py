"""lens: projection, computed framing and the camera rig; Orchard episodes regenerate byte for byte."""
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

from demofoundry import glide, hf, lens  # noqa: E402


class Projection(unittest.TestCase):
    def test_flat_shot_is_a_plain_zoom(self):
        s = lens.Shot(100, 50, 2.0)
        self.assertEqual(lens.project((100, 50), s), (960, 540))
        x, y = lens.project((110, 50), s)
        self.assertAlmostEqual(x, 980); self.assertAlmostEqual(y, 540)

    def test_depth_toward_the_viewer_looks_bigger(self):
        s = lens.Shot(0, 0, 1.0)
        near = lens.project_box((0, 0, 100, 100), s, z=200)
        far = lens.project_box((0, 0, 100, 100), s, z=-200)
        self.assertGreater(near[2], 100); self.assertLess(far[2], 100)


class Framing(unittest.TestCase):
    rules = lens.Frame()

    def assert_inside(self, b, area, tol=0.5):
        x, y, w, h = area
        self.assertGreaterEqual(b[0], x - tol); self.assertGreaterEqual(b[1], y - tol)
        self.assertLessEqual(b[0] + b[2], x + w + tol); self.assertLessEqual(b[1] + b[3], y + h + tol)

    def test_flat_subject_is_centred_and_fills(self):
        box = (300, 200, 800, 400)
        s = lens.frame(box, self.rules, anchor='centre')
        b = lens.project_box(box, s)
        self.assert_inside(b, self.rules.safe_rect)
        sx, sy, sw, sh = self.rules.safe_rect
        self.assertAlmostEqual(b[0] + b[2] / 2, sx + sw / 2, delta=0.5)
        self.assertAlmostEqual(b[1] + b[3] / 2, sy + sh / 2, delta=0.5)
        self.assertAlmostEqual(max(b[2] / sw, b[3] / sh), self.rules.fill, delta=0.01)

    def test_tilted_subject_stays_inside_its_area(self):
        box, area = (0, 0, 1440, 900), (160, 330, 1600, 760)
        s = lens.frame(box, self.rules, rx=35, ry=-12, within=area, fill=1.0)
        self.assert_inside(lens.project_box(box, s), area)

    def test_text_too_small_raises(self):
        with self.assertRaises(ValueError):
            lens.frame((0, 0, 4000, 900), self.rules, text=12)

    def test_layers_count_towards_the_fit(self):
        box = (0, 0, 600, 400)
        flat = lens.frame(box, self.rules)
        lifted = lens.frame(box, self.rules, layers=[(box, 0), (box, 300)])
        self.assertLess(lifted.s, flat.s)


class RigRules(unittest.TestCase):
    def setUp(self):
        self.tl = hf.Timeline()
        self.rig = lens.Rig(self.tl, lens.Shot(0, 0, 1.0))

    def test_no_screen_lookup_while_moving(self):
        self.rig.move(1.0, 1.0, lens.Shot(100, 0, 2.0))
        self.rig.scr(0, 0, 0.5); self.rig.scr(0, 0, 2.5)
        with self.assertRaises(ValueError):
            self.rig.scr(0, 0, 1.5)

    def test_moves_cannot_overlap(self):
        self.rig.move(1.0, 1.0, lens.Shot(100, 0, 2.0))
        with self.assertRaises(ValueError):
            self.rig.move(1.5, 1.0, lens.Shot(0, 0, 1.0))

    def test_no_negative_zero_on_the_page(self):
        # the sign of a rounding residue differs between platforms; the generated files must not
        self.assertEqual([str(glide.num(v)) for v in (-0.0, -1e-9, 0.0, 0, -0.0015)], ['0.0', '0.0', '0.0', '0', '-0.002'])
        self.rig.start = lens.Shot(0.0, 1e-9, 1.0)
        self.rig.glide(0.0, lens.Shot(400.0, 300.0, 1.5))
        self.assertNotRegex('\n'.join(self.tl.T), r'-0\.0\b')

    def test_drift_pushes_in_on_the_same_shot(self):
        self.rig.move(0.0, 1.0, lens.Shot(10, 20, 1.5))
        d = self.rig.drift(1.0, 3.0, k=1.04)
        self.assertEqual((d.fx, d.fy), (10, 20)); self.assertAlmostEqual(d.s, 1.56)


class OrchardRegression(unittest.TestCase):
    """Regenerate each Orchard episode in a copy and compare with what is committed."""

    def test_episodes_regenerate_unchanged(self):
        src = os.path.join(ROOT, 'skills', 'demofoundry', 'examples', 'orchard')
        if not os.path.isdir(src):
            self.skipTest('no Orchard example')
        tmp = tempfile.mkdtemp(prefix='df-orchard-')
        self.addCleanup(shutil.rmtree, tmp, True)
        dst = os.path.join(tmp, 'orchard')
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns('renders', '_build', '.hyperframes', '_takes', 'assets'))
        eps = os.path.join(dst, 'demofoundry', 'episodes')
        env = {**os.environ, 'PYTHONPATH': ENGINE, 'PYTHONIOENCODING': 'utf-8'}
        for ep in sorted(os.listdir(eps)):
            r = subprocess.run([sys.executable, '-m', 'demofoundry', 'gen', os.path.join(eps, ep)], env=env,
                               capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(r.returncode, 0, r.stderr)
            for rel in ('index.html', 'compositions/frames/01-story.html'):
                with open(os.path.join(eps, ep, rel), 'rb') as a, \
                        open(os.path.join(src, 'demofoundry', 'episodes', ep, rel), 'rb') as b:
                    self.assertEqual(a.read(), b.read(), f'{ep}/{rel} changed: regenerate and review it')


if __name__ == '__main__':
    unittest.main()
