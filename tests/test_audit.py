"""Picture audits: the measures, the auto gate and, with DF_HF_CHECK=1, a real run on Jot."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / 'skills/demofoundry/engine'
sys.path.insert(0, str(ENGINE))

from demofoundry import audit, cues, gate  # noqa: E402

FIXTURE = HERE / 'fixtures/jot'
EPISODE = 'demofoundry/episodes/01-quick-note'


def run(*args):
    env = {**os.environ, 'PYTHONPATH': str(ENGINE), 'PYTHONIOENCODING': 'utf-8'}
    return subprocess.run([sys.executable, '-m', 'demofoundry', *map(str, args)], env=env, capture_output=True, text=True, encoding='utf-8')


class Measures(unittest.TestCase):
    def test_changed_pct_counts_pixels_over_the_delta(self):
        a = np.zeros((2, 10, 10), np.uint8)
        a[1, 0, :5] = 11     # half a row of 10% of the picture
        a[1, 1, :] = 10      # at the delta: not a change
        self.assertEqual(audit.changed_pct(a), [0.0, 5.0])

    def test_holds_keep_only_long_spans(self):
        times = [.5 * i for i in range(1, 11)]
        scores = [0, 0, 5, 0, 0, 0, 0, 5, 0, 0]
        self.assertEqual(audit.holds(times, scores, .5, 1.5), [(1.5, 4.0)])

    def test_hold_running_to_the_end_is_kept(self):
        self.assertEqual(audit.holds([.5, 1, 1.5, 2, 2.5], [5, 0, 0, 0, 0], .5, 1.5), [(.5, 2.5)])

    def test_reason_allows_a_listed_hold(self):
        self.assertEqual(audit.reason_for((1, 3), [[.9, 3.1, 'result to read']]), 'result to read')
        self.assertIsNone(audit.reason_for((1, 4), [[.9, 3.1, 'result to read']]))

    def test_gaps_only_count_while_narration_plays(self):
        clips = [{'start': 1, 'dur': 3}]
        self.assertEqual(audit.gaps([[0, 1.5]], clips, 1), [(1.55, 4.0)])
        self.assertEqual(audit.gaps([[0, 4]], clips, 1), [])
        self.assertEqual(audit.gaps([], [{'start': 1, 'dur': .5}], 1), [])

    def test_spans_merge_neighbouring_samples_only(self):
        hits = [{'t': t, 'a': 'x', 'b': 'y', 'area': 10 + t} for t in (1, 1.5, 3)]
        got = audit.spans(hits, .5)
        self.assertEqual([(s['t0'], s['t1']) for s in got], [(1, 1.5), (3, 3)])
        self.assertEqual(got[0]['max'], 11.5)


    def test_small_subjects_are_found(self):
        samples = [{'t': 1, 'ids': ['a'], 'size': .5}, {'t': 1.5, 'ids': ['a'], 'size': .2}]
        self.assertEqual([h['t'] for h in audit.small(samples, .3)], [1.5])
        more = [{'t': 1, 'ids': ['a'], 'size': .2}, {'t': 1.5, 'ids': ['a'], 'size': .1}, {'t': 3, 'ids': ['a'], 'size': .2}]
        self.assertEqual([(s['t0'], s['t1'], s['smallest']) for s in audit.small_spans(more, .5)], [(1, 1.5, .1), (3, 3, .2)])

    def test_cues_need_an_event_near_their_word(self):
        wanted = [('sec1', 'Edit', 'click'), ('sec2', 'Run', 'result'), ('sec3', 'blue', 'type')]
        events = [{'clip': 'sec1', 'word': 'Edit', 'word_t': 3.0, 't': 3.1},
                  {'clip': 'sec2', 'word': 'Run.', 'word_t': 8.0, 't': 9.6}]
        missing = audit.missing_cues(wanted, events)
        self.assertEqual(len(missing), 2)
        self.assertIn('too far', missing[0])


class Flash(unittest.TestCase):
    def frames(self, gone):
        before = np.zeros((270, 480), np.uint8)
        before[50:100, 100:200] = 200
        after = before.copy()
        if gone:
            after[50:100, 100:200] = 0
        return before, after

    def test_an_element_that_leaves_the_screen_is_a_flash(self):
        box = [400, 200, 800, 400]                   # the same place on a 1920 x 1080 canvas
        self.assertTrue(audit.blinks(*self.frames(True), box, (1920, 1080)))

    def test_nothing_changes_under_a_cover(self):
        self.assertFalse(audit.blinks(*self.frames(False), [400, 200, 800, 400], (1920, 1080)))


class Timeline(unittest.TestCase):
    def test_events_write_cues(self):
        tmp = Path(tempfile.mkdtemp(prefix='df-cues-'))
        self.addCleanup(shutil.rmtree, tmp, True)
        shutil.copytree(FIXTURE / EPISODE / 'voice', tmp / 'voice')
        W = cues.Cues(str(tmp), 'voice/final')
        t = W.event('sec1', 'Click', 'cursor clicks New note', lead=-0.05)
        self.assertAlmostEqual(t, W('sec1', 'Click') - 0.05, places=3)
        W.write_timeline(str(tmp))
        self.assertEqual(json.loads((tmp / '_build/cues.json').read_text())[0]['word'], 'Click')


class Gate(unittest.TestCase):
    def setUp(self):
        self.ep = Path(tempfile.mkdtemp(prefix='df-audit-'))
        self.addCleanup(shutil.rmtree, self.ep, True)
        (self.ep / 'index.html').write_text('one')

    def state(self, mode='auto', **kw):
        return {'mode': mode, **kw}

    def test_review_mode_is_not_gated(self):
        self.assertIsNone(gate.audit_problem(self.ep, self.state('review')))

    def test_auto_needs_a_pass_on_current_files(self):
        self.assertIn('no audit', gate.audit_problem(self.ep, self.state()))
        fresh = {'passed': True, 'digest': audit.digest(self.ep), 'summary': 'clean'}
        self.assertIsNone(gate.audit_problem(self.ep, self.state(audit=fresh)))
        self.assertIn('2 still', gate.audit_problem(self.ep, self.state(audit={**fresh, 'passed': False, 'summary': '2 still'})))
        (self.ep / 'index.html').write_text('two')
        self.assertIn('changed', gate.audit_problem(self.ep, self.state(audit=fresh)))

    def test_failure_is_recorded_and_a_pass_clears_it(self):
        (self.ep / 'episode.json').write_text(json.dumps({'mode': 'auto', 'failure': None}))
        read = lambda: json.loads((self.ep / 'episode.json').read_text())
        audit.record(self.ep, False, '1 gaps')
        self.assertEqual(read()['failure'], 'audit failed: 1 gaps')
        audit.record(self.ep, True, 'clean')
        self.assertIsNone(read()['failure'])

    def test_empty_categories_are_refused(self):
        tpl = HERE.parent / 'skills/demofoundry/templates/episode/audit-rules.json'
        shutil.copy(tpl, self.ep)
        (self.ep / 'index.html').write_text('<script src="gsap.js"></script><div id="root" data-duration="1" data-width="9" data-height="9"></div>')
        r = run('audit', self.ep, '--only', 'overlap')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('no categories', r.stderr)


@unittest.skipUnless(os.environ.get('DF_HF_CHECK') == '1', 'set DF_HF_CHECK=1 to run the browser audit')
class RealRun(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='df-audit-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        subprocess.run([sys.executable, HERE / 'make_fixture_voice.py', '--wav-only'], check=True)
        shutil.copytree(FIXTURE, self.tmp / 'jot')
        self.ep = self.tmp / 'jot' / EPISODE
        (self.ep / 'episode.json').write_text(json.dumps({'mode': 'auto', 'stage': 'visuals', 'failure': None, 'checkpoints': {
            'script': 'pending', 'voice': 'pending', 'look': 'pending', 'acceptance': 'pending'}}))
        self.assertEqual(run('gen', self.ep).returncode, 0)

    def rules(self, **kw):
        base = {'categories': {'panel': ['.jot-editor'], 'node': ['.jot-window']}}
        (self.ep / 'audit-rules.json').write_text(json.dumps({**base, **kw}))

    def test_overlap_finds_a_collision_and_allow_clears_it(self):
        self.rules()
        r = run('audit', self.ep, '--only', 'overlap')
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn('panel:', r.stdout)
        self.rules(allow=[['panel', 'node']])
        self.assertEqual(run('audit', self.ep, '--only', 'overlap').returncode, 0)

    def test_missing_stylesheet_stops_the_probe(self):
        self.rules()
        story = self.ep / 'compositions/frames/01-story.html'
        story.write_text(story.read_text().replace('css/jot.css', 'css/missing.css'))
        r = run('audit', self.ep, '--only', 'overlap')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('missing.css', r.stderr)

    def test_framing_flags_a_subject_below_the_minimum(self):
        # Jot's hand-set camera predates the centring check; this test is about size only.
        centred = {'off_centre': [[0, 19, 'fixture camera set by hand before the centring check']]}
        self.rules(subjects=[[0, 19, ['es-win']]], **centred)
        self.assertEqual(run('audit', self.ep, '--only', 'framing').returncode, 0)
        self.rules(subjects=[[0, 19, ['es-win']]], min_subject=0.95, **centred)
        r = run('audit', self.ep, '--only', 'framing')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('es-win', r.stdout)

    def test_flash_finds_an_entrance_that_already_shows(self):
        self.rules()
        self.assertEqual(run('audit', self.ep, '--only', 'flash').returncode, 0)
        story = self.ep / 'compositions/frames/01-story.html'
        add = 'tl.fromTo("#es-win", {autoAlpha: 0}, {autoAlpha: 1, duration: .5, immediateRender: false}, 8);\n      window.__timelines['
        story.write_text(story.read_text(encoding='utf-8').replace('window.__timelines[', add, 1), encoding='utf-8')
        r = run('audit', self.ep, '--only', 'flash')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('#es-win', r.stdout)

    def test_failed_audit_blocks_review_until_holds_explain_it(self):
        self.rules(allow=[['panel', 'node']])
        self.assertEqual(run('audit', self.ep).returncode, 1)
        self.assertNotEqual(run('episode', self.ep, 'stage', 'review').returncode, 0)
        self.rules(allow=[['panel', 'node']], holds=[[0, 24, 'fixture: too short to fill']])
        r = run('audit', self.ep)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(run('episode', self.ep, 'stage', 'review').returncode, 0)
        (self.ep / 'index.html').write_text((self.ep / 'index.html').read_text() + ' ')
        self.assertEqual(run('episode', self.ep, 'stage', 'visuals').returncode, 0)
        self.assertNotEqual(run('episode', self.ep, 'stage', 'review').returncode, 0)


if __name__ == '__main__':
    unittest.main()


class Centre(unittest.TestCase):
    def test_off_centre_merges_and_ignores_small_offsets(self):
        from demofoundry import audit
        samples = [{'t': 1.0, 'ids': ['a'], 'off': [10, 5]}, {'t': 1.5, 'ids': ['a'], 'off': [0, -80]},
                   {'t': 2.0, 'ids': ['a'], 'off': [0, -90]}, {'t': 4.0, 'ids': ['b'], 'off': [60, 0]}]
        spans = audit.off_centre(samples, 48)
        self.assertEqual([(s[0], s[1], s['subjects'], s['worst']) for s in spans], [(1.5, 2.0, 'a', 90), (4.0, 4.0, 'b', 60)])
