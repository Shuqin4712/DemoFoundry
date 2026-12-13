"""A 3D camera over the world, and framing that is computed instead of tuned.

The world is laid out in 1x logical px, like a kit's components. Every piece of
UI is a box at a known place, so the engine can work out the shot that shows a
subject centred, large enough to read and uncropped. This is the one thing a
screen recording can never do.

Rig, outermost first (all ``transform-style: preserve-3d``)::

    #<p>-stage   canvas-sized, holds the perspective (origin at the canvas centre)
    #<p>-cam     x, y = canvas centre + composition offset
    #<p>-orbit   rotationX, rotationY, scale, origin 0 0
    #<p>-world   x, y = -focus: world point (fx, fy) sits on the camera axis
      layers     translateZ(z): depth for parallax, explode and depth of field

GSAP builds ``#orbit`` as Ry · Rx · S where S scales x and y only (measured in
headless Chrome against ``getBoundingClientRect``). ``project`` repeats that
maths, so a cursor, a label or a framing check can ask where any world point
lands on screen in any shot.
"""
from dataclasses import dataclass, replace
import math

from . import glide as _glide

R3 = lambda v: round(v, 3)


@dataclass(frozen=True)
class Shot:
    """Where the camera looks. ``fx, fy``: world point on the axis; ``s``: zoom;
    ``rx, ry``: tilt and turn in degrees; ``ox, oy``: where that point sits on screen,
    as an offset from the canvas centre (composition, e.g. leave room for a caption)."""
    fx: float
    fy: float
    s: float = 1.0
    rx: float = 0.0
    ry: float = 0.0
    ox: float = 0.0
    oy: float = 0.0

    def but(self, **kw):
        return replace(self, **kw)


def _orbit(shot):
    cx, sx = math.cos(math.radians(shot.rx)), math.sin(math.radians(shot.rx))
    cy, sy = math.cos(math.radians(shot.ry)), math.sin(math.radians(shot.ry))
    s = shot.s
    # Ry · Rx · diag(s, s, 1)
    return ((cy * s, sy * sx * s, sy * cx),
            (0.0, cx * s, -sx),
            (-sy * s, cy * sx * s, cy * cx))


def project(pt, shot, canvas=(1920, 1080), persp=2400):
    """World point (x, y[, z]) → screen (x, y) under ``shot``."""
    x, y, z = (pt + (0,))[:3] if len(pt) == 2 else pt
    v = (x - shot.fx, y - shot.fy, z)
    m = _orbit(shot)
    px, py, pz = (sum(m[i][j] * v[j] for j in range(3)) for i in range(3))
    W, H = canvas
    px += W / 2 + shot.ox; py += H / 2 + shot.oy
    k = persp / (persp - pz)
    return W / 2 + (px - W / 2) * k, H / 2 + (py - H / 2) * k


def project_box(box, shot, canvas=(1920, 1080), persp=2400, z=0):
    """Screen bounds (x, y, w, h) of a world box (x, y, w, h) lying at depth ``z``."""
    x, y, w, h = box
    pts = [project((a, b, z), shot, canvas, persp) for a in (x, x + w) for b in (y, y + h)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def bounds(boxes):
    xs = [b[0] for b in boxes] + [b[0] + b[2] for b in boxes]
    ys = [b[1] for b in boxes] + [b[1] + b[3] for b in boxes]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


# ───────────────────────── framing ─────────────────────────
ANCHORS = {                     # where the subject's centre sits, as a fraction of the safe area
    'centre': (0.5, 0.5),
    'optical': (0.5, 0.47),     # a touch above centre reads as centred
    'left': (0.36, 0.5),        # subject left, room on the right for a label
    'right': (0.64, 0.5),
    'low': (0.5, 0.56),         # room above for a title
}


@dataclass(frozen=True)
class Frame:
    """Framing rules for one film. ``fill``: the subject's share of the safe area on its
    tighter axis; ``min_text``: the smallest on-screen text size, in px at 1080p, the
    film allows for text the viewer must read; ``max_zoom`` caps magnification; ``area``
    replaces the safe area when the format reserves part of the screen (a caption band)."""
    canvas: tuple = (1920, 1080)
    persp: float = 2400
    safe: float = 0.07           # margin on every side, as a fraction of the short side
    fill: float = 0.82
    min_text: float = 28          # HyperFrames check's text_below_floor (2.6 % of the short side); one floor everywhere
    max_zoom: float = 3.2
    area: tuple = None           # screen rect shots frame into, when part of the screen is reserved (captions)

    @property
    def safe_rect(self):
        if self.area:
            return self.area
        W, H = self.canvas
        m = self.safe * min(W, H)
        return m, m, W - 2 * m, H - 2 * m


NOTES = []          # shots ``keep`` had to tighten in this run, for ``demofoundry regen``


def _toward(shot, subject, rules, within=None):
    """Slide ``shot`` at its zoom so the frame holds no empty space beside a subject that runs off its other
    side; an axis the subject fits on is centred. What was inside the frame and the subject stays inside."""
    sx, sy, sw, sh = within or rules.safe_rect
    x, y, w, h = bounds([project_box(b, shot, rules.canvas, rules.persp) for b in (subject if isinstance(subject, list) else [subject])])

    def slide(a, size, lo, room):
        if size <= room:
            return lo + (room - size) / 2 - a
        return min(0.0, lo - a) if a > lo else max(0.0, lo + room - a - size)
    return shot.but(ox=shot.ox + slide(x, w, sx, sw), oy=shot.oy + slide(y, h, sy, sh))


def frame(subject, rules=Frame(), anchor='optical', rx=0.0, ry=0.0, text=None, layers=None, fill=None, within=None, keep=None, name=None):
    """The shot that shows ``subject`` (a world box, or a list of boxes) whole, centred
    on ``anchor``, as large as ``fill`` allows.

    ``text``: the smallest text size (1x px) inside the subject that must be read; the
    shot zooms in to make it at least ``rules.min_text`` on screen, and raises if that
    does not fit (the subject is too wide for the message: frame less of it).
    ``layers``: [(box, z)] to fit instead of flat boxes (exploded or lifted parts).
    ``within``: a screen rect (x, y, w, h) to frame into instead of the safe area, e.g.
    the space left under a title.
    ``keep``: the part of the subject the shot is really about (a box or a list). When the
    whole subject no longer fits at a readable size, which is what a redesign does to a shot,
    the camera moves in on ``keep`` and lets the rest run off the frame instead of failing,
    showing as much of the subject beside ``keep`` as the frame holds.
    The change is noted under ``name`` so ``demofoundry regen`` can say which shots to look at.
    """
    if keep is not None:
        try:
            return frame(subject, rules, anchor, rx, ry, text, layers, fill, within)
        except ValueError as e:
            shot = frame(keep, rules, anchor, rx, ry, text, None, fill, within)
            if text:                                        # no closer than reading needs: keep as much around it as fits
                shot = frame(keep, replace(rules, max_zoom=max(rules.min_text / text, 0.05)), anchor, rx, ry, None, None, fill, within)
            shot = _toward(shot, subject, rules, within)
            NOTES.append({'shot': name or 'shot', 'why': str(e).split(':')[0], 'zoom': R3(shot.s)})
            return shot
    boxes = subject if isinstance(subject, list) else [subject]
    parts = layers or [(b, 0) for b in boxes]
    sx, sy, sw, sh = within or rules.safe_rect
    ax, ay = ANCHORS[anchor] if isinstance(anchor, str) else anchor
    target = (sx + sw * ax, sy + sh * ay)
    W, H = rules.canvas
    gx, gy, gw, gh = bounds([b for b, _ in parts])
    shot = Shot(gx + gw / 2, gy + gh / 2, 1.0, rx, ry)

    def measure(s):
        sh_ = shot.but(s=s)
        # place the projected bounds' centre on the target; perspective makes the offset's
        # effect non-linear, so iterate until it lands
        for _ in range(60):
            b = bounds([project_box(bx, sh_, rules.canvas, rules.persp, z) for bx, z in parts])
            # an off-centre anchor never pushes the subject out of its area
            tx = min(max(target[0], sx + b[2] / 2), sx + sw - b[2] / 2)
            ty = min(max(target[1], sy + b[3] / 2), sy + sh - b[3] / 2)
            dx, dy = tx - (b[0] + b[2] / 2), ty - (b[1] + b[3] / 2)
            if abs(dx) < 0.05 and abs(dy) < 0.05:
                break
            sh_ = sh_.but(ox=sh_.ox + dx, oy=sh_.oy + dy)
        return sh_, b

    # the largest zoom whose projection stays inside the fill box around the target
    f = fill or rules.fill
    lo, hi = 0.05, rules.max_zoom
    for _ in range(40):
        mid = (lo + hi) / 2
        _, b = measure(mid)
        if b[2] <= sw * f and b[3] <= sh * f:
            lo = mid
        else:
            hi = mid
    best, b = measure(lo)
    if text and text * lo < rules.min_text - 1e-6:
        raise ValueError(f'text {text}px reads at {text * lo:.1f}px on screen (< {rules.min_text}): '
                         f'frame a smaller part of the subject')
    return best


def fit(candidates, rules=Frame(), **kw):
    """Frame the first candidate that ``frame`` accepts: list them from most context to
    least. A narrow canvas then shows less of the UI instead of shrinking its text.
    A candidate is a subject (box or list of boxes) or a dict of ``frame`` arguments
    with ``subject`` in it (to vary ``fill`` or ``layers`` too); ``kw`` are shared.
    Returns (shot, index of the candidate used)."""
    last = None
    for i, c in enumerate(candidates):
        try:
            if isinstance(c, dict):
                args = {**kw, **c}
                return frame(args.pop('subject'), rules, **args), i
            return frame(c, rules, **kw), i
        except ValueError as e:
            last = e
    raise ValueError(f'no candidate reads on this canvas: {last}')


def area(rules, x, y, w, h):
    """A screen rect given as fractions of the canvas, for ``within=``."""
    W, H = rules.canvas
    return x * W, y * H, w * W, h * H


def readable(text, shot):
    """On-screen size of ``text`` px of world text under a flat shot (no tilt)."""
    return text * shot.s


# ───────────────────────── interface held on the screen ─────────────────────────
def place(x, y, shot, rules=Frame()):
    """(screen x, screen y, zoom) of world point (x, y) under a flat ``shot``."""
    sx, sy = project((x, y), shot, rules.canvas, rules.persp)
    return round(sx, 2), round(sy, 2), round(shot.s, 4)


def top_at(shot, world_y, screen_y, rules=Frame()):
    """``shot`` slid up or down so that ``world_y`` sits at ``screen_y``: a column's header at the top edge."""
    return shot.but(oy=round(shot.oy + screen_y - place(shot.fx, world_y, shot, rules)[1], 3))


def held(hid, html, x, y, shot, rules=Frame(), z=17):
    """Interface in the screen layer, exactly where ``shot`` would show world point (x, y): it stays put,
    above a change of world (``light.flood``), while the camera travels underneath."""
    sx, sy, k = place(x, y, shot, rules)
    return (f'<div id="{hid}" data-layout-allow-overlap="" data-layout-allow-occlusion="" style="position:absolute;left:0;top:0;width:0;height:0;z-index:{z};'
            f'transform-origin:0 0;transform:translate({sx}px,{sy}px) scale({k})">{html}</div>')


def fold(tl, sel, t, frm, to, d=.5, ease='power3.inOut'):
    """A held thing travels between two ``place``s: a card becomes a chip, and a chip the card again."""
    p = lambda v: f'x: {v[0]}, y: {v[1]}, scale: {v[2]}'
    tl.fromto(sel, f'{{{p(frm)}}}', f'{{{p(to)}, duration: {d}, ease: "{ease}"}}', t)
    return round(t + d, 3)


# ───────────────────────── rig ─────────────────────────
class Rig:
    """The camera rig in a composition: markup, initial state, moves, and lookups.

    ``moves``: [(start, duration, Shot, ease)] in order. Screen lookups at a time while
    the camera moves raise: cursor work happens on a locked camera.
    """

    def __init__(self, tl, start, rules=Frame(), p='es'):
        self.tl, self.rules, self.p = tl, rules, p
        self.start, self.moves = start, []
        self.cx, self.cy = rules.canvas[0] / 2, rules.canvas[1] / 2

    # markup -------------------------------------------------------------
    def css(self):
        W, H = self.rules.canvas
        p = self.p
        return (f'      #{p}-stage{{position:absolute;inset:0;width:{W}px;height:{H}px;overflow:hidden;'
                f'perspective:{self.rules.persp}px;perspective-origin:{W / 2}px {H / 2}px}}\n'
                f'      #{p}-cam,#{p}-orbit,#{p}-world{{position:absolute;left:0;top:0;width:1px;height:1px;transform-style:preserve-3d}}\n'
                f'      .{p}-layer{{position:absolute;left:0;top:0;transform-style:preserve-3d}}\n')

    def html(self, world, back='', front=''):
        """``back`` sits in the stage behind the rig (ground); ``world`` inside it; ``front`` above."""
        p = self.p
        return (f'<div id="{p}-stage">{back}<div id="{p}-cam"><div id="{p}-orbit"><div id="{p}-world">'
                f'{world}</div></div></div>{front}</div>')

    # state --------------------------------------------------------------
    def _props(self, s):
        cam = f'x: {R3(self.cx + s.ox)}, y: {R3(self.cy + s.oy)}'
        orbit = f'rotationX: {R3(s.rx)}, rotationY: {R3(s.ry)}, scale: {R3(s.s)}'
        world = f'x: {R3(-s.fx)}, y: {R3(-s.fy)}'
        return cam, orbit, world

    def init_state(self):
        cam, orbit, world = self._props(self.start)
        p = self.p
        self.tl.init(f'#{p}-cam', f'{{{cam}}}')
        self.tl.init(f'#{p}-orbit', f'{{{orbit}, transformOrigin: "0 0 0"}}')
        self.tl.init(f'#{p}-world', f'{{{world}}}')

    def move(self, t, d, shot, ease='power3.inOut'):
        """Move to ``shot`` from ``t`` for ``d`` seconds. Write the reason next to the call."""
        if self.moves and t < self.moves[-1][0] + self.moves[-1][1] - 1e-6:
            raise ValueError(f'camera move at {t}s starts before the previous one ends')
        self.moves.append((t, d, shot, ease))
        cam, orbit, world = self._props(shot)
        p = self.p
        for sel, props in ((f'#{p}-cam', cam), (f'#{p}-orbit', orbit), (f'#{p}-world', world)):
            self.tl.to(sel, f'{{{props}, duration: {d}, ease: "{ease}"}}', t)
        return t + d

    def glide(self, t, shot, d=None, ease=None):
        """Move to ``shot`` along a smooth zoom-and-pan route (``glide.py``): constant perceived
        speed, pulling back on long trips. ``d`` defaults to what the distance asks for."""
        if self.moves and t < self.moves[-1][0] + self.moves[-1][1] - 1e-6:
            raise ValueError(f'camera move at {t}s starts before the previous one ends')
        a = self.moves[-1][2] if self.moves else self.start
        length, at = _glide.route((a.fx, a.fy, a.s), (shot.fx, shot.fy, shot.s), self.rules.canvas[0])
        d = d or _glide.duration(length)
        bez = ease or _glide.EASE
        n = _glide.samples(d)
        mix = lambda u, v, e: u + (v - u) * e
        rows = []
        for i in range(n + 1):
            e = _glide.bezier(i / n, *bez)
            x, y, s = at(e) if i < n else (shot.fx, shot.fy, shot.s)
            rows.append((x, y, s, mix(a.rx, shot.rx, e), mix(a.ry, shot.ry, e), mix(a.ox, shot.ox, e), mix(a.oy, shot.oy, e)))
        self.moves.append((t, d, shot, 'glide'))
        col = lambda f: '[' + ', '.join(str(round(f(r), 4)) for r in rows) + ']'
        p = self.p
        for sel, props in ((f'#{p}-cam', f'x: {col(lambda r: self.cx + r[5])}, y: {col(lambda r: self.cy + r[6])}'),
                           (f'#{p}-orbit', f'rotationX: {col(lambda r: r[3])}, rotationY: {col(lambda r: r[4])}, scale: {col(lambda r: r[2])}'),
                           (f'#{p}-world', f'x: {col(lambda r: -r[0])}, y: {col(lambda r: -r[1])}')):
            self.tl.to(sel, f'{{keyframes: {{{props}, easeEach: "none"}}, duration: {d}, ease: "none"}}', t)
        return round(t + d, 3)

    def drift(self, t0, t1, k=1.035, ease='sine.inOut'):
        """A slow push on the current shot from ``t0`` to ``t1``. Returns the drifted shot.

        Whether a hold drifts is decided per shot (see the episode skill's camera.md).
        Not during cursor work."""
        if t1 - t0 < 0.3:
            return self.moves[-1][2] if self.moves else self.start
        base = self.moves[-1][2] if self.moves else self.start
        shot = base.but(s=base.s * k)
        self.move(t0, t1 - t0, shot, ease)
        return shot

    def cut(self, t, shot):
        """Hard cut to ``shot`` at ``t``."""
        return self.move(t, 0.0001, shot, 'none')

    def at(self, t):
        cur = self.start
        for t0, d, s, _ in self.moves:
            if t >= t0 + d - 1e-6:
                cur = s
            elif t >= t0:
                raise ValueError(f'screen position asked at {t}s while the camera moves: lock the camera for cursor work')
        return cur

    def scr(self, wx, wy, t, z=0):
        """Where world point (wx, wy, z) is on screen at ``t`` (camera at rest)."""
        return project((wx, wy, z), self.at(t), self.rules.canvas, self.rules.persp)

    def screen_box(self, box, t, z=0):
        return project_box(box, self.at(t), self.rules.canvas, self.rules.persp, z)
