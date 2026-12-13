"""The cursor, in world coordinates resolved through the camera (``lens.Rig``), so the tip lands
on the target at any zoom.
"""
from .num import R3

SIZE = 96                                        # px on screen
ARROW = 'M11 6v43l11-11 9 19 9-5-9-18h17z'       # the arrow in a 64 viewBox; its tip is at (11, 6)


def _whole(v):
    """960.0 prints as 960."""
    v = round(v, 3)
    return int(v) if v == int(v) else v


def cursor_css(size=SIZE, sel='es-cur'):
    return f'      #{sel}{{position:absolute;left:0;top:0;width:{size}px;height:{size}px;z-index:40;filter:drop-shadow(0 7px 12px rgba(0,0,0,.5));pointer-events:none}}\n'


def cursor_svg(fill, stroke, sel='es-cur'):
    """``fill`` and ``stroke``: two tokens that contrast with each other, so it reads on any ground."""
    return (f'<svg id="{sel}" data-layout-allow-overflow="" viewBox="0 0 64 64" aria-hidden="true"><path d="{ARROW}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-linejoin="round"/></svg>')


class Cursor:
    """Oversized arrow cursor. Tip at (11, 6) of a 64 viewBox, i.e. 17% / 9%.

    Entrance rule: it rises straight up from below the frame. A click is press
    0.1s : release 0.2s.
    """

    def __init__(self, tl, cam, sel='#es-cur', size=SIZE):
        self.tl, self.cam, self.sel = tl, cam, sel
        self.tipx, self.tipy = size * 11 / 64, size * 6 / 64
        w, h = cam.cx * 2, cam.cy * 2
        self.below = _whole(h + 100)                # parked under the frame
        self.park_x = _whole(w / 2 - 60)
        self.off = (_whole(w + 160), _whole(h + 120))  # exit target, past the bottom-right corner

    def init_state(self):
        self.tl.init(self.sel, f'{{x: {self.park_x}, y: {self.below}, autoAlpha: 0}}')

    def to(self, t, wx, wy, d, ease='power2.inOut', at=None):
        sx, sy = self.cam.scr(wx, wy, at if at is not None else t + d)
        self.tl.to(self.sel, f'{{x: {R3(sx - self.tipx)}, y: {R3(sy - self.tipy)}, duration: {d}, ease: "{ease}"}}', t)
        return sx, sy

    def screen(self, t, sx, sy, d, ease='power2.inOut'):
        self.tl.to(self.sel, f'{{x: {R3(sx - self.tipx)}, y: {R3(sy - self.tipy)}, duration: {d}, ease: "{ease}"}}', t)

    def enter(self, t, wx, wy, d=0.45):
        sx, sy = self.cam.scr(wx, wy, t + d)
        self.tl.set(self.sel, f'{{x: {R3(sx - self.tipx)}, y: {self.below}, autoAlpha: 1}}', t)
        self.tl.to(self.sel, f'{{y: {R3(sy - self.tipy)}, duration: {d}, ease: "power3.out"}}', t)

    def press(self, t, s=0.84):
        self.tl.to(self.sel, f'{{scale: {s}, duration: 0.1, ease: "power2.in", transformOrigin: "17% 9%"}}', t)

    def release(self, t):
        self.tl.to(self.sel, '{scale: 1, duration: 0.2, ease: "power2.out", transformOrigin: "17% 9%"}', t)

    def click(self, t):                           # release 2ms after the press ends so the tweens never touch
        self.press(t); self.release(t + 0.102)

    def exit(self, t, d=0.5):
        self.screen(t, *self.off, d, 'power2.in')
