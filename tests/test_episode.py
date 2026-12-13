"""Episode stage: checkpoints, HeyGen source, take fixes, film checks, publish."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ENGINE = REPO / 'skills/demofoundry/engine'
sys.path.insert(0, str(ENGINE))

from demofoundry import audit, gate, plan, rendercheck, tts, voicepause  # noqa: E402

ORCHARD_EP = REPO / 'skills/demofoundry/examples/orchard/demofoundry/episodes/01-command-palette'


def run(*args, cwd):
    env = {**os.environ, 'PYTHONPATH': str(ENGINE), 'PYTHONIOENCODING': 'utf-8'}
    return subprocess.run([sys.executable, '-m', 'demofoundry', *map(str, args)], cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8')


def write_tone(path, seconds=1.0, rate=16000, silent=()):
    t = np.arange(int(seconds * rate)) / rate
    x = 0.3 * np.sin(2 * np.pi * 220 * t)
    for a, b in silent:
        x[int(a * rate):int(b * rate)] = 0
    with wave.open(str(path), 'wb') as w:
        w.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        w.writeframes((x * 32767).astype(np.int16).tobytes())


class Studio(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp(prefix='df-ep-'))
        self.addCleanup(shutil.rmtree, self.repo, True)
        self.assertEqual(run('init', '--product', 'Acme', '--no-upstream', cwd=self.repo).returncode, 0)
        self.root = self.repo / 'demofoundry'

    def open(self, *args):
        self.assertEqual(run('new-episode', 'first', *args, cwd=self.repo).returncode, 0)
        return self.root / 'episodes/01-first'

    def fill_script(self, ep):
        text = (ep / 'SCRIPT.md').read_text(encoding='utf-8')
        (ep / 'SCRIPT.md').write_text(plan.PLACEHOLDER.sub('done', text), encoding='utf-8')

    def state(self, ep):
        return json.loads((ep / 'episode.json').read_text(encoding='utf-8'))


class Checkpoints(Studio):
    def test_review_stops_until_approved(self):
        ep = self.open()
        r = run('episode', ep, 'stage', 'voice', cwd=self.repo)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('script', r.stderr)
        self.assertEqual(self.state(ep)['stage'], 'script')
        self.fill_script(ep)
        run('episode', ep, 'approve', 'script', cwd=self.repo)
        self.assertEqual(run('episode', ep, 'stage', 'voice', cwd=self.repo).returncode, 0)

    def test_auto_runs_to_review_but_not_publish(self):
        ep = self.open('--mode', 'auto')
        self.assertIn('placeholders', run('episode', ep, 'stage', 'visuals', cwd=self.repo).stderr)
        self.fill_script(ep)
        self.assertEqual(run('episode', ep, 'stage', 'visuals', cwd=self.repo).returncode, 0)
        refused = run('episode', ep, 'stage', 'review', cwd=self.repo)
        self.assertIn('no audit', refused.stderr)
        state = self.state(ep)
        state['audit'] = {'passed': True, 'digest': audit.digest(ep), 'summary': 'clean'}
        (ep / 'episode.json').write_text(json.dumps(state), encoding='utf-8')
        self.assertEqual(run('episode', ep, 'stage', 'review', cwd=self.repo).returncode, 0)
        self.assertNotEqual(run('episode', ep, 'stage', 'publish', cwd=self.repo).returncode, 0)

    def test_look_only_while_kit_has_no_series(self):
        self.assertEqual(self.state(self.open())['checkpoints']['look'], 'pending')
        (self.root / 'kit/series.py').write_text('')
        run('new-episode', 'second', cwd=self.repo)
        self.assertEqual(self.state(self.root / 'episodes/02-second')['checkpoints']['look'], 'not_needed')

    def test_failure_is_recorded_and_cleared(self):
        ep = self.open('--mode', 'auto')
        self.fill_script(ep)
        run('episode', ep, 'fail', 'qc failed: panel', cwd=self.repo)
        self.assertEqual(self.state(ep)['failure'], 'qc failed: panel')
        run('episode', ep, 'stage', 'kit', cwd=self.repo)
        self.assertIsNone(self.state(ep)['failure'])

    def test_blocked_lists_every_pending_gate(self):
        state = {'mode': 'review', 'checkpoints': {'script': 'approved', 'voice': 'pending', 'look': 'not_needed', 'acceptance': 'pending'}}
        self.assertEqual(gate.blocked(state, 'publish'), ['voice', 'acceptance'])


class Planning(Studio):
    CUES = """

## Cues

- `sec2` `Edit` → click Edit
- `sec3` `Control` -> keycap appears
"""

    def test_reads_cues_from_script(self):
        ep = self.open()
        (ep / 'SCRIPT.md').write_text((ep / 'SCRIPT.md').read_text(encoding='utf-8').split('## Cues')[0] + self.CUES, encoding='utf-8')
        self.assertEqual(plan.cues(ep), [('sec2', 'Edit', 'click Edit'), ('sec3', 'Control', 'keycap appears')])

    def test_placeholders_block_script_approval_only(self):
        ep = self.open()
        self.assertIn('<one line', run('episode', ep, 'approve', 'script', cwd=self.repo).stderr)
        self.fill_script(ep)
        self.assertEqual(run('episode', ep, 'approve', 'script', cwd=self.repo).returncode, 0)
        self.assertEqual(list(self.state(ep)['checkpoints']), ['script', 'voice', 'look', 'acceptance'])


class Publish(Studio):
    def film(self, ep):
        (ep / 'renders').mkdir()
        film = ep / 'renders/first.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=320x180:r=30:d=4', '-f', 'lavfi', '-i', 'sine=f=220:d=4',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', str(film)], check=True)
        shutil.copytree(ORCHARD_EP / 'voice/final', ep / 'voice/final')
        return film

    def test_needs_acceptance(self):
        ep = self.open()
        self.film(ep)
        self.assertIn('acceptance', run('publish', ep, cwd=self.repo).stderr)

    def test_assembles_folder_and_lists_gaps(self):
        ep = self.open()
        self.film(ep)
        run('episode', ep, 'approve', 'acceptance', cwd=self.repo)
        (ep / 'publish').mkdir()
        (ep / 'publish/publish.json').write_text(json.dumps({'clip': {'start': 0, 'end': 2}, 'gif': {'start': 0, 'end': 1}}))
        r = run('publish', ep, cwd=self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('cover missing', r.stdout)
        m = json.loads((ep / 'publish/manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(m['files']['01-first.mp4']['w'], 320)
        self.assertGreater(m['files']['01-first.srt']['cues'], 0)
        self.assertEqual(m['voice']['source'], 'kokoro')
        self.assertTrue((ep / 'publish/01-first-clip.gif').is_file())


class Cover(Studio):
    def test_refuses_without_product_template(self):
        ep = self.open()
        r = run('cover', ep, cwd=self.repo)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('design one', r.stderr)

    def test_escapes_and_requires_values(self):
        from demofoundry import cover
        self.assertEqual(cover.fill('<b>{{TITLE}}</b>', {'title': 'a<b'}), '<b>a&lt;b</b>')
        with self.assertRaises(SystemExit):
            cover.fill('{{TITLE}}', {})


class HeyGen(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='df-hg-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.script = self.root / '.agents/skills/media-use/audio/scripts/heygen-tts.mjs'
        self.script.parent.mkdir(parents=True)
        self.spec = self.root / 'demofoundry/episodes/01-x/voice/voice.json'
        self.spec.parent.mkdir(parents=True)
        self.script.write_text('')

    def stub(self, body):
        self.script.write_text(body)

    def test_finds_upstream_script(self):
        self.assertEqual(tts.HeyGen.find_script(self.spec), self.script.resolve())

    def test_missing_script_points_to_init(self):
        self.script.unlink()
        with self.assertRaisesRegex(ValueError, 'demofoundry init'):
            tts.HeyGen.find_script(self.spec)

    def test_passes_args_and_reads_words(self):
        self.stub("""import {writeFileSync} from 'node:fs';
const a = process.argv.slice(2), w = a[a.indexOf('--words') + 1];
writeFileSync(a[a.indexOf('-o') + 1], 'x');
writeFileSync(w, JSON.stringify({proxy: process.env.NODE_USE_ENV_PROXY, speed: a[a.indexOf('--speed') + 1], voice: a[a.indexOf('--voice') + 1],
  words: [{text: 'Hi', start: 0, end: .2}]}));""")
        p = tts.HeyGen({'spec_path': str(self.spec)})
        out = self.root / 'para-A.wav'
        words = p.synthesize('Hi', out, {'voice_id': 'v1', 'speed': 0.98, 'para_speed': {'A': 0.9}}, 'A')
        self.assertEqual(words[0]['text'], 'Hi')
        self.assertFalse(out.with_suffix('.heygen-words.json').exists())

    def test_speed_and_proxy_reach_script(self):
        log = self.root / 'seen.json'
        self.stub(f"""import {{writeFileSync}} from 'node:fs';
const a = process.argv.slice(2);
writeFileSync({json.dumps(str(log))}, JSON.stringify({{a, proxy: process.env.NODE_USE_ENV_PROXY}}));
writeFileSync(a[a.indexOf('--words') + 1], '[]');""")
        tts.HeyGen({'spec_path': str(self.spec)}).synthesize('Hi', self.root / 'o.wav', {'para_speed': {'A': 0.9}, 'speed': 1.0}, 'A')
        seen = json.loads(log.read_text())
        self.assertEqual(seen['proxy'], '1')
        self.assertEqual(seen['a'][seen['a'].index('--speed') + 1], '0.9')
        self.assertNotIn('--voice', seen['a'])

    def test_plan_refusal_names_the_choice(self):
        self.assertIn('paid HyperFrames plan', tts.HeyGen.explain('✗ heygen-tts: This needs a HyperFrames plan. Run billing'))

    def test_allowance_error_says_not_to_switch_accounts(self):
        self.stub("console.error('HTTP 402 insufficient_credit'); process.exit(1);")
        with self.assertRaisesRegex(ValueError, 'Do not switch free accounts'):
            tts.HeyGen({'spec_path': str(self.spec)}).synthesize('Hi', self.root / 'o.wav', {}, 'A')


class Takes(Studio):
    def test_failed_first_paragraph_leaves_the_take_free(self):
        ep = self.open()
        spec = ep / 'voice/voice.json'
        cfg = json.loads(spec.read_text(encoding='utf-8'))
        cfg['engine'], cfg['paragraphs'] = 'heygen', {'a': 'Hello there.'}
        cfg['clips'] = [{'clip': 'a', 'para': 'a', 'text': 'Hello there.', 'gap_before': 0, 'gap_reason': 'start'}]
        spec.write_text(json.dumps(cfg), encoding='utf-8')

        class Refused:
            def __init__(self, config): pass
            def synthesize(self, *a): raise ValueError('refused')
        real = tts.PROVIDERS['heygen']
        tts.PROVIDERS['heygen'] = Refused
        self.addCleanup(tts.PROVIDERS.__setitem__, 'heygen', real)
        with self.assertRaises(ValueError):
            tts.generate(str(spec), 't01')
        self.assertFalse((ep / 'voice/_takes/t01').exists())


class VoicePause(unittest.TestCase):
    def setUp(self):
        self.td = Path(tempfile.mkdtemp(prefix='df-vp-'))
        self.addCleanup(shutil.rmtree, self.td, True)
        (self.td / 'raw').mkdir()
        write_tone(self.td / 'raw/para-A.wav', silent=[(0.4, 0.6)])
        (self.td / 'raw/para-A.words.json').write_text(json.dumps([{'text': 'a', 'start': .1, 'end': .3}, {'text': 'b', 'start': .7, 'end': .9}]))

    def words(self):
        return json.loads((self.td / 'raw/para-A.words.json').read_text())

    def test_gap_shifts_later_words_and_keeps_original(self):
        voicepause.gap(str(self.td), 'A', [(0.5, 0.2)])
        self.assertAlmostEqual(self.words()[1]['start'], 0.9)
        self.assertEqual(self.words()[0]['start'], 0.1)
        self.assertTrue((self.td / 'raw-orig/para-A.wav').is_file())

    def test_gap_refuses_inside_a_word(self):
        with self.assertRaises(SystemExit):
            voicepause.gap(str(self.td), 'A', [(0.2, 0.2)])


class RenderCheck(unittest.TestCase):
    def test_finds_cut_and_missing_clips(self):
        d = Path(tempfile.mkdtemp(prefix='df-rc-'))
        self.addCleanup(shutil.rmtree, d, True)
        for name in ('whole', 'cut', 'gone'):
            write_tone(d / f'{name}.wav')
        write_tone(d / 'film.wav', seconds=3, silent=[(1.4, 2.0), (2.0, 3.0)])
        layout_ = {'clips': [{'clip': 'whole', 'start': 0, 'dur': 1}, {'clip': 'cut', 'start': 1, 'dur': 1}, {'clip': 'gone', 'start': 2, 'dur': 1}]}
        bad = rendercheck.compare(str(d / 'film.wav'), layout_, str(d))
        self.assertEqual([b.split(':')[0] for b in bad], ['cut', 'gone'])
        self.assertIn('cut short', bad[0])
        self.assertIn('silent', bad[1])

    def test_loudness_out_of_range_fails_and_names_the_fix(self):
        self.assertIsNone(rendercheck.level_problem(-16.4))
        self.assertIn('+9.0 dB', rendercheck.level_problem(-25.0))
        self.assertIn('no sound', rendercheck.level_problem(None))
        ep = Path(tempfile.mkdtemp(prefix='df-rc-'))
        self.addCleanup(shutil.rmtree, ep, True)
        (ep / 'renders').mkdir()
        (ep / 'voice/final/clips').mkdir(parents=True)
        (ep / 'voice/final/layout.json').write_text(json.dumps({'clips': []}))
        for gain, code in ((0, 1), (5, 0)):                   # ffmpeg's sine reads -21 LUFS
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'sine=f=1000:d=4,volume={gain}dB', str(ep / 'renders/film.mp4')], check=True)
            r = run('render-check', ep, cwd=ep)
            self.assertEqual(r.returncode, code, r.stdout + r.stderr)


if __name__ == '__main__':
    unittest.main()
