"""Shot recipes: tuned motion a generator calls instead of writing tweens by hand.

Each recipe is one judged move with its timing and eases fixed. The numbers come from
films whose motion was judged frame by frame (video-shotcraft's shot cards, Apache-2.0,
re-tuned for DemoFoundry's rules: no idle loops, no bounce on UI). A generator picks
the recipe and the moment; it does not re-tune the curve. Change a number here only
with a reason a viewer would see, and every film that uses the recipe changes with it.

  accelerating(n, start, first, last)   cue times for n things, the gap shrinking from
                                        ``first`` to ``last``: a deal, not a metronome
  anticipate(tl, sel, t, ...)           a pull-back before a big move, big enough to see
  lift(tl, layer, card, t, ...)         a card leaves its surface: rises, tilts, shadow grows
  fly(tl, layer, card, t, dx, dy, ...)  travel to a slot on an arc through depth
  land(tl, layer, card, t, ...)         seat in the slot: press, shadow tightens, a seam lights
  seam_html(sid, width, colour)         the seam element ``land`` lights (put it in the card's layer)
  move_card(...)                        lift → fly → land as one move, timed from the cue word

All functions write to an ``hf.Timeline`` and return the time they end. Selectors:
``layer`` is the world layer that carries x / y / z (``#es-hot``); ``card`` is the
component inside it that carries shadow and scale (``#hot``).
"""
from .num import R3
from .polish import EASE, soft_shadow

# ── tuned values ──
LIFT_Z = 90                 # px above the board while in flight
LIFT_TILT = -2.5            # deg: a held card leans a little
LIFT_D = 0.4                # rise
FLY_D = 0.8                 # travel between neighbouring columns
FLY_APEX = 0.35             # extra height at mid-flight, as a share of LIFT_Z: the arc through depth
FLY_SCALE = 1.04            # peak scale mid-flight (nearer the camera)
LAND_D = 0.45               # seat
PRESS = 0.985               # the card presses into its slot, then springs back
PRESS_D = 0.12
SEAM_D = 0.28               # seam opens from the centre
SEAM_FADE = 0.45
RESTING_ELEVATION = 2
FLIGHT_ELEVATION = 48
HAIRLINE = '0 0 0 1px rgba(23,23,28,.07), '        # a card's own edge, under its shadow


def accelerating(n, start, first=0.14, last=0.03):
    """Cue times for ``n`` items whose gaps shrink linearly from ``first`` to ``last`` seconds.

    Even gaps read as mechanical; a hard acceleration reads as things pouring in. Work out
    when the last one lands before choosing ``first``: ``start + (n - 1) * (first + last) / 2``.
    """
    if n <= 1:
        return [R3(start)] * n
    times, t = [], start
    for k in range(n):
        times.append(R3(t))
        t += first + (last - first) * k / (n - 2 if n > 2 else 1)
    return times


def anticipate(tl, sel, t, dx=0.0, dy=0.0, dz=0.0, d=0.18):
    """Pull ``sel`` back by (dx, dy, dz) world px just before a move the other way.

    Size it in screen pixels, not as a share of the move: under 10 px on screen nobody
    sees it, and an unseen anticipation only delays the move. One per paragraph, never per item.
    """
    props = ', '.join(f'{k}: "+={v}"' for k, v in (('x', dx), ('y', dy), ('z', dz)) if v)
    tl.to(sel, f'{{{props}, duration: {d}, ease: "power2.out"}}', R3(t - d))
    return R3(t)


def lift(tl, layer, card, t, ring=None, z=LIFT_Z, tilt=LIFT_TILT, d=LIFT_D):
    """The card leaves the board: rises to ``z``, leans, its shadow grows into a flight shadow.
    ``ring``: a CSS colour for a 2 px outline that says it is held (the selection colour)."""
    tl.to(layer, f'{{z: {z}, rotation: {tilt}, duration: {d}, ease: "{EASE["snappy"]}"}}', R3(t))
    outline = f'0 0 0 2px {ring}, ' if ring else HAIRLINE
    tl.to(card, f'{{boxShadow: "{outline}{soft_shadow(FLIGHT_ELEVATION)}", duration: {d}, ease: "{EASE["out"]}"}}', R3(t))
    return R3(t + d)


def fly(tl, layer, card, t, dx, dy, d=FLY_D, z=LIFT_Z, apex=FLY_APEX, scale=FLY_SCALE):
    """Travel by (dx, dy) on an arc through depth: up to ``z * (1 + apex)`` at mid-flight and
    back to ``z``, a little larger at the top. The arc is what makes it read as moving through
    space rather than sliding over a picture."""
    half = R3(d / 2)
    tl.to(layer, f'{{x: "+={dx}", y: "+={dy}", duration: {d}, ease: "{EASE["smooth"]}"}}', R3(t))
    tl.to(layer, f'{{z: {R3(z * (1 + apex))}, duration: {half}, ease: "sine.out"}}', R3(t))
    tl.to(layer, f'{{z: {z}, duration: {half}, ease: "sine.in"}}', R3(t + half))
    tl.to(card, f'{{scale: {scale}, duration: {half}, ease: "sine.out"}}', R3(t))
    tl.to(card, f'{{scale: 1, duration: {half}, ease: "sine.in"}}', R3(t + half))
    return R3(t + d)


def land(tl, layer, card, t, d=LAND_D, seam=None):
    """Seat the card: down to the board, upright, a short press into the slot and back,
    the shadow tightening to resting. ``seam``: the id of a ``seam_html`` element, lit once
    along the bottom edge as the card seats (the visual click)."""
    tl.to(layer, f'{{z: 0, rotation: 0, duration: {d}, ease: "{EASE["snappy"]}"}}', R3(t))
    tl.to(card, f'{{boxShadow: "{HAIRLINE}{soft_shadow(RESTING_ELEVATION)}", duration: {d}, ease: "{EASE["out"]}"}}', R3(t))
    seat = R3(t + d * 0.45)                                  # contact: most of the drop is done
    tl.to(card, f'{{scale: {PRESS}, duration: {PRESS_D}, ease: "power2.out"}}', seat)
    tl.to(card, f'{{scale: 1, duration: {R3(PRESS_D * 1.6)}, ease: "power2.out"}}', R3(seat + PRESS_D))
    if seam:
        tl.fromto(f'#{seam}', '{autoAlpha: 1, scaleX: 0}', f'{{scaleX: 1, duration: {SEAM_D}, ease: "power3.out"}}', seat)
        tl.to(f'#{seam}', f'{{autoAlpha: 0, duration: {SEAM_FADE}, ease: "power1.in"}}', R3(seat + SEAM_D))
    return R3(t + d)


def seam_html(sid, width, colour, radius=10):
    """A 2 px line along a card's bottom edge, feathered at both ends, hidden until ``land`` lights it.
    Inset by the corner radius so the light stays inside the card's rounded edge."""
    return (f'<div id="{sid}" data-layout-allow-overlap="" style="position:absolute;left:{radius}px;width:{width - 2 * radius}px;'
            f'bottom:-1px;height:2px;border-radius:2px;opacity:0;visibility:hidden;transform-origin:50% 50%;'
            f'background:linear-gradient(90deg,transparent,{colour} 18%,{colour} 82%,transparent);'
            f'box-shadow:0 0 7px {colour}"></div>')


def move_card(tl, layer, card, t_lift, t_fly, dx, dy, ring=None, seam=None, d_fly=FLY_D):
    """Lift at ``t_lift``, fly from ``t_fly``, land at the end of the flight. Returns
    (the time the card touches down, the time the move is over)."""
    lift(tl, layer, card, t_lift, ring=ring)
    t_land = fly(tl, layer, card, t_fly, dx, dy, d=d_fly)
    end = land(tl, layer, card, R3(t_land - 0.05), seam=seam)
    return R3(t_land), end
