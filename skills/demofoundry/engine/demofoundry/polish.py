"""Finish that makes rebuilt UI feel physical: named eases and elevation-aware shadows.

Tuned values, not suggestions: they come from films whose motion was judged frame by
frame (video-shotcraft's ``Polish.tsx``, Apache-2.0). Use them instead of writing a new
ease or shadow per beat; a film that mixes ten hand-picked eases reads as unsteady.

  EASE['snappy']        entrances, a push that lands          (strong ease-out)
  EASE['out']           secondary things entering, following  (softer ease-out)
  EASE['smooth']        swaps, camera pans                    (symmetric in-out)
  EASE['swift']         general moves: quick start, soft land
  EASE['exit']          leaving, thrown off screen            (strong ease-in)
  EASE['anticip']       a pull-back before a big move
  EASE['overshoot']     pops and seats: passes ~8% and settles

  ROLE['enter' | 'move' | 'exit']   the ease for what a motion does (HyperFrames motion.md):
                           arrivals decelerate long, camera and position moves ease both
                           ends, departures accelerate away
  exit_duration(d)         a departure is 40-50% shorter than the arrival it mirrors
  overlap(start, d)        when the next thing starts: 40% into this one, never after it ends
  stagger(n, start, gap)   evenly spaced starts (words 0.06-0.12 s, list items 0.04-0.08 s);
                           for things pouring in use recipes.accelerating

  soft_shadow(elevation)   two layers: a small contact shadow that fades as the thing rises,
                           and a wide ambient one that grows. 0 flat, 4 a resting card,
                           16 hovering, 48+ in flight. Tween between two values to lift or land.
"""
from .tokens import hex_rgb

EASE = {
    'snappy': 'expo.out',
    'out': 'power4.out',
    'smooth': 'power3.inOut',
    'swift': 'power2.inOut',
    'exit': 'power4.in',
    'anticip': 'back.in(1.4)',
    'overshoot': 'back.out(1.6)',
}

ROLE = {'enter': 'expo.out', 'move': 'power2.inOut', 'exit': 'power3.in'}
EXIT_SHARE = 0.55


def exit_duration(enter_d):
    """The departure that mirrors an arrival of ``enter_d`` seconds."""
    return round(enter_d * EXIT_SHARE, 3)


def overlap(start, d, share=0.4):
    """Start of the next motion: ``share`` of the way through one that starts at ``start`` and
    lasts ``d``. Strictly one after another reads mechanical; all at once reads cheap."""
    return round(start + d * share, 3)


def stagger(n, start, gap=0.06):
    """``n`` evenly spaced start times."""
    return [round(start + k * gap, 3) for k in range(n)]


def soft_shadow(elevation, colour='#10121a', strength=1.0):
    """CSS ``box-shadow`` for something ``elevation`` px above its surface."""
    e = max(0.0, float(elevation))
    c = hex_rgb(colour)
    r1 = lambda x: round(x, 1)
    contact = 0.12 * strength / (1 + e / 24)
    ambient = (0.08 + min(e, 64) / 64 * 0.22) * strength
    return (f'0 {r1(0.5 + e * 0.06)}px {r1(1 + e * 0.18)}px rgba({c},{contact:.3f}), '
            f'0 {r1(e * 0.55)}px {r1(e * 1.3)}px {r1(-e * 0.22)}px rgba({c},{ambient:.3f})')
