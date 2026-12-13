"""Places: the world a product sits in, its light, and how a film moves between worlds.

A black room behind every product is what makes films look alike. A place is designed for one
product (its materials, its name, where it is used) and does a job in the story: a quiet world
to read in, a focused one when an action takes over, light that moves when time passes.

    World       a ground (two stops, always radial), lights, an optional shadow pattern, an ink
    ground      its markup: stack several worlds, the first is visible
    flood       the next world opens as a circle from the thing that caused it (a key, a click)
    leaves      a shadow pattern: foliage out of focus, as if light came through a tree
    svg_url     any other pattern: your own SVG as a CSS background
    nights      days go by: the light leaves and comes back, once per night
    sway        a pattern drifting a little over the whole film

Shadows and vignettes sit in the ground, behind the product. A vignette over a light interface
is a grey smudge on the interface.
"""
from dataclasses import dataclass, field
import base64
import math
import random
import sys

from .num import R3
from .tokens import hex_rgb

MIN_LIFT = 8          # brightness levels (of 255) a light must change the ground by to survive H.264


@dataclass
class World:
    lift: str                              # centre of the ground
    base: str                              # edges
    centre: tuple = (50, 42)               # where the light falls, % of the frame
    lights: list = field(default_factory=list)      # [(x%, y%, radius px, 'r,g,b', alpha)]
    pattern: str = ''                      # CSS background-image (``leaves``, ``svg_url``), drawn with multiply
    pattern_alpha: float = 1.0
    ink: str = '#ffffff'                   # type set directly on this ground


def _lum(rgb):
    r, g, b = (int(v) for v in rgb.split(','))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def lint(world):
    """Lights too weak for video, as warnings: one that changes the ground by fewer than ``MIN_LIFT``
    levels vanishes after compression, or bands. Pale grounds are tinted darker, dark ones lighter."""
    out, base = [], _lum(hex_rgb(world.base))
    for x, y, r, rgb, a in world.lights:
        change = abs(a * (_lum(rgb) - base))
        if change < MIN_LIFT:
            out.append(f'light at {x}%,{y}% (rgb {rgb}, alpha {a}) changes the ground by {change:.1f} levels (< {MIN_LIFT}): '
                       'it will vanish or band after compression; raise its alpha or drop it')
    return out


def svg_url(svg):
    """An SVG document as a CSS ``url(...)``, for ``World.pattern``: draw whatever falls on this product's ground."""
    return 'url(data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode() + ')'


def leaves(colour, seed=5, size=(2400, 1500), branches=7, blur=13, spread=1.0):
    """Foliage shadow as a CSS ``url(...)``. Same seed, same tree. ``blur`` is how far the branch
    is from the wall: 8 crisp, 14 late-morning light, 26 only a mood."""
    rnd = random.Random(seed)
    W, H = size
    out = []
    for b in range(branches):
        left = b % 2 == 0
        x, y = (rnd.uniform(-.05, .22) * W if left else rnd.uniform(.78, 1.05) * W), rnd.uniform(-.1, .75) * H
        a = math.radians(rnd.uniform(5, 62) if left else rnd.uniform(118, 175))
        step, n, k = 62 * spread, rnd.randint(9, 15), rnd.uniform(.75, 1.35)
        pts = [(x, y)]
        for i in range(n):
            a += math.radians(rnd.uniform(-7, 9))
            x, y = x + math.cos(a) * step, y + math.sin(a) * step
            pts.append((x, y))
            for side in (-1, 1):
                ang = math.degrees(a) + side * rnd.uniform(32, 64)
                ln, wd = rnd.uniform(95, 165) * k, rnd.uniform(22, 36) * k
                out.append(f'<path transform="translate({x:.0f} {y:.0f}) rotate({ang:.0f})" d="M0 0C{ln * .25:.0f} {-wd:.0f} {ln * .7:.0f} {-wd * .8:.0f} {ln:.0f} 0C{ln * .7:.0f} {wd * .8:.0f} {ln * .25:.0f} {wd:.0f} 0 0"/>')
        out.append(f'<path fill="none" stroke="{colour}" stroke-width="{7 * k:.0f}" d="M' + 'L'.join(f'{px:.0f} {py:.0f}' for px, py in pts) + '"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><filter id="b" x="-10%" y="-10%" width="120%" height="120%">'
           f'<feGaussianBlur stdDeviation="{blur}"/></filter><g fill="{colour}" filter="url(#b)">{"".join(out)}</g></svg>')
    return svg_url(svg)


def css(p='es'):
    return (f'      .{p}-world{{position:absolute;inset:0;overflow:hidden}}\n'
            f'      .{p}-light{{position:absolute;border-radius:50%;pointer-events:none}}\n'
            f'      .{p}-pattern{{position:absolute;left:-240px;top:-210px;width:2400px;height:1500px;background-size:100% 100%;mix-blend-mode:multiply;pointer-events:none}}\n')


def ground(worlds, p='es', waiting=False, z=None):
    """``worlds``: [(id, World)]. The first is the film's opening world; the rest wait for ``flood``.
    ``waiting``: none of them shows yet; ``z``: a z-index, for a world that covers the interface (an end card)."""
    out = ''
    for i, (wid, w) in enumerate(worlds):
        for warning in lint(w):
            print(f'! {wid}: {warning}', file=sys.stderr)
        lights = ''.join(f'<div class="{p}-light" style="left:{x}%;top:{y}%;width:{r * 2}px;height:{r * 2}px;margin:-{r}px 0 0 -{r}px;'
                         f'background:radial-gradient(closest-side,rgba({rgb},{a}),rgba({rgb},0))"></div>' for x, y, r, rgb, a in w.lights)
        pat = f'<div class="{p}-pattern" id="{wid}-pattern" style="background-image:{w.pattern};opacity:{w.pattern_alpha}"></div>' if w.pattern else ''
        out += (f'<div class="{p}-world" id="{wid}" data-layout-allow-occlusion="" data-layout-allow-overflow="" style="background:radial-gradient(110% 95% at {w.centre[0]}% {w.centre[1]}%,{w.lift} 0%,{w.base} 78%)'
                f'{f";z-index:{z}" if z else ""}{";clip-path:circle(0px at 50% 50%)" if i or waiting else ""}">{lights}{pat}</div>')
    return out


def _reach(x, y, canvas):
    W, H = canvas
    return math.ceil(max(math.hypot(x - a, y - b) for a in (0, W) for b in (0, H))) + 20


def flood(tl, wid, t, at, canvas=(1920, 1080), d=0.62, ease='power2.inOut'):
    """World ``wid`` opens over the one before it as a circle from screen point ``at``. Returns when it fills the frame."""
    x, y = R3(at[0]), R3(at[1])
    tl.fromto(f'#{wid}', f'{{clipPath: "circle(0px at {x}px {y}px)"}}', f'{{clipPath: "circle({_reach(x, y, canvas)}px at {x}px {y}px)", duration: {d}, ease: "{ease}"}}', t)
    return R3(t + d)


def drain(tl, wid, t, at, canvas=(1920, 1080), d=0.55, ease='power2.inOut'):
    """The way back: ``wid`` closes into ``at``, uncovering the world under it."""
    x, y = R3(at[0]), R3(at[1])
    tl.fromto(f'#{wid}', f'{{clipPath: "circle({_reach(x, y, canvas)}px at {x}px {y}px)"}}', f'{{clipPath: "circle(0px at {x}px {y}px)", duration: {d}, ease: "{ease}"}}', t)
    return R3(t + d)


def sway(tl, wid, t0, t1, dx=70, dy=-26, turn=1.6):
    """The pattern moves a little over the whole film: the only thing that moves while a frame holds."""
    tl.init(f'#{wid}-pattern', '{transformOrigin: "50% 0%"}')
    tl.fromto(f'#{wid}-pattern', f'{{x: 0, y: 0, rotation: {-turn / 2}}}', f'{{x: {dx}, y: {dy}, rotation: {turn / 2}, duration: {R3(t1 - t0)}, ease: "sine.inOut"}}', t0)


def nights_html(rgb, z=15):
    """The dark ``nights`` brings down, over the interface: it has to be late for the product too."""
    return f'<div id="es-night" data-layout-ignore="" style="position:absolute;inset:0;z-index:{z};background:rgb({rgb});mix-blend-mode:multiply;pointer-events:none"></div>'


def nights(tl, times, d=.42, alpha=.78):
    """One night centred on each of ``times``: waiting made visible. Keep them over 0.35 s apart (no strobing)."""
    tl.init('#es-night', '{opacity: 0}')
    for t in times:
        tl.to('#es-night', f'{{opacity: {alpha}, duration: {R3(d / 2)}, ease: "sine.in"}}', R3(t - d / 2))
        tl.to('#es-night', f'{{opacity: 0, duration: {R3(d / 2)}, ease: "sine.out"}}', R3(t))
