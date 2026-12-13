"""Camera paths that feel like a camera: smooth zoom-and-pan, and eases as numbers.

Tweening x, y and scale separately makes a bad move: a push-in from 1x to 3x spends most of
its visible change in the first third, and a pan at high zoom smears the picture sideways.
``path`` walks the zoom-and-pan route of van Wijk and Nuij ("Smooth and efficient zooming
and panning", 2003): perceived speed is constant along it, and a long trip pulls back,
travels and lands by itself. The route is sampled and written as keyframes, so it is still
one real tween that seeks to the same frame every time.
"""
import math

RHO = 1.15          # how much a trip pulls back to travel: 1 hugs the surface, 1.4 (the paper's) flies high
EASE = (0.52, 0.0, 0.10, 1.0)     # gathers speed, then a long settle: the move lands rather than stops


def num(v, digits=3):
    """``v`` rounded for the page, never ``-0.0``: the sign of a rounding residue differs between platforms,
    and the generated files must not."""
    r = round(v, digits)
    return r if r else abs(r)


def bezier(p, x1, y1, x2, y2):
    """CSS cubic-bezier at progress ``p``."""
    if p <= 0 or p >= 1:
        return max(0.0, min(1.0, p))
    f = lambda t, a, b: 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t * t * b + t ** 3
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(mid, x1, x2) < p:
            lo = mid
        else:
            hi = mid
    return f((lo + hi) / 2, y1, y2)


def route(a, b, width, rho=RHO):
    """``a``, ``b``: (x, y, zoom). Returns (length, f) with ``f(q)`` → (x, y, zoom) at share ``q`` of the route."""
    (x0, y0, s0), (x1, y1, s1) = a, b
    w0, w1 = width / s0, width / s1
    dx, dy = x1 - x0, y1 - y0
    u1 = math.hypot(dx, dy)
    if u1 < 1e-3 * min(w0, w1):                                  # the same point: a pure zoom, geometric in scale
        k = math.log(w1 / w0) if w1 != w0 else 0.0
        return abs(k) / rho, lambda q: (x0 + dx * q, y0 + dy * q, width / (w0 * math.exp(k * q)))
    r2 = rho * rho
    b0 = (w1 * w1 - w0 * w0 + r2 * r2 * u1 * u1) / (2 * w0 * r2 * u1)
    b1 = (w1 * w1 - w0 * w0 - r2 * r2 * u1 * u1) / (2 * w1 * r2 * u1)
    r = lambda v: math.log(math.sqrt(v * v + 1) - v)
    r0, r1 = r(b0), r(b1)
    S = (r1 - r0) / rho

    def at(q):
        s = q * S
        u = w0 / r2 * (math.cosh(r0) * math.tanh(rho * s + r0) - math.sinh(r0))
        w = w0 * math.cosh(r0) / math.cosh(rho * s + r0)
        return x0 + dx * u / u1, y0 + dy * u / u1, width / w
    return S, at


def duration(length, lo=0.6, hi=1.35):
    """Seconds for a route: short hops are quick, long trips get time to read."""
    return round(min(hi, max(lo, 0.5 + 0.42 * length)), 3)


def samples(d, fps=30):
    return max(8, int(round(d * fps)))
