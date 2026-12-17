"""Frisket: a made-up variable-font tool, the worked example.

You load a variable font, drag its axes (weight, width, slant, optical size) and the specimen
changes as you drag; you keep a setting as a named style of your own; you test it in real
layouts and catch overflow; one click exports a specimen poster.

Components return markup and are marked ``@component``: ``df kit map`` lists them with the
states of ``map.json`` that show them. Geometry functions return world boxes (x, y, w, h) in
1x px, window-relative, so a film frames, points at and flies any part without measuring a
screenshot. Child ids are ``<instance id>-<part>``.

Every colour, size and label comes from ``tokens.json`` (the CSS reads the same values).
The window is built from separate parts (frame, top bar, sidebar, canvas, inspector), each its
own layer, so a film can take it apart and keep only what a beat is about.

Type that follows the axes: anything set in the font being tuned carries the class ``fr-v`` and
reads four custom properties, ``--fr-wght``, ``--fr-wdth``, ``--fr-slnt``, ``--fr-opsz``, from the
nearest element that sets them (``axes_style``). A film moves an axis by tweening the property:
every letter under it changes with it, as the product does while you drag.
"""
from dataclasses import dataclass
import os

from demofoundry import tokens
from demofoundry.num import R3
from demofoundry.productmap import component

T = tokens.load(os.path.dirname(os.path.abspath(__file__)))
_s = T.size

# ───────────────────────── the font's axes ─────────────────────────
FONT = 'Roboto Flex'           # the font loaded in every film: OFL, kit/theme/fonts/


@dataclass(frozen=True)
class Axis:
    tag: str
    label: str                 # a text token
    lo: float
    hi: float
    default: float


AXES = (Axis('wght', 'weight', 100, 1000, 400), Axis('wdth', 'width', 25, 151, 100),
        Axis('slnt', 'slant', -10, 0, 0), Axis('opsz', 'opsz', 8, 144, 14))
AX = {a.tag: i for i, a in enumerate(AXES)}


@dataclass(frozen=True)
class Style:
    name: str
    wght: float = 400
    wdth: float = 100
    slnt: float = 0
    opsz: float = 14

    def value(self, tag): return getattr(self, tag)


DEFAULT = Style('Regular')


def num(v):
    """An axis value as the product prints it: whole numbers, a real minus sign."""
    v = round(v)
    return f'−{-v}' if v < 0 else str(v)


def axes_style(s):
    """The four custom properties that set ``s`` on everything ``fr-v`` under an element."""
    return ';'.join(f'--fr-{a.tag}:{R3(s.value(a.tag))}' for a in AXES)


def numbers(s):
    """``860 · 62 · −8 · 96``: a style's four values in the order of the axes."""
    return ' · '.join(num(s.value(a.tag)) for a in AXES)


def css_line(s):
    return ', '.join(f'"{a.tag}" {num(s.value(a.tag))}' for a in AXES)


# ───────────────────────── geometry (window-relative) ─────────────────────────
WIN_W, WIN_H, TOP_H = _s('win_w'), _s('win_h'), _s('top_h')
SIDE_W, INSP_W, PAD = _s('side_w'), _s('insp_w'), _s('pad')
CANVAS_X, CANVAS_W = SIDE_W, WIN_W - SIDE_W - _s('insp_w')
INSP_X = WIN_W - INSP_W
AXIS_H, TRACK_W = _s('axis_h'), _s('track_w')
STYLE_H, STYLE_GAP = _s('style_h'), _s('style_gap')
TEXT_UI, TEXT_SMALL = _s('text_ui'), _s('text_small')
HERO = _s('hero')
BTN_H = 40

# top bar: mark and name at the left, the two views centred over the canvas, export at the right
EXPORT_W = 156
EXPORT = (WIN_W - 16 - EXPORT_W, (TOP_H - 36) / 2, EXPORT_W, 36)
TAB_W = 108
TABS = {'specimen': (CANVAS_X + CANVAS_W / 2 - TAB_W, 9, TAB_W, 34), 'layouts': (CANVAS_X + CANVAS_W / 2, 9, TAB_W, 34)}

# inspector: the header, four axis rows, Save as style, the CSS line
INSP_HEAD = 60
AXES_Y = TOP_H + INSP_HEAD
SAVE = (INSP_X + PAD, AXES_Y + len(AXES) * AXIS_H + 18, TRACK_W, BTN_H)
CSS_Y = SAVE[1] + BTN_H + 28


def axis_rect(i):
    """One axis row: its label, value and slider."""
    return (INSP_X, AXES_Y + i * AXIS_H, INSP_W, AXIS_H)


def track_x(axis, v):
    """Window x of the slider's knob at value ``v``."""
    return INSP_X + PAD + TRACK_W * (v - axis.lo) / (axis.hi - axis.lo)


def fill_origin(axis):
    """Where an axis's fill starts on its track: 0, or the right end for slant, which rests at 0 = its maximum."""
    return TRACK_W * (0 - axis.lo) / (axis.hi - axis.lo) if axis.lo < 0 else 0


def fill_scale(axis, v):
    """The fill is the whole track, scaled from ``fill_origin`` (a transform, so a film can tween it smoothly)."""
    return abs(track_x(axis, v) - INSP_X - PAD - fill_origin(axis)) / TRACK_W


TRACK_DY = 62                     # the track's centre below the row's top: label line 22 + 40


def knob(i, v):
    """Window point of axis ``i``'s knob at value ``v``: where a hand drags it."""
    return (track_x(AXES[i], v), AXES_Y + i * AXIS_H + TRACK_DY)


VALUE_W = 72


def value_rect(i):
    """The number field of axis ``i``."""
    return (WIN_W - PAD - VALUE_W, AXES_Y + i * AXIS_H + 6, VALUE_W, 32)


def insp_rect(): return (INSP_X, TOP_H, INSP_W, WIN_H - TOP_H)
def axes_rect(): return (INSP_X, AXES_Y - 8, INSP_W, len(AXES) * AXIS_H + 8)


# sidebar: the font, then My styles
FONT_CARD = (16, TOP_H + 44, SIDE_W - 32, 76)
STYLES_Y = FONT_CARD[1] + FONT_CARD[3] + 56


def style_rect(k):
    """Row ``k`` of My styles."""
    return (12, STYLES_Y + k * (STYLE_H + STYLE_GAP), SIDE_W - 24, STYLE_H)


def styles_rect(n): return (0, STYLES_Y - 40, SIDE_W, 40 + n * (STYLE_H + STYLE_GAP))


# canvas: a well, and in it the specimen sheet
SHEET = (CANVAS_X + _s('sheet_x'), TOP_H + _s('sheet_y'), CANVAS_W - 2 * _s('sheet_x'), WIN_H - TOP_H - 2 * _s('sheet_y'))
SHEET_PAD = _s('sheet_pad')
HERO_Y = SHEET[1] + 76
HERO_LINES = ('Hamburg', 'efonstiv')           # the type designer's test word, broken where specimens break it
HERO_RECT = (SHEET[0] + SHEET_PAD, HERO_Y, SHEET[2] - 2 * SHEET_PAD, round(HERO * .98 * len(HERO_LINES)))


def canvas_rect(): return (CANVAS_X, TOP_H, CANVAS_W, WIN_H - TOP_H)
def win_rect(): return (0, 0, WIN_W, WIN_H)


# ───────────────────────── drawings ─────────────────────────
ICONS = {
    'sliders': '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2.2"/><circle cx="10" cy="17" r="2.2"/>',
    'export': '<path d="M12 4v11"/><path d="M7.5 8.5L12 4l4.5 4.5"/><path d="M5 14v5h14v-5"/>',
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'warn': '<path d="M12 4l9 16H3z"/><path d="M12 10v4.5M12 17.4v.2"/>',
    'file': '<path d="M6 3h8l5 5v13H6z"/><path d="M14 3v5h5"/>',
    'phone': '<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M11 18h2"/>',
    'web': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9h18"/>',
    'poster': '<rect x="6" y="3" width="12" height="18" rx="1"/><path d="M9 8h6M9 11h4"/>',
}


@component
def icon(name):
    """One of the interface's line icons by name (``ICONS``)."""
    return f'<svg class="fr-ic" viewBox="0 0 24 24">{ICONS[name]}</svg>'


@component
def mark(size, mid='fr-mark'):
    """Frisket's mark: a lowercase f whose crossbar is a slider, its knob in the accent. ``<mid>-knob``."""
    return (f'<svg class="fr-mark" id="{mid}" width="{size}" height="{size}" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="{T.var("inverse")}"/>'
            f'<path d="M13 26V11.5A4.5 4.5 0 0 1 17.5 7H21M8.5 15h15" fill="none" stroke="{T.var("on_inverse")}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<circle id="{mid}-knob" cx="20" cy="15" r="3.6" fill="{T.var("accent")}"/></svg>')


def ticker(tid, values, cls='fr-tick'):
    """A number that changes while a film drags: each value drawn once, in one cell, the first showing.
    ``<tid>-<k>`` is value ``k``; a film switches them with ``tl.set``."""
    cells = ''.join(f'<span id="{tid}-{k}"{" style=visibility:hidden" if k else ""}>{v}</span>' for k, v in enumerate(values))
    return f'<span class="{cls}" id="{tid}">{cells}</span>'


# ───────────────────────── parts of the window ─────────────────────────
@component
def top(wid, view='specimen'):
    """The top bar (``<wid>-top``): mark and name, the two views (``-tab-specimen``, ``-tab-layouts``),
    the export button (``-export``), whose words follow the view."""
    tabs = ''.join(f'<span class="fr-tab{" is-on" if v == view else ""}" id="{wid}-tab-{v}">{T.text(v)}</span>' for v in ('specimen', 'layouts'))
    label = T.text('export_poster' if view == 'specimen' else 'export_proofs')
    return (f'<div class="fr-part fr-top" id="{wid}-top"><div class="fr-app">{mark(26, f"{wid}-mark")}{T.text("app")}'
            f'<span class="fr-crumb">/ {FONT}</span></div>'
            f'<div class="fr-tabs">{tabs}</div>'
            f'<button class="fr-btn is-pri fr-export" id="{wid}-export">{icon("export")}<span id="{wid}-export-l">{label}</span></button></div>')


@component
def style_row(rid, s, on=False, states=()):
    """A row of My styles: a sample set in the style (``-ag``), its name and its four numbers (``-n``, a ``ticker``
    of ``states`` when a film changes the style)."""
    nums = ticker(f'{rid}-n', [numbers(x) for x in states]) if states else numbers(s)
    return (f'<div class="fr-style{" is-on" if on else ""}" id="{rid}"><span class="fr-ag fr-v" id="{rid}-ag" style="{axes_style(s)}">Ag</span>'
            f'<span class="fr-style-t"><b>{s.name}</b><i>{nums}</i></span></div>')


@component
def sidebar(wid, styles, on=None, skip=(), states=()):
    """The left panel (``<wid>-side``), under the top bar: the loaded font, then My styles (rows ``<wid>-st<k>``).
    ``skip``: rows a film draws on its own (one that arrives)."""
    rows = ''.join(f'<div class="fr-slot" style="top:{R3(style_rect(k)[1] - TOP_H)}px">{style_row(f"{wid}-st{k}", s, s.name == on, states if s.name == on else ())}</div>'
                   for k, s in enumerate(styles) if k not in skip)
    return (f'<div class="fr-part fr-side" id="{wid}-side">'
            f'<div class="fr-sec" style="top:16px">Font</div>'
            f'<div class="fr-font" style="top:{FONT_CARD[1] - TOP_H}px"><span class="fr-font-ag fr-v" style="{axes_style(DEFAULT)}">Aa</span>'
            f'<span><b>{FONT}</b><i>Variable · {len(AXES)} axes</i></span></div>'
            f'<div class="fr-sec" style="top:{STYLES_Y - 34 - TOP_H}px">{T.text("my_styles")}</div>{rows}</div>')


@component
def axis_row(wid, i, value, steps=None):
    """Axis ``i`` (``<wid>-ax<i>``): label, tag, the value (a ``ticker`` of ``steps`` when a film drags it),
    the slider: track, fill (``-fill<i>``), knob (``-knob<i>``)."""
    a = AXES[i]
    x = track_x(a, value) - INSP_X - PAD
    x0 = fill_origin(a)
    val = ticker(f'{wid}-v{i}', steps or [num(value)])
    return (f'<div class="fr-axis" id="{wid}-ax{i}" style="top:{i * AXIS_H}px">'
            f'<div class="fr-axis-h"><b>{T.text(a.label)}</b><i>{a.tag}</i><span class="fr-val" id="{wid}-val{i}">{val}</span></div>'
            f'<div class="fr-track"><span class="fr-fill" id="{wid}-fill{i}" style="transform-origin:{R3(x0)}px 50%;transform:scaleX({R3(fill_scale(a, value), 4)})"></span>'
            f'<span class="fr-knob" id="{wid}-knob{i}" style="left:{R3(x)}px"></span></div>'
            f'<div class="fr-range"><span>{num(a.lo)}</span><span>{num(a.hi)}</span></div></div>')


@component
def inspector(wid, s, name=None, edited=False, steps=None, button='save_style', states=()):
    """The right panel (``<wid>-insp``): Axes, four ``axis_row``s, the button (``-save``), the CSS it makes (``-css``).
    ``name``: the style being edited, shown in the header; ``steps``: {axis index: [values]} a film drags through;
    ``states``: the styles the CSS line steps through (a ``ticker``, ``-cssv``)."""
    steps = steps or {}
    dot = f'<em id="{wid}-edited"></em>' if edited else ''
    head = f'<span class="fr-insp-name">{name}{dot}</span>' if name else ''
    rows = ''.join(axis_row(wid, i, s.value(a.tag), steps.get(i)) for i, a in enumerate(AXES))
    return (f'<div class="fr-part fr-insp" id="{wid}-insp"><div class="fr-insp-h">{icon("sliders")}<b>{T.text("axes")}</b>{head}</div>'
            f'<div class="fr-axes" style="top:{INSP_HEAD}px">{rows}</div>'
            f'<button class="fr-btn fr-save" id="{wid}-save" style="top:{SAVE[1] - TOP_H}px">{icon("plus")}<span>{T.text(button)}</span></button>'
            f'<div class="fr-css" id="{wid}-css" style="top:{CSS_Y - TOP_H}px"><i>CSS</i>font-variation-settings:<br>'
            f'{ticker(f"{wid}-cssv", [css_line(x) + ";" for x in states], "fr-tick fr-cssv") if states else css_line(s) + ";"}</div></div>')


@component
def specimen(wid, s, size_label=None, states=()):
    """The canvas in Specimen view (``<wid>-canvas``): the sheet (``-sheet``) with the test word, a pangram and the
    glyph strip, every letter ``fr-v`` under ``-sheet``, so a film moves the axes there. ``-meta`` tells the values
    (a ``ticker`` of ``states`` when the film steps through styles)."""
    hero = ''.join(f'<div class="fr-hero-l" id="{wid}-hl{k}">{line}</div>' for k, line in enumerate(HERO_LINES))
    return (f'<div class="fr-part fr-canvas" id="{wid}-canvas"><div class="fr-sheet fr-v" id="{wid}-sheet" style="{axes_style(s)}">'
            f'<div class="fr-meta"><span>{size_label or f"{HERO} px"} · {FONT}</span><span class="fr-meta-v">{ticker(f"{wid}-meta", [numbers(x) for x in states]) if states else numbers(s)}</span></div>'
            f'<div class="fr-hero" id="{wid}-hero">{hero}</div>'
            f'<p class="fr-para">Sphinx of black quartz, judge my vow. Five boxing wizards jump quickly over the lazy dog by the river at night.</p>'
            f'<div class="fr-glyphs">ABCDEFGHIJK abcdefghijk 0123456789 &amp;?!</div></div></div>')


PARTS = ('frame', 'top', 'side', 'canvas', 'insp')


@component
def window(wid, s, styles, on=None, name=None, steps=None, skip_styles=(), view='specimen', canvas=None, button='save_style', edited=False, states=()):
    """The whole app at the world's origin, as separate layers (``PARTS``). ``s``: the axes now;
    ``canvas``: markup for the canvas instead of the specimen (the Layouts view); ``states``: the styles the
    film steps through, for the numbers that tell them (specimen, CSS line, the style's row)."""
    return (f'<div class="fr-win fr-ui" id="{wid}" data-layout-allow-overflow="">'
            f'<div class="fr-part fr-frame" id="{wid}-frame"></div>{top(wid, view)}{sidebar(wid, styles, on, skip_styles, states)}'
            f'{canvas if canvas is not None else specimen(wid, s, states=states)}{inspector(wid, s, name, edited, steps, button, states)}</div>')


# ───────────────────────── New style ─────────────────────────
POP_W = _s('pop_w')
POP_H = 214
POP = (INSP_X + (INSP_W - POP_W) / 2, SAVE[1] + BTN_H + 10, POP_W, POP_H)
NAME_FIELD = (POP[0] + 20, POP[1] + 52, POP_W - 40, 44)
POP_SAVE = (POP[0] + POP_W - 20 - 92, POP[1] + POP_H - 20 - BTN_H, 92, BTN_H)


@component
def new_style(pid, s, typed_html, x=0, y=0):
    """The New style popover: the name field (``-field``, typing in ``typed_html``), a sample with its numbers,
    Cancel and Save (``-ok``). Anchored under Save as style."""
    return (f'<div class="fr-pop fr-ui" id="{pid}" style="left:{R3(x)}px;top:{R3(y)}px" data-layout-allow-overlap="">'
            f'<div class="fr-pop-h">{T.text("new_style")}</div>'
            f'<div class="fr-field" id="{pid}-field">{typed_html}</div>'
            f'<div class="fr-pop-s"><span class="fr-ag fr-v" style="{axes_style(s)}">Ag</span><i>{numbers(s)}</i></div>'
            f'<div class="fr-pop-f"><button class="fr-btn">{T.text("cancel")}</button><button class="fr-btn is-pri" id="{pid}-ok">{T.text("save")}</button></div></div>')


@component
def toast(tid, html, kind='ok'):
    """A confirmation at the bottom of the window: a check (or a file) and one line."""
    return (f'<div class="fr-toast fr-ui" id="{tid}" data-layout-allow-overlap="">{icon("check" if kind == "ok" else "file")}<span>{html}</span></div>')


# ───────────────────────── the poster Export poster makes ─────────────────────────
POSTER_W, POSTER_H = _s('poster_w'), _s('poster_h')




@component
def poster(pid, s, x=0, y=0, size=150):
    """The specimen poster Export poster writes, a two-colour print: paper above, the style's name in blue and its
    four axes printed as the sliders that set them (a hairline, a dot at the value, the number); a red block below,
    a giant g cut out of it in paper, the alphabet on it. Parts ``-name``, ``-axes`` (rows ``-a<i>``), ``-block``, ``-big``.
    ``size``: the name's size, smaller for a wide style."""
    name = '<br>'.join(s.name.split())
    rows = ''.join(f'<div class="fr-pa" id="{pid}-a{i}"><span>{T.text(a.label)}</span><span>{num(s.value(a.tag))}</span>'
                   f'<i></i><b style="left:{R3(100 * (s.value(a.tag) - a.lo) / (a.hi - a.lo))}%"></b></div>' for i, a in enumerate(AXES))
    # the giant g is cropped by the block on purpose; the poster sits beside the window, in the world
    return (f'<div class="fr-poster fr-v" id="{pid}" data-layout-allow-overflow="" style="left:{R3(x)}px;top:{R3(y)}px;{axes_style(s)}">'
            f'<div class="fr-poster-head"><span>{T.text("app")} Specimen</span><span>{FONT}</span></div>'
            f'<div class="fr-poster-name fr-v" id="{pid}-name" style="font-size:{size}px">{name}</div>'
            f'<div class="fr-poster-axes" id="{pid}-axes">{rows}</div>'
            f'<div class="fr-poster-block" id="{pid}-block"><div class="fr-poster-big" id="{pid}-big" data-layout-allow-overflow="">g</div>'
            f'<div class="fr-poster-abc">ABCDEFGHIJKLM<br>abcdefghijklm<br>0123456789</div><div class="fr-poster-no">No. 04</div></div></div>')


# ───────────────────────── Layouts ─────────────────────────
LAYOUTS = ('web', 'phone', 'poster')
CHIP_W, CHIP_H, CHIP_GAP = 236, 54, 12
CHIPS_Y = TOP_H + 24


def chip_rect(k):
    x0 = CANVAS_X + (CANVAS_W - 3 * CHIP_W - 2 * CHIP_GAP) / 2
    return (x0 + k * (CHIP_W + CHIP_GAP), CHIPS_Y, CHIP_W, CHIP_H)


STAGE_Y = CHIPS_Y + CHIP_H + 22
STAGE = (CANVAS_X + 24, STAGE_Y, CANVAS_W - 48, WIN_H - STAGE_Y - 24)
PHONE_W, PHONE_PAD, PHONE_HEAD = _s('phone_w'), _s('phone_pad'), _s('phone_head')
PHONE_H = STAGE[3] - 40
PHONE = (STAGE[0] + STAGE[2] - PHONE_W - 48, STAGE[1] + 20, PHONE_W, PHONE_H)      # beside the inspector: the fix and its slider in one shot
PHONE_COL = PHONE_W - 2 * PHONE_PAD
PHONE_HEAD_Y = PHONE[1] + 116                    # first line of the headline


def phone_line(k):
    """Line ``k`` of the phone's headline: the column it must fit."""
    return (PHONE[0] + PHONE_PAD, PHONE_HEAD_Y + k * PHONE_HEAD * .98, PHONE_COL, PHONE_HEAD)


HEADLINE = ('The', 'unforgettable', 'overture')    # one word a line, as the app's article header sets it
LONG = 1                                         # the word that overflows a phone at the wrong width
WEB_SCALE = .6
WEB = (STAGE[0] + (STAGE[2] - 1280 * WEB_SCALE) / 2, STAGE[1] + 20, 1280 * WEB_SCALE, 800 * WEB_SCALE)
POSTER_SCALE = .62
POSTER_PREVIEW = (STAGE[0] + (STAGE[2] - POSTER_W * POSTER_SCALE) / 2, STAGE[1] + 20, POSTER_W * POSTER_SCALE, POSTER_H * POSTER_SCALE)


@component
def layout_chip(cid, k, status, over=None, on=False):
    """A layout's tab: its icon, name and what it says about the style (Fits, or Overflows with the excess).
    ``<cid>-ok`` and ``<cid>-bad`` are both drawn; one shows."""
    name, ic = T.text(LAYOUTS[k]), LAYOUTS[k]
    sizes = {'web': '1280', 'phone': '390', 'poster': 'A2'}
    bad_vis = '' if status == 'bad' else ' style="visibility:hidden"'
    ok_vis = '' if status == 'ok' else ' style="visibility:hidden"'
    return (f'<div class="fr-chip{" is-on" if on else ""}" id="{cid}">{icon(ic)}<span class="fr-chip-t"><b>{name}</b><i>{sizes[ic]}</i></span>'
            f'<span class="fr-state"><span class="fr-pill is-ok" id="{cid}-ok"{ok_vis}>{icon("check")}{T.text("fits")}</span>'
            f'<span class="fr-pill is-bad" id="{cid}-bad"{bad_vis}>{icon("warn")}{over or T.text("overflows")}</span></span></div>')


def _head_html(lines, cls):
    return ''.join(f'<div class="{cls}" >{w}</div>' for w in lines)


@component
def web_article(aid, s):
    """The Web article layout at 1280 px, scaled to the canvas: a magazine page whose headline is set in the style."""
    return (f'<div class="fr-lay fr-web" id="{aid}" style="left:{R3(WEB[0] - CANVAS_X)}px;top:{R3(WEB[1] - TOP_H)}px">'
            f'<div class="fr-web-in"><div class="fr-web-bar"><i></i><i></i><i></i><span>theledger.example/culture</span></div>'
            f'<div class="fr-web-nav"><b>The Ledger</b><span>News</span><span>Culture</span><span>Science</span></div>'
            f'<div class="fr-web-body"><div class="fr-web-text"><div class="fr-kicker">Culture · Music</div>'
            f'<div class="fr-web-head fr-v" style="{axes_style(s)}">{" ".join(HEADLINE)}</div>'
            f'<p>Forty players, one winter night and a hall with no heating: the orchestra that would not cancel.</p>'
            f'<div class="fr-by">By Ines Vahl · 6 min read</div></div>'
            f'<div class="fr-web-img"></div></div></div></div>')


@component
def phone_article(aid, s, line_ids=True):
    """The Phone layout, 390 px wide: the same article on the app's article screen. Each headline line is
    ``<aid>-l<k>``; the long word's overflow mark is ``<aid>-over`` (its excess in ``-over-n``)."""
    lines = ''.join(f'<div class="fr-ph-l" id="{aid}-l{k}">{w}</div>' for k, w in enumerate(HEADLINE))
    return (f'<div class="fr-lay fr-phone" id="{aid}" style="left:{R3(PHONE[0] - CANVAS_X)}px;top:{R3(PHONE[1] - TOP_H)}px;height:{PHONE_H}px">'
            f'<div class="fr-ph-bar"><span>9:41</span><span class="fr-ph-isl"></span><span>● ● ●</span></div>'
            f'<div class="fr-ph-nav">‹ The Ledger</div><div class="fr-kicker fr-ph-k">Culture · Music</div>'
            f'<div class="fr-ph-head fr-v" id="{aid}-head" style="{axes_style(s)}">{lines}</div>'
            f'<p class="fr-ph-p">Forty players, one winter night and a hall with no heating: the orchestra that would not cancel.</p>'
            f'<div class="fr-ph-img"></div></div>')


@component
def overflow_mark(oid, x, y, h, over, n_html):
    """What Frisket draws where a line runs past its column: a red edge at the column, hatching over the ``over`` px
    beyond it (``-hatch``), the excess (``-n``)."""
    return (f'<div class="fr-over" id="{oid}" style="left:{R3(x)}px;top:{R3(y)}px;height:{R3(h)}px" data-layout-allow-overlap="">'
            f'<span class="fr-over-hatch" id="{oid}-hatch" style="width:{R3(over)}px"></span><span class="fr-over-n" id="{oid}-n">{n_html}</span></div>')


@component
def poster_layout(aid, s):
    """The Poster layout: the concert poster at A2, scaled to the canvas, its headline in the style."""
    return (f'<div class="fr-lay fr-plain-poster" id="{aid}" style="left:{R3(POSTER_PREVIEW[0] - CANVAS_X)}px;top:{R3(POSTER_PREVIEW[1] - TOP_H)}px">'
            f'<div class="fr-pp-in"><div class="fr-pp-head fr-v" style="{axes_style(s)}">{"<br>".join(HEADLINE)}</div>'
            f'<div class="fr-pp-meta">Winter Hall · 14 February · 8 pm</div></div></div>')


PROOF_W, PROOF_H = _s('proof_w'), _s('proof_h')


@component
def proof(pid, s, page, x=0, y=0):
    """A proof Export proofs writes: one sheet a page, its name and width, its verdict, the headline in the style."""
    sizes = {'web': '1280', 'phone': '390', 'poster': 'A2'}
    return (f'<div class="es-layer fr-ui fr-proof" id="{pid}" style="left:{R3(x)}px;top:{R3(y)}px">'
            f'<div class="fr-proof-h"><b>{T.text(page)}</b><span>{sizes[page]}</span><span class="fr-pill is-ok">{icon("check")}{T.text("fits")}</span></div>'
            f'<div class="fr-proof-t fr-v" style="{axes_style(s)}">{"<br>".join(HEADLINE)}</div></div>')


@component
def layouts(wid, s, on='phone', status=None, over=None, inner=''):
    """The canvas in Layouts view (``<wid>-canvas``): three layout chips (``<wid>-ch<k>``) and the open layout.
    ``status``: {layout: 'ok' | 'bad'}; ``inner``: the open layout's markup."""
    status = status or {}
    chips = ''.join(f'<div class="fr-slot" style="left:{R3(chip_rect(k)[0] - CANVAS_X)}px;top:{R3(CHIPS_Y - TOP_H)}px">'
                    f'{layout_chip(f"{wid}-ch{k}", k, status.get(n, "ok"), over if n == "phone" else None, n == on)}</div>'
                    for k, n in enumerate(LAYOUTS))
    return f'<div class="fr-part fr-canvas" id="{wid}-canvas"><div class="fr-stage"></div>{chips}{inner}</div>'
