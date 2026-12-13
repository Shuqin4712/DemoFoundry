"""Finish helpers and the film-against-product comparison list."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'skills', 'demofoundry', 'engine'))

from demofoundry import compare, polish  # noqa: E402


class Polish(unittest.TestCase):
    def test_shadow_has_two_layers_and_deepens_with_height(self):
        low, high = polish.soft_shadow(4), polish.soft_shadow(48)
        self.assertEqual(low.count('rgba('), 2)
        ambient = lambda s: float(s.rsplit(',', 1)[1].rstrip(')'))
        self.assertGreater(ambient(high), ambient(low))

    def test_eases_are_gsap_names(self):
        self.assertTrue(all('.' in v for v in polish.EASE.values()))


class Compare(unittest.TestCase):
    def test_init_lists_cue_moments_and_keeps_filled_refs(self):
        ep = Path(tempfile.mkdtemp(prefix='df-cmp-'))
        self.addCleanup(shutil.rmtree, ep, True)
        (ep / '_build').mkdir()
        (ep / '_build/cues.json').write_text(json.dumps([{'t': 2.0, 'what': 'palette opens'}, {'t': 5.0, 'what': 'card lands'}]))
        compare.init(ep)
        rows = json.loads((ep / 'compare.json').read_text())
        self.assertEqual([r['t'] for r in rows], [2.5, 5.5])
        rows[0]['ref'] = 'shot.png'
        (ep / 'compare.json').write_text(json.dumps(rows))
        compare.init(ep)
        self.assertEqual(json.loads((ep / 'compare.json').read_text())[0]['ref'], 'shot.png')


if __name__ == '__main__':
    unittest.main()


class Recipes(unittest.TestCase):
    def setUp(self):
        from demofoundry import hf, recipes
        self.hf, self.r = hf, recipes

    def test_accelerating_gaps_shrink_to_the_last(self):
        t = self.r.accelerating(6, 1.0, first=0.2, last=0.04)
        gaps = [round(b - a, 3) for a, b in zip(t, t[1:])]
        self.assertEqual(t[0], 1.0)
        self.assertTrue(all(a > b for a, b in zip(gaps, gaps[1:])))
        self.assertAlmostEqual(gaps[-1], 0.04, places=2)

    def test_move_card_lands_after_the_flight_and_seats_with_a_press(self):
        tl = self.hf.Timeline()
        touch, end = self.r.move_card(tl, '#L', '#C', 1.0, 1.5, 300, 0, seam='s')
        self.assertEqual(touch, 2.3)
        js = '\n'.join(tl.T)
        self.assertIn('x: "+=300"', js)
        self.assertIn(f'scale: {self.r.PRESS}', js)
        self.assertIn('#s', js)
        self.assertGreater(end, touch)


class Timing(unittest.TestCase):
    def test_exit_is_shorter_and_next_starts_inside(self):
        self.assertTrue(0.5 * 0.5 <= polish.exit_duration(0.5) <= 0.6 * 0.5)
        self.assertEqual(polish.overlap(1.0, 0.5), 1.2)
        self.assertEqual(polish.stagger(3, 2.0, 0.1), [2.0, 2.1, 2.2])
        self.assertEqual(set(polish.ROLE), {'enter', 'move', 'exit'})

    def test_default_reading_floor_is_upstreams(self):
        from demofoundry import lens
        self.assertEqual(lens.Frame().min_text, 28)


class LookFacts(unittest.TestCase):
    def test_faint_light_and_grainless_gradient_are_flagged(self):
        from demofoundry import light, look
        world = lambda *lights: light.World(lift='#1a1a1e', base='#0a0a0c', lights=list(lights))
        self.assertEqual(light.lint(world((28, 16, 1000, '255,255,255', .07))), [])
        found = light.lint(world((50, 50, 900, '91,91,214', .07)))
        self.assertEqual(len(found), 1)
        self.assertIn('levels', found[0])
        with contextlib.redirect_stderr(io.StringIO()) as err:
            look.css(look.Look(ink='#fff', font='Inter', key=('#fff', '#eee', '#111'), grain=0))
        self.assertIn('bands', err.getvalue())


class Facts(unittest.TestCase):
    def test_pale_ground_tint_is_measured_by_size_not_sign(self):
        from demofoundry import light
        self.assertEqual(light.lint(light.World(lift='#ececf4', base='#f6f6f9', lights=[(30, 30, 900, '91,91,214', .2)])), [])

    def test_still_span_with_a_cue_inside_is_explained(self):
        from demofoundry import audit
        why = audit.explain((4.0, 6.0), {'holds': []}, [{'t': 5.0, 'word': 'save', 'what': 'switch on'}])
        self.assertIn('save', why)
        self.assertIsNone(audit.explain((8.0, 9.0), {'holds': []}, [{'t': 5.0, 'word': 'save', 'what': 'x'}]))
