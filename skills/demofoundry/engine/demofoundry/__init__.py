"""DemoFoundry engine: builds HyperFrames compositions for narrated product tutorials.

An episode generator (``episodes/<NN>-<slug>/gen.py``) imports the pieces it needs:

    from demofoundry import cues, hf, lens, light, look, stage, studio

tokens   the product's colours, fonts, sizes and words, from kit/tokens.json
studio   the demofoundry/ folder: settings, formats, kit modules, kit asset sync
cues     cue timeline: word times scoped by narration clip
lens     the camera: shots computed from boxes, moves, interface held on the screen
light    the place a film happens in, and changes of world
look     titles, key caps, vignette and grain
stage    the cursor
recipes, polish, fx    tuned moves, eases and shadows, small effects
hf       HyperFrames output: timeline lines, sub-composition shell, index.html, audio attributes
io, num  UTF-8 / LF files; rounded numbers
"""
__version__ = '0.1.0'


def _utf8_console():
    """Print ✓, ✗ and → on Windows too. Agents read our output through a pipe, which Python
    below 3.15 encodes with the ANSI code page (cp1252 and friends) unless told otherwise."""
    import sys
    for stream in (sys.stdout, sys.stderr):
        enc = (getattr(stream, 'encoding', None) or '').lower().replace('-', '')
        if enc != 'utf8' and hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8', errors='replace')
            except (ValueError, OSError):
                pass


_utf8_console()
