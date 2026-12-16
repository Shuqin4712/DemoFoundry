"""The finish of a film, kept apart from the product's UI: keys, vignette, grain.
Where it happens, and in what light, is a ``light.World``.

Everything is plain markup and timeline lines, deterministic (no random,
no onUpdate), so a seek always shows the same frame.

    keys     key caps on screen while a shortcut is pressed
    finish   vignette and grain above everything

The engine draws no headline. A film's type (its headline, the product's name, a label on the
place) is designed for that product and that episode, in the kit's ``series.py`` or the episode's
``gen.py``: its font, where it sits, how it enters. Mark each piece ``data-df-type="headline"``
(or ``name``, ``label``, ``caption``): ``df audit`` then holds it to the floors every film keeps,
large enough, enough contrast, on screen long enough to read, inside the frame, off the interface.
"""
from dataclasses import dataclass
import sys

from .num import R3

GRAIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch' seed='7'/>"
         "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)'/></svg>")


@dataclass
class Look:
    """Colours and font come from the kit's tokens; there is no house style to fall back on."""
    font: str                              # key legends
    key: tuple                             # key caps: face top, face bottom, legend
    grain: float = .05
    vignette: float = 0


def css(look, p='es'):
    if look.grain <= 0:                    # a world's ground is always a gradient
        print('! look: a gradient ground with no grain bands in H.264: set grain to 0.03-0.08', file=sys.stderr)
    return (f'      #{p}-vig{{position:absolute;inset:0;pointer-events:none;background:radial-gradient(130% 100% at 50% 50%,transparent 55%,rgba(0,0,0,{look.vignette}) 100%);z-index:30}}\n'
            f'      #{p}-grain{{position:absolute;inset:0;pointer-events:none;opacity:{look.grain};background-image:url("{GRAIN}");mix-blend-mode:overlay;z-index:31}}\n'
            f'      .{p}-keys{{position:absolute;display:flex;gap:18px;z-index:22;pointer-events:none}}\n'
            f'      .{p}-key{{display:flex;align-items:center;justify-content:center;min-width:112px;height:112px;padding:0 26px;border-radius:24px;'
            f'background:linear-gradient(180deg,{look.key[0]},{look.key[1]});color:{look.key[2]};font:600 54px/1 {look.font};'
            f'box-shadow:0 0 0 1px rgba(255,255,255,.08) inset,0 -6px 0 0 rgba(0,0,0,.45) inset,0 18px 40px -10px rgba(0,0,0,.7)}}\n')


def finish(p='es'):
    """Vignette and grain above everything. Put it in ``Rig.html(front=...)`` after the overlays."""
    return f'<div id="{p}-vig"></div><div id="{p}-grain"></div>'


# ───────────────────────── keys ─────────────────────────
def keys(kid, caps, canvas=(1920, 1080), y=None, p='es'):
    """Key caps centred near the bottom of the screen. ``caps``: ['⌘', 'K']."""
    W, H = canvas
    caps_html = ''.join(f'<div class="{p}-key" id="{kid}-k{i}">{c}</div>' for i, c in enumerate(caps))
    top = y if y is not None else H - 220
    return f'<div class="{p}-keys" id="{kid}" data-layout-ignore="" style="left:0;right:0;justify-content:center;top:{top}px">{caps_html}</div>'


def keys_press(tl, kid, n, t, hold=0.7):
    """Caps pop in, press down together, release, and leave."""
    tl.init(f'#{kid}', '{autoAlpha: 0}')
    tl.fromto(f'#{kid}', '{autoAlpha: 0, y: 30, scale: .92}', '{autoAlpha: 1, y: 0, scale: 1, duration: .32, ease: "back.out(1.6)"}', t)
    for i in range(n):
        sel = f'#{kid}-k{i}'
        tl.to(sel, '{y: 6, duration: .08, ease: "power2.in"}', R3(t + .3 + i * .05))
        tl.to(sel, '{y: 0, duration: .22, ease: "power2.out"}', R3(t + .3 + i * .05 + .1 + .12))
    tl.to(f'#{kid}', '{autoAlpha: 0, y: 16, duration: .3, ease: "power2.in"}', R3(t + hold + .3))
