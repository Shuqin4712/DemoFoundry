"""Command line: ``python -m demofoundry <command> ...`` (or ``demofoundry <command>`` when installed).

  init         create demofoundry/ in a product repo
  doctor       check the machine
  kit          build and track the product's kit
  new-episode  open an episode
  status       kit and episode progress
  episode      move an episode through stages and checkpoints
  check        run hyperframes check on an episode
  render       render an episode with its temp files kept inside it
  audit        picture audits: stillness, narration gaps, overlaps, framing, flashes, cues
  render-check check narration and loudness in a rendered film
  cover        render a cover from the product's template
  publish      assemble the publish folder
  voice-pause  add a pause or slow part of a take
  tts          generated narration: local Kokoro, ElevenLabs or HeyGen
  srt          captions from final word times
  master       explicit two-pass final loudness normalization
  voice        recordings → aligned, checked, cut, laid-out narration
  recording    index a product screen recording; crop evidence frames
  refprofile   measure screenshots into JSON
  bgm          fit a music bed to an episode
  fingerprint  make a standalone probe page from a sub-composition
  serve        no-cache static server for proof pages
  compare      film frames beside the real product in the same state
  gen          run an episode generator (episodes/<NN>-<slug>/gen.py) [--format <name>] [--variant <name>]
  regen        regenerate the whole series after the product changed, and say what needs a look
"""
import importlib
import os
import runpy
import sys

COMMANDS = {'init': 'init', 'doctor': 'doctor', 'kit': 'kit', 'new-episode': 'episode', 'episode': 'gate', 'status': 'status', 'check': 'check', 'render': 'render',
            'audit': 'audit', 'compare': 'compare', 'render-check': 'rendercheck', 'cover': 'cover', 'publish': 'publish', 'voice-pause': 'voicepause',
            'master': 'master', 'tts': 'tts', 'srt': 'srt', 'voice': 'voice', 'recording': 'recording', 'refprofile': 'refprofile', 'bgm': 'bgm',
            'fingerprint': 'fingerprint', 'serve': 'serve', 'regen': 'regen'}


def gen(argv):
    """Run an episode's gen.py with the engine importable. ``--format <name>`` picks a format
    from demofoundry.json (default: the first); ``--variant <name>`` a redesign in kit/variants/."""
    for flag, env in (('--format', 'DEMOFOUNDRY_FORMAT'), ('--variant', 'DEMOFOUNDRY_VARIANT')):
        if flag in argv:
            i = argv.index(flag)
            if i + 1 >= len(argv):
                sys.exit(f'✗ {flag} needs a name')
            os.environ[env] = argv[i + 1]
            argv = argv[:i] + argv[i + 2:]
    if not argv:
        sys.exit('usage: demofoundry gen <episode folder> [--format <name>] [generator args]')
    ep = os.path.abspath(argv[0])
    script = os.path.join(ep, 'gen.py')
    if not os.path.isfile(script):
        sys.exit(f'✗ no gen.py in {ep}')
    sys.argv = [script] + argv[1:]
    runpy.run_path(script, run_name='__main__')
    from . import io, lens
    notes = os.environ.get('DEMOFOUNDRY_FRAMING')          # set by regen: which shots had to change to stay readable
    if notes and lens.NOTES:
        io.write_json(os.path.dirname(notes), os.path.basename(notes), lens.NOTES, indent=1)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == 'gen':
        return gen(rest)
    if cmd not in COMMANDS:
        sys.exit(f'unknown command {cmd!r}\n{__doc__}')
    importlib.import_module(f'demofoundry.{COMMANDS[cmd]}').main(rest)


if __name__ == '__main__':
    main()
