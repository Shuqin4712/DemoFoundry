"""Find external programs the same way on Windows, macOS and Linux.

On Windows ``npx`` is ``npx.cmd`` and ``subprocess`` will not find it by the bare
name; executables carry ``.exe``. Everything that shells out goes through here.
"""
import glob
import os
import shutil
import subprocess
import sys


def _find(name, hint):
    p = shutil.which(name)
    if not p:
        sys.exit(f'✗ {name} not found on PATH. {hint}')
    return p


def ffmpeg(): return _find('ffmpeg', 'Install ffmpeg (https://ffmpeg.org/download.html) and reopen the terminal.')
def ffprobe(): return _find('ffprobe', 'It ships with ffmpeg.')
def node(): return _find('node', 'Install Node 22+ (https://nodejs.org).')


def npx():
    """Command prefix for npx, as a list (``[path]``)."""
    return [_find('npx', 'It ships with Node 22+ (https://nodejs.org).')]


def _npm_caches():
    """Every place npm may keep its cache: the configured one first, then the defaults
    (``~/.npm`` on macOS and Linux, ``%LocalAppData%\\npm-cache`` on Windows)."""
    dirs = [os.environ.get('npm_config_cache') or os.environ.get('NPM_CONFIG_CACHE')]
    npm = shutil.which('npm')
    if npm:
        try:
            r = subprocess.run([npm, 'config', 'get', 'cache'], capture_output=True, text=True, timeout=30)
            dirs.append(r.stdout.strip() if r.returncode == 0 else None)
        except (OSError, subprocess.TimeoutExpired):
            pass
    dirs.append(os.path.expanduser('~/.npm'))
    if os.environ.get('LOCALAPPDATA'):
        dirs.append(os.path.join(os.environ['LOCALAPPDATA'], 'npm-cache'))
    seen = []
    for d in dirs:
        if d and os.path.isdir(d) and d not in seen:
            seen.append(d)
    return seen


def puppeteer():
    """puppeteer-core from the npx cache, where HyperFrames' own install puts it."""
    hits = []
    for cache in _npm_caches():
        hits += glob.glob(os.path.join(cache, '_npx', '*', 'node_modules', 'puppeteer-core'))
    if not hits:
        sys.exit('✗ puppeteer-core not found. Run a HyperFrames check or render once so it installs.')
    return max(hits, key=os.path.getmtime)


def headless(page, *args):
    """Open a local page in headless Chrome, give it 6 s of page time, and return what Chrome printed."""
    return subprocess.run([headless_chrome(), '--headless', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                           '--virtual-time-budget=6000', *args, page.as_uri()], check=True, capture_output=True).stdout


def headless_chrome():
    """The Chrome HyperFrames renders with: its own download (~/.cache/hyperframes/chrome/) when
    there is one, else whatever ``hyperframes browser path`` resolves (an env override or the
    system Chrome)."""
    pat = os.path.expanduser('~/.cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell')

    def hyperframes(sub, timeout, show=False):
        try:
            return subprocess.run([*npx(), '--yes', 'hyperframes@latest', 'browser', sub], stdout=None if show else subprocess.PIPE,
                                  text=True, encoding='utf-8', errors='replace', timeout=timeout)
        except (OSError, subprocess.TimeoutExpired):
            return None

    def found():
        hits = sorted(glob.glob(pat) + glob.glob(pat + '.exe'))
        if hits:
            return hits[-1]
        r = hyperframes('path', 180)
        lines = [line.strip() for line in (r.stdout if r and r.returncode == 0 else '').splitlines() if line.strip()]
        return lines[0] if lines and os.path.isfile(lines[0]) else None

    path = found()
    if not path:
        print('no Chrome on this machine yet: HyperFrames downloads its own', file=sys.stderr, flush=True)
        hyperframes('ensure', 900, show=True)
        path = found()
    return path or sys.exit('✗ headless Chrome not found and could not be downloaded. Run: npx hyperframes browser ensure')
