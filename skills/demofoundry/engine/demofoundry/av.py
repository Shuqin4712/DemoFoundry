"""ffmpeg / ffprobe helpers shared by the media tools."""
import json
import subprocess
import sys

import numpy as np

from . import which


def die(msg):
    sys.exit(f'✗ {msg}')


def run(args, **kw):
    r = subprocess.run(args, capture_output=True, **kw)
    if r.returncode:
        die(f'ffmpeg failed: {" ".join(str(a) for a in args[:8])}…\n{r.stderr.decode(errors="ignore")[-400:]}')
    return r.stdout


def probe(path):
    """{w, h, fps, dur}. Uses the video stream's duration: when the audio runs longer the container
    duration goes past the last frame and frame grabs come back empty."""
    o = json.loads(run([which.ffprobe(), '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate,duration:format=duration', '-of', 'json', path]))
    s = o['streams'][0]
    num, den = s['r_frame_rate'].split('/')
    dur = float(s.get('duration') or o['format']['duration'])
    return {'w': s['width'], 'h': s['height'], 'fps': round(int(num) / int(den), 3), 'dur': round(dur, 3)}


def probe_audio(path):
    """Duration of the first audio stream (s)."""
    o = json.loads(run([which.ffprobe(), '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                        'stream=duration:format=duration', '-of', 'json', path]))
    s = (o.get('streams') or [{}])[0]
    return float(s.get('duration') or o['format']['duration'])


def save_png(path, arr):
    """H×W×3 uint8 → PNG through ffmpeg (no Pillow needed)."""
    h, w = arr.shape[:2]
    run([which.ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-', path],
        input=np.ascontiguousarray(arr, dtype=np.uint8).tobytes())
