"""Subcommands that set up and track a studio. No network: upstream install is skipped."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(os.path.dirname(HERE), 'skills', 'demofoundry', 'engine')
sys.path.insert(0, ENGINE)

from demofoundry import doctor, init  # noqa: E402


def run(*args, cwd):
    env = {**os.environ, 'PYTHONPATH': ENGINE, 'PYTHONIOENCODING': 'utf-8'}
    return subprocess.run([sys.executable, '-m', 'demofoundry', *args], cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8')


class Studio(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix='df-cli-')
        self.addCleanup(shutil.rmtree, self.repo, True)
        r = run('init', '--product', 'Acme "Notes"', '--no-upstream', cwd=self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.root = os.path.join(self.repo, 'demofoundry')

    def load(self, *parts):
        with open(os.path.join(self.root, *parts), encoding='utf-8') as f:
            return json.load(f)

    def test_config_filled_and_valid(self):
        self.assertEqual(self.load('demofoundry.json')['product'], 'Acme "Notes"')
        self.assertEqual(self.load('kit', 'kit.json')['prefix'], 'acmenotes')

    def test_git_files_written(self):
        with open(os.path.join(self.root, '.gitignore'), encoding='utf-8') as f:
            self.assertIn('episodes/*/assets/kit/', f.read())
        with open(os.path.join(self.root, '.gitattributes'), encoding='utf-8') as f:
            self.assertIn('* text=auto eol=lf', f.read())
        self.assertFalse(os.path.exists(os.path.join(self.root, '_gitignore')))

    def test_refuses_existing_studio(self):
        r = run('init', '--product', 'Acme', '--no-upstream', cwd=self.repo)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('already set up', r.stderr)

    def test_voice_setup_names_the_missing_runtime_before_downloading(self):
        from unittest import mock
        from demofoundry import tts
        with mock.patch.dict(sys.modules, {'faster_whisper': None}), self.assertRaisesRegex(ValueError, '--extra local demofoundry tts setup'):
            tts.setup()

    def test_fills_an_empty_folder_but_not_a_used_one(self):
        shutil.rmtree(self.root)
        os.mkdir(self.root)
        Path(self.root, '.DS_Store').write_bytes(b'')
        self.assertEqual(run('init', '--product', 'Acme', '--no-upstream', cwd=self.repo).returncode, 0)
        os.remove(os.path.join(self.root, 'demofoundry.json'))
        r = run('init', '--product', 'Acme', '--no-upstream', cwd=self.repo)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('not empty', r.stderr)

    def test_episodes_number_up(self):
        self.assertEqual(run('new-episode', 'first-steps', cwd=self.repo).returncode, 0)
        self.assertEqual(run('new-episode', 'sharing', '--mode', 'auto', cwd=self.root).returncode, 0)
        self.assertEqual(self.load('episodes', '02-sharing', 'episode.json')['mode'], 'auto')
        self.assertEqual(self.load('episodes', '01-first-steps', 'meta.json')['id'], 'acmenotes-01-first-steps')

    def test_rejects_bad_slug(self):
        self.assertNotEqual(run('new-episode', 'Bad Slug', cwd=self.repo).returncode, 0)

    def test_new_episode_carries_the_series_voice(self):
        run('new-episode', 'first-steps', cwd=self.root)
        first = os.path.join(self.root, 'episodes', '01-first-steps', 'voice', 'voice.json')
        with open(first, encoding='utf-8') as f:
            v = json.load(f)
        v.update(voice_id='af_bella', speed=1.1, aliases={'acme': 'Acme'}, paragraphs={'p0': 'Hello.'})
        with open(first, 'w', encoding='utf-8') as f:
            json.dump(v, f)
        r = run('new-episode', 'sharing', cwd=self.root)
        self.assertIn('series voice from 01-first-steps', r.stdout)
        second = self.load('episodes', '02-sharing', 'voice', 'voice.json')
        self.assertEqual((second['voice_id'], second['speed'], second['aliases']), ('af_bella', 1.1, {'acme': 'Acme'}))
        self.assertEqual(second['paragraphs'], {})

    def test_status(self):
        run('new-episode', 'first-steps', cwd=self.repo)
        s = json.loads(run('status', '--json', cwd=self.repo).stdout)
        self.assertEqual(s['episodes'][0]['stage'], 'script')
        self.assertFalse(s['episodes'][0]['generator'])
        self.assertFalse(s['understood'])
        self.assertIn('no kit/PRODUCT.md', run('status', cwd=self.repo).stdout)
        with open(os.path.join(self.root, 'kit', 'PRODUCT.md'), 'w', encoding='utf-8') as f:
            f.write('# Acme Notes\n')
        self.assertTrue(json.loads(run('status', '--json', cwd=self.repo).stdout)['understood'])

    def test_render_plan_keeps_scratch_in_episode(self):
        run('new-episode', 'first-steps', cwd=self.repo)
        ep = os.path.join(self.root, 'episodes', '01-first-steps')
        plan = json.loads(run('render', ep, '--dry-run', '--quality', 'draft', cwd=self.repo).stdout)
        args = plan['args']
        self.assertEqual(args[args.index('--fps') + 1], '60')
        self.assertEqual(args[-2:], ['--quality', 'draft'])
        self.assertTrue(plan['env']['TMPDIR'].startswith(os.path.realpath(ep)))

    def test_render_respects_fps_flag(self):
        run('new-episode', 'first-steps', cwd=self.repo)
        ep = os.path.join(self.root, 'episodes', '01-first-steps')
        args = json.loads(run('render', ep, '--dry-run', '--fps', '30', cwd=self.repo).stdout)['args']
        self.assertEqual(args.count('--fps'), 1)


class Prefix(unittest.TestCase):
    def test_from_product(self):
        self.assertEqual(init.prefix_from('Acme Notes!'), 'acmenotes')
        self.assertEqual(init.prefix_from('3D Studio'), 'p3dstudio')

    def test_no_letters_or_digits(self):
        with self.assertRaises(SystemExit):
            init.prefix_from('笔记')


class Doctor(unittest.TestCase):
    def signed(self, text):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        if text is not None:
            with open(os.path.join(d, 'credentials'), 'w', encoding='utf-8') as f:
                f.write(text)
        keys = ('HEYGEN_API_KEY', 'HYPERFRAMES_API_KEY', 'HEYGEN_ACCESS_TOKEN')
        saved = {k: os.environ.pop(k, None) for k in keys}
        os.environ['HYPERFRAMES_CONFIG_DIR'] = d
        self.addCleanup(lambda: (os.environ.pop('HYPERFRAMES_CONFIG_DIR', None), os.environ.update({k: v for k, v in saved.items() if v})))
        return d

    def test_reports_presence_only(self):
        d = self.signed(json.dumps({'oauth': {'access_token': 'secret-value', 'expires_at': '2999-01-01T00:00:00Z'}}))
        self.assertEqual(doctor.heygen(), (True, 'signed in'))
        self.assertNotIn('secret-value', json.dumps(doctor.collect(d)))

    def test_missing_expired_and_broken_are_not_signed_in(self):
        self.signed(None)
        self.assertEqual(doctor.heygen(), (False, 'not signed in'))
        self.signed(json.dumps({'oauth': {'expires_at': '2001-01-01T00:00:00Z'}}))
        self.assertFalse(doctor.heygen()[0])
        self.assertIn('expired', doctor.heygen()[1])
        self.signed('not json')
        self.assertEqual(doctor.heygen(), (False, 'credentials unreadable'))


class Skills(unittest.TestCase):
    def test_frontmatter_stays_a_plain_yaml_scalar(self):
        """A colon-space in a description makes the skills CLI drop that skill without an error."""
        root = os.path.join(os.path.dirname(HERE), 'skills')
        for name in ('demofoundry', 'demofoundry-kit', 'demofoundry-episode', 'demofoundry-audio'):
            with open(os.path.join(root, name, 'SKILL.md'), encoding='utf-8') as f:
                head = f.read().split('---')[1]
            self.assertIn(f'name: {name}', head)
            description = head.split('description: ', 1)[1].split('\n', 1)[0]
            self.assertNotIn(': ', description, name)


class ServePortTaken(unittest.TestCase):
    """A taken port ends in one line, not a traceback, and never in two servers on one port."""

    def setUp(self):
        self.env = {**os.environ, 'PYTHONPATH': ENGINE, 'PYTHONIOENCODING': 'utf-8'}
        self.cwd = tempfile.mkdtemp(prefix='df-serve-')
        self.addCleanup(shutil.rmtree, self.cwd, True)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            self.port = probe.getsockname()[1]

    def serve(self):
        # A timeout, not a hang: on Windows SO_REUSEADDR used to let this bind and run forever
        return subprocess.run([sys.executable, '-m', 'demofoundry', 'serve', str(self.port)], cwd=self.cwd, env=self.env,
                              capture_output=True, text=True, encoding='utf-8', timeout=20)

    def assert_one_line(self, r):
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(f'Port {self.port} is already in use', r.stderr)
        self.assertIn('df serve <port>', r.stderr)
        self.assertNotIn('Traceback', r.stderr)
        self.assertEqual(r.stdout, '')

    def test_second_serve_on_the_same_port(self):
        first = subprocess.Popen([sys.executable, '-m', 'demofoundry', 'serve', str(self.port)], cwd=self.cwd, env=self.env,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8')
        self.addCleanup(first.stdout.close)
        self.addCleanup(first.wait)
        self.addCleanup(first.terminate)
        # serve prints its line after it holds the port; a probe connection timed out on a slow CI runner
        ready = []
        reader = threading.Thread(target=lambda: ready.append(first.stdout.readline()), daemon=True)
        reader.start()
        reader.join(60)
        self.assertIn(f'127.0.0.1:{self.port}', ready[0] if ready else '', 'the first serve did not start')
        self.assert_one_line(self.serve())
        self.assertIsNone(first.poll(), 'the first serve should keep running')

    def test_help_is_help(self):
        r = subprocess.run([sys.executable, '-m', 'demofoundry', 'serve', '--help'], cwd=self.cwd, env=self.env, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('--root', r.stdout)

    def test_port_held_by_another_program(self):
        with socket.socket() as other:
            other.bind(('127.0.0.1', self.port))
            other.listen()
            self.assert_one_line(self.serve())


if __name__ == '__main__':
    unittest.main()
