"""Frisket's series: what every Frisket film shares.

THE PLACE. Frisket makes specimen posters, so its films happen on one: poster stock in ultramarine,
print crop marks in the corners, and behind the window the giant letters "ag" in the style being
tuned, one tone off the ground. They are set in the font the film is tuning and follow its axes: drag
Weight and the wall's letters thicken with the specimen's. Tone on tone keeps the place quieter than
the light, neutral interface, which stays the first thing seen at thumbnail size. Not from the name:
from what the product prints.

TWO WORLDS. `day` (ultramarine) to look in; `plate` (vermilion) to act in, while a style is named.
One takes over the other the way the product changes a letter: a stem, slanted like the style,
gains weight from the button pressed until it fills the frame (`plate_in`), and loses it again to a
hairline over the thing that changed (`plate_out`). The interface floats above both.

THE CAST. One object carries each film: the specimen in Film 1, the phone's headline in Film 2.

THE CAMERA. Interface is seen flat and large. Moves are `rig.glide`; a run of value changes is cut
hard, one shot per value. What a beat is about is kept (`isolate`) and the rest of the window leaves.

THE TYPE. Set in the product's font, and tuned in rather than faded in: each line arrives hairline
and narrow and swells to its weight and width (`tune_in`), the product's own verb. Laid out per film
in its gen.py; the floors (`data-df-type`) are the audit's.

THE CLOSE. The end card is a Frisket poster: paper, the name in blue, a red block with the line.

THE SOUND. A score synthesised here for each film's exact length (`score`): a soft pulse in D minor,
an electric piano on the bar, a bell on each payoff, ducked under every narration clip. It is code,
like the interface sound, so it needs no licence beyond the repo's, and a variant carries it with it.

Written here, beyond the engine, and why:
  world / plate_in / plate_out   a world that is a poster and changes by a stem gaining weight; light.World
                                 draws grounds with lights and a pattern, and floods by a circle
  tune_in / axes_to / slide      type and specimen moved by tweening the font's own axes (CSS custom
                                 properties): the engine has no notion of a variable font
  score                          music synthesised to the film's length and ducked under its narration:
                                 the engine fits a licensed track (`bgm trim`) but writes none
"""
import importlib.util
import math
import os
import wave

import numpy as np

from demofoundry import hf, io, lens, look, polish, stage
from demofoundry.num import R3

_spec = importlib.util.spec_from_file_location('frisket_ui', os.path.join(os.path.dirname(__file__), 'ui.py'))
ui = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ui)
T = ui.T

# LOOK: every colour is a token; Film 1 headline 176 px (900/30 against 150/151), name 250 px / 860 / 62,
# tagline 54 px / 600; interface read at 28 px or more (lens.Frame)
LOOK = look.Look(font=T.font('ui'), grain=.04, key=(T.color('key_top'), T.color('key_side'), T.color('ink')))
CURSOR = stage.cursor_svg(T.color('inverse'), T.color('on_inverse'))
TAGLINE = 'Tune the type you have.'
NARRATION_GAIN_DB = 7.9          # Kokoro af_bella reads at about -24 LUFS; lifted (then limited at -1 dBTP) the film lands near -16
END_HOLD = 1.9                   # after the last word

# the styles the font ships with in My styles, and the one the films make
STYLES = [ui.Style('Body Text', 400, 100, 0, 14), ui.Style('Caption', 520, 88, 0, 9), ui.Style('Display Wide', 760, 140, 0, 120)]
HEADLINE_TIGHT = ui.Style('Headline Tight', 860, 62, -8, 96)
HAIRLINE = ui.Style('hairline', 100, 25, 0, 144)            # where tuned type starts from
SLANT = math.tan(math.radians(8))                           # the stem leans like Headline Tight


# ───────────────────────── the place ─────────────────────────
# HyperFrames reads @font-face only from a composition's own <style>: a face declared only in a linked file is
# invisible to it, and a family Google Fonts also serves is then swapped for Google's static instances, which keep
# the weights and lose the width and slant. So the series declares the font here too, at the kit's copy of it.
def font_face(kit):
    return ('      @font-face{font-family:"Roboto Flex";src:url("' + kit + '/theme/fonts/RobotoFlex.woff2") format("woff2");'
            'font-weight:100 1000;font-stretch:25% 151%;font-style:oblique 0deg 10deg}\n')


WORLD_CSS = (f'      .fr-world{{position:absolute;inset:0;overflow:hidden}}\n'
             f'      .fr-world-g{{position:absolute;left:-60px;top:-330px;font-size:1500px;line-height:1;white-space:nowrap;pointer-events:none}}\n'
             f'      .fr-mk{{position:absolute;width:70px;height:70px}}\n')


def _marks(colour):
    """Print crop marks in the four corners."""
    mk = (f'<path d="M35 0v70M0 35h70" stroke="{colour}" stroke-width="1.5"/>'
          f'<circle cx="35" cy="35" r="16" fill="none" stroke="{colour}" stroke-width="1.5"/>')
    return ''.join(f'<svg class="fr-mk" style="{x};{y}" viewBox="0 0 70 70">{mk}</svg>'
                   for x, y in (('left:40px', 'top:40px'), ('right:40px', 'top:40px'), ('left:40px', 'bottom:40px'), ('right:40px', 'bottom:40px')))


def world(wid, kind, s, z=None, waiting=False):
    """A world: poster stock (``kind`` 'world' or 'plate', a token family), the giant letters ``<wid>-glyph`` in
    style ``s`` one tone off the ground, crop marks. ``waiting``: hidden until ``plate_in``."""
    g, e, gl = (T.color(f'{kind}_ground'), T.color(f'{kind}_edge'), T.color(f'{kind}_glyph'))
    clip = ';clip-path:polygon(-10px 0px, -10px 0px, -10px 1080px, -10px 1080px)' if waiting else ''
    return (f'<div class="fr-world" id="{wid}" data-layout-allow-occlusion="" data-layout-allow-overflow="" '
            f'style="background:radial-gradient(120% 100% at 40% 40%,{g} 0%,{e} 80%){f";z-index:{z}" if z else ""}{clip}">'
            f'<div class="fr-world-g fr-v" id="{wid}-glyph" data-layout-ignore="" style="color:{gl};{ui.axes_style(s)}">ag</div>'
            f'{_marks(T.color("world_mark")) if kind == "world" else ""}</div>')


def _stem(x, w, canvas):
    """A slanted stem ``w`` wide centred on screen x: the clip of a world that takes over."""
    W, H = canvas
    dx = H / 2 * SLANT
    a, b = x - w / 2, x + w / 2
    return f'polygon({R3(a + dx)}px 0px, {R3(b + dx)}px 0px, {R3(b - dx)}px {H}px, {R3(a - dx)}px {H}px)'


def plate_in(tl, wid, t, x, canvas, d=.7):
    """World ``wid`` takes over: a stem at screen x gains weight until it covers the frame. Returns when it does."""
    W, H = canvas
    full = 2 * (max(x, W - x) + H * SLANT) + 40
    tl.fromto(f'#{wid}', f'{{clipPath: "{_stem(x, 2, canvas)}"}}', f'{{clipPath: "{_stem(x, full, canvas)}", duration: {d}, ease: "power3.inOut"}}', t)
    return R3(t + d)


def plate_out(tl, wid, t, x, canvas, d=.6):
    """The way back: the stem loses weight to a hairline at screen x, over what changed."""
    W, H = canvas
    full = 2 * (max(x, W - x) + H * SLANT) + 40
    tl.fromto(f'#{wid}', f'{{clipPath: "{_stem(x, full, canvas)}"}}', f'{{clipPath: "{_stem(x, 0, canvas)}", duration: {d}, ease: "power3.inOut"}}', t)
    return R3(t + d)


# ───────────────────────── the font's axes, moved ─────────────────────────
def _vars(s):
    return ', '.join(f'"--fr-{a.tag}": {R3(s.value(a.tag))}' for a in ui.AXES)


def axes_to(tl, sels, s, t, d, ease='power2.inOut'):
    """Everything ``fr-v`` under ``sels`` moves to style ``s``: the letters change as the axes do."""
    tl.to(sels, f'{{{_vars(s)}, duration: {R3(d)}, ease: "{ease}"}}', t)


def axis_to(tl, sels, tag, v, t, d, ease='power2.inOut'):
    """One axis only, the one being dragged."""
    tl.to(sels, f'{{"--fr-{tag}": {R3(v)}, duration: {R3(d)}, ease: "{ease}"}}', t)


def slide(tl, wid, i, v0, v1, t, d, steps, ease='power2.inOut'):
    """Axis ``i``'s slider from ``v0`` to ``v1``: the knob travels, the fill follows, the value ticks through
    ``steps`` (the values drawn in ``ui.axis_row``), each at the moment the knob passes it."""
    a = ui.AXES[i]
    x0, x1 = ui.track_x(a, v0), ui.track_x(a, v1)
    tl.to(f'#{wid}-knob{i}', f'{{x: {R3(x1 - x0)}, duration: {R3(d)}, ease: "{ease}"}}', t)
    tl.fromto(f'#{wid}-fill{i}', f'{{scaleX: {R3(ui.fill_scale(a, v0), 4)}}}', f'{{scaleX: {R3(ui.fill_scale(a, v1), 4)}, duration: {R3(d)}, ease: "{ease}"}}', t)
    n = len(steps)
    for k in range(1, n):                     # sine-ish spacing: the ease is slow at both ends
        u = (1 - math.cos(math.pi * k / (n - 1))) / 2
        tick(tl, f'{wid}-v{i}', n, k, t + d * u)


def tick(tl, tid, n, k, t):
    """A ``ui.ticker`` shows value ``k`` from ``t``."""
    for j in range(n):
        if j in (k - 1, k) or (k == 0 and j):
            tl.set(f'#{tid}-{j}', f'{{autoAlpha: {1 if j == k else 0}}}', t)


def steps(v0, v1, n=12):
    """Values a dragged number shows on the way, as the product prints them."""
    return [ui.num(v0 + (v1 - v0) * (1 - math.cos(math.pi * k / (n - 1))) / 2) for k in range(n)]


# ───────────────────────── type ─────────────────────────
TYPE_CSS = '      .fr-type{position:absolute;white-space:nowrap;z-index:20;pointer-events:none}\n'


def line(tid, text, x, y, size, s, ink, kind='headline', extra=''):
    """One line of the film's own type, set in the product's font at style ``s``."""
    return (f'<div class="fr-type fr-v" id="{tid}" data-df-type="{kind}" style="left:{R3(x)}px;top:{R3(y)}px;font-size:{size}px;'
            f'line-height:.9;color:{ink};{ui.axes_style(s)}{extra}">{text}</div>')


def tune_in(tl, sel, s, t, d=.9, frm=HAIRLINE):
    """Type tunes itself in: it arrives hairline and narrow and swells to ``s``."""
    tl.init(sel, f'{{autoAlpha: 0, {_vars(frm)}}}')
    tl.set(sel, '{autoAlpha: 1}', t)
    tl.to(sel, f'{{{_vars(s)}, duration: {d}, ease: "expo.out"}}', t)


def tune_out(tl, sel, t, d=.45):
    """And back to a hairline, gone."""
    tl.to(sel, f'{{{_vars(HAIRLINE)}, duration: {d}, ease: "power3.in"}}', t)
    tl.set(sel, '{autoAlpha: 0}', R3(t + d))


# ───────────────────────── the score ─────────────────────────
SR = 44100
BPM = 96
# D minor: Dm9, Bbmaj7, Gm9, A7sus4, one a bar (MIDI notes)
CHORDS = [(50, 53, 57, 60, 64), (46, 50, 53, 57, 62), (43, 46, 50, 53, 57), (45, 50, 52, 55, 62)]


def _hz(m): return 440 * 2 ** ((m - 69) / 12)


def _lowpass(x, cutoff):
    """A gentle low-pass in the frequency domain: no per-sample loop."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / cutoff) ** 4), len(x))


def _note(f, d, attack, decay, kind):
    n = int(d * SR)
    t = np.arange(n) / SR
    env = np.minimum(t / attack, 1) * np.exp(-t / decay)
    if kind == 'piano':                       # a soft electric piano: FM with a decaying index
        mod = np.sin(2 * np.pi * f * 2 * t) * 1.6 * np.exp(-t / .35)
        return np.sin(2 * np.pi * f * t + mod) * env
    if kind == 'bell':
        mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.4 * np.exp(-t / .5)
        return np.sin(2 * np.pi * f * t + mod) * env
    if kind == 'bass':
        return np.tanh(1.6 * np.sin(2 * np.pi * f * t)) * env
    if kind == 'pulse':                       # a soft low thump, falling in pitch
        ph = 2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-t / .03))) / SR
        return np.sin(ph) * env
    raise ValueError(kind)


def _add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i]


def score(path, total, speech, hits=()):
    """Write the film's music to ``path``: ``total`` seconds, ducked under ``speech`` ([(start, end)]),
    a bell on each of ``hits``. Deterministic: the same film writes the same file."""
    n = int(total * SR)
    beat = 60 / BPM
    keys, low, perc = np.zeros(n), np.zeros(n), np.zeros(n)
    noise = np.random.default_rng(7).standard_normal(int(.05 * SR))
    hat = np.diff(noise, prepend=0) * np.exp(-np.arange(len(noise)) / SR / .012)
    for b in range(int(total / beat) + 1):
        t = b * beat
        chord = CHORDS[(b // 4) % len(CHORDS)]
        if b % 4 in (0, 2):
            _add(low, _note(_hz(chord[0] - 12), beat * 1.9, .01, .5, 'bass') * .55, t)
            _add(low, _note(52, .4, .002, .12, 'pulse') * .7, t)
        if b % 4 == 0:
            for m in chord[1:]:
                _add(keys, _note(_hz(m + 12), beat * 4, .006, 1.1, 'piano') * .16, t)
        if b % 4 == 2:                        # an answer on the third beat, the top two notes
            for m in chord[-2:]:
                _add(keys, _note(_hz(m + 12), beat * 2, .006, .6, 'piano') * .11, t + beat / 2)
        for h in (0, .5):
            _add(perc, hat * (.05 if h else .03), t + h * beat)
    for t in hits:
        _add(keys, _note(_hz(74), 2.5, .004, .9, 'bell') * .3, t)
        _add(keys, _note(_hz(81), 2.0, .004, .7, 'bell') * .16, t + .09)
    mix = _lowpass(keys, 3800) + _lowpass(low, 900) + perc
    # duck under the voice: the narration always sits on top
    g = np.ones(n)
    for a, b in speech:
        g[int(a * SR):int(b * SR)] = .42
    k = int(.18 * SR)
    g = np.convolve(g, np.ones(k) / k, mode='same')
    fade = np.minimum(1, np.minimum(np.arange(n) / (1.0 * SR), (n - np.arange(n)) / (2.2 * SR)))
    mix *= g * fade
    mix /= np.max(np.abs(mix)) or 1
    mix *= 10 ** (-3 / 20)
    left = mix
    right = np.concatenate([np.zeros(int(.011 * SR)), mix])[:n]          # a little width
    st = np.stack([left, .82 * right + .18 * left], axis=1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(st, -1, 1) * 32767).astype('<i2').tobytes())


# where each part of the window comes in from when it builds or comes back
ENTER_FROM = {'frame': 'scale: .97, transformOrigin: "50% 50%"', 'top': 'y: -40', 'side': 'x: -70', 'insp': 'x: 70', 'canvas': 'y: 40'}


# ───────────────────────── the series ─────────────────────────
class Series:
    """The series for one format: framing rules, worlds, the window's assembly, the closing, the writer."""

    def __init__(self, studio, cues):
        self.studio, self.cues = studio, cues
        self.total = round(cues.end[cues.clips()[-1]['clip']] + END_HOLD, 2)
        W, H = self.canvas = studio.canvas
        self.rules = lens.Frame(canvas=studio.canvas, min_text=28, safe=.05, max_zoom=4.2)
        self.wide = lens.frame(ui.win_rect(), self.rules, fill=.96)              # the whole window

    def frame(self, boxes, text=None, **kw):
        return lens.frame(boxes, self.rules, text=text, **kw)

    def cursor(self, tl, rig):
        cur = stage.Cursor(tl, rig, size=T.size('cursor'))
        cur.init_state()
        return cur

    # ── the window comes apart and together ──
    def rise(self, tl, sel, t, dy=90, d=.9):
        """Something solid arrives from below: opaque at once, then it settles. A slow fade would show the world through it."""
        tl.enter(sel, f'{{autoAlpha: 0, y: {dy}}}', '{autoAlpha: 1, duration: .1, ease: "none"}', t)
        tl.fromto(sel, f'{{y: {dy}}}', f'{{y: 0, duration: {d}, ease: "expo.out"}}', t)

    def hide(self, tl, wid, parts):
        for p in parts:
            tl.init(f'#{wid}-{p}', '{autoAlpha: 0}')

    def assemble(self, tl, t, wid='w', parts=('frame', 'top', 'side', 'insp')):
        """The window builds around what is on screen: the frame, then each panel slides in from its own edge."""
        for k, p in enumerate(parts):
            tl.init(f'#{wid}-{p}', '{autoAlpha: 0}')
            self.arrive(tl, f'#{wid}-{p}', ENTER_FROM[p], R3(t + k * .07), .7)

    def isolate(self, tl, t, parts, wid='w', d=.08):
        """Window parts leave so what a beat is about stays alone. Quickly: a half-clear panel over a change of world is mud."""
        for p in parts:
            tl.to(f'#{wid}-{p}', f'{{autoAlpha: 0, duration: {d}, ease: "power1.in"}}', t)

    def rejoin(self, tl, t, parts, wid='w'):
        """What ``isolate`` sent away slides back in from its own edge, as in ``assemble``."""
        for k, p in enumerate(parts):
            self.arrive(tl, f'#{wid}-{p}', ENTER_FROM[p], R3(t + k * .05), .5)

    def arrive(self, tl, sel, frm, t, d):
        """A solid thing comes in from ``frm`` (x, y, scale): opaque at once, then it settles. A slow fade
        would show the world through it, half-clear: mud."""
        tl.fromto(sel, '{autoAlpha: 0}', '{autoAlpha: 1, duration: .1, ease: "none"}', t)
        tl.fromto(sel, f'{{{frm}}}', f'{{x: 0, y: 0, scale: 1, duration: {d}, ease: "expo.out"}}', t)

    def click(self, tl, cur, snd, t, x, y, d=.45, enter=False):
        """The pointer goes to window point (x, y) and clicks on arrival, at ``t``."""
        if enter:
            cur.enter(R3(t - d), x, y, d)
        else:
            cur.to(R3(t - d), x, y, d)
        cur.click(t)
        snd.at(t, 'click', .5)

    def toast_at(self, tl, sel, t, t_out, x=None, y=None, scale=2):
        """A toast in screen space, centred on ``x`` (default the middle) in the bottom band; its 15 px text reads at 30 px."""
        tl.init(sel, f'{{xPercent: -50, left: {x or self.canvas[0] / 2}, top: {y or self.canvas[1] - 150}, scale: {scale}, transformOrigin: "50% 50%", zIndex: 22, autoAlpha: 0}}')
        tl.enter(sel, '{autoAlpha: 0, y: 60}', '{autoAlpha: 1, y: 0, duration: .5, ease: "expo.out"}', t)
        if t_out:
            tl.to(sel, f'{{autoAlpha: 0, y: 30, duration: {polish.exit_duration(.5)}, ease: "{polish.ROLE["exit"]}"}}', t_out)

    # ── the closing: a Frisket poster ──
    def closing(self, tl, t, x, name_at, tag_at):
        """The last click becomes a stem that fills the frame with paper; the name tunes in, in blue, and a red
        block rises under it with the line, the g cut out of it: the end card is a poster Frisket would print."""
        W, H = self.canvas
        t_full = plate_in(tl, 'close', t, x, self.canvas, d=.75)
        tl.set('#es-cam', '{autoAlpha: 0}', t_full)                          # covered for good
        tl.enter('#end-block', '{yPercent: 100}', '{yPercent: 0, duration: .8, ease: "expo.out"}', R3(max(t_full - .2, name_at - .5)))
        tl.enter('#end-g', '{yPercent: 40}', '{yPercent: 0, duration: 1, ease: "expo.out"}', R3(max(t_full, name_at - .35)))
        tune_in(tl, '#end-name', HEADLINE_TIGHT, R3(name_at - .1), d=1.1)
        tl.enter('#end-tag', '{autoAlpha: 0, y: 30}', '{autoAlpha: 1, y: 0, duration: .6, ease: "expo.out"}', R3(tag_at - .08))
        block = round(H * .36)
        return (f'<div class="fr-world" id="close" data-layout-ignore="" style="z-index:21;background:{T.color("poster_paper")};clip-path:{_stem(-10, 0, self.canvas)}">'
                f'<div id="end-block" style="position:absolute;left:0;right:0;bottom:0;height:{block}px;overflow:hidden;background:{T.color("poster_red")}">'
                f'<div class="fr-v" id="end-g" style="position:absolute;right:60px;top:-560px;font-size:1100px;line-height:1;color:{T.color("poster_paper")};{ui.axes_style(HEADLINE_TIGHT)}">g</div></div>'
                + line('end-name', T.text('app'), 110, H * .14, 300, HEADLINE_TIGHT, T.color('poster_blue'), 'name')
                + line('end-tag', TAGLINE, 116, H - block + 80, 60, ui.Style('tag', 640, 100, 0, 48), T.color('poster_ink'), 'headline')
                + '</div>')

    def write(self, slug, rig, tl, world_html, over, style, clips, kit, sound=None, hits=(), back=''):
        """Write the story composition, the score and index.html into the format's project."""
        studio, total = self.studio, self.total
        root = studio.out
        css = f'''
      #root{{position:absolute;inset:0;width:{studio.canvas[0]}px;height:{studio.canvas[1]}px;overflow:hidden}}
{font_face(kit)}{rig.css()}{look.css(LOOK)}{WORLD_CSS}{TYPE_CSS}{style}{stage.cursor_css(T.size("cursor"))}'''
        init_js, tl_js = tl.script()
        body = rig.html(world_html, back=back, front=over + look.finish())
        script = f'''{init_js}
      const tl = gsap.timeline({{ paused: true }});
      {tl_js}'''
        io.write(root, 'compositions/frames/01-story.html',
                 hf.composition_html('story', total, f'      <div class="clip" id="story-clip" data-start="0" data-duration="{total}">{body}</div>',
                                     style=css, script=script, links=[f'{kit}/theme/base.css', f'{kit}/css/tokens.css', f'{kit}/css/frisket.css'], canvas=studio.canvas))
        speech = [(c['start'], c['start'] + c['dur']) for c in clips]
        score(os.path.join(root, 'assets', 'score', 'score.wav'), total, speech, hits)
        io.write(root, 'index.html', hf.index_html(
            slug, total, [('scene-story', 'story', 'compositions/frames/01-story.html', 0, total)],
            clips, 'voice/final/clips', T.color('world_edge'), vo_bus=studio.mix['vo_bus'], bgm_vol=studio.mix['bgm_vol'],
            bgm='assets/score/score.wav', canvas=studio.canvas, vo_chain=hf.gain_limiter(NARRATION_GAIN_DB),
            extra_audio=sound.write(root) if sound else ()))
