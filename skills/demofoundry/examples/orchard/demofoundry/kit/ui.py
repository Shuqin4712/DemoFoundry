"""Orchard: a made-up project tracker, the showcase product.

Components return markup and are marked ``@component``: ``df kit map`` lists them, with the
states of ``map.json`` that show them. Geometry functions return world boxes (x, y, w, h) in
1x px, so a generator can frame, point at and fly any part without measuring a
screenshot. Child ids are ``<instance id>-<part>``.

Every colour, size and label comes from ``tokens.json`` (the CSS reads the same values), so
a redesign is an edit there. The window is built from separate parts (frame, sidebar, top
bar, header, one layer per column) so a film can take it apart and keep only what it is about.
"""
from dataclasses import dataclass, field
import math
import os

from demofoundry import tokens
from demofoundry.num import R3
from demofoundry.productmap import component

T = tokens.load(os.path.dirname(os.path.abspath(__file__)))
_s = T.size

# ───────────────────────── geometry (window-relative) ─────────────────────────
WIN_W, WIN_H = _s('win_w'), _s('win_h')
SIDE_W, TOP_H, HEAD_H = _s('side_w'), _s('top_h'), _s('head_h')
BOARD_X, BOARD_Y = SIDE_W + _s('board_x'), TOP_H + HEAD_H          # first column's top-left
COL_W, COL_GAP, COLHEAD_H = _s('col_w'), _s('col_gap'), _s('colhead_h')
CARD_W, CARD_GAP = _s('card_w'), _s('card_gap')
CARD_PAD = (COL_W - CARD_W) / 2
COVER_H, LINE_H = _s('cover_h'), _s('card_line')
SHARE_W, AVS_W, SEARCH_W, AUTO_BTN_W, BAR_GAP, BAR_PAD = 84, 72, 250, 142, 12, 20
SEARCH = (WIN_W - BAR_PAD - SHARE_W - BAR_GAP - AVS_W - BAR_GAP - SEARCH_W, (TOP_H - 34) / 2, SEARCH_W, 34)   # see top(): laid out right to left
AUTO_BTN = (SEARCH[0] - BAR_GAP - AUTO_BTN_W, (TOP_H - 34) / 2, AUTO_BTN_W, 34)
PAL_W, ROW_H = _s('pal_w'), _s('pal_row_h')
PAL_IN_H, PAL_GRP_H, PAL_FOOT_H = 72, 38, 46
AUTO_W, AUTO_ROW_H = _s('auto_w'), _s('auto_row_h')
TEXT_BODY = _s('card_text')      # card titles: what the viewer must read on the board
TEXT_BAR = 14.5                  # top bar labels
TEXT_ROW = 17                    # palette rows, rule chips

PEOPLE = {'MK': 'Maya', 'JS': 'Jo', 'AL': 'Alex', 'RT': 'Ravi', 'NV': 'Nina'}
LABELS = ('Bug', 'Feature', 'Design', 'Infra', 'Docs')


def person(who): return T.var(f'p_{who.lower()}')


@dataclass
class Card:
    cid: str
    title: str
    label: str
    who: str
    due: str
    pri: int = 2
    cover: str = ''          # a key of COVERS


@dataclass
class Column:
    name: str
    ring: str                # a colour token
    cards: list = field(default_factory=list)


def title_lines(title):
    """Lines a card title takes: DM Sans at this weight averages 0.51 em a character."""
    return math.ceil(len(title) * .51 * TEXT_BODY / (CARD_W - 24))


def card_h(c):
    return 12 + (COVER_H + 12 if c.cover else 0) + 12 + 8 + title_lines(c.title) * LINE_H + 10 + 24 + 12


def col_x(i): return BOARD_X + i * (COL_W + COL_GAP)


def _y(cards): return COLHEAD_H + CARD_PAD + sum(card_h(c) + CARD_GAP for c in cards)


def card_rect(cols, ci, k):
    """World box of card ``k`` in column ``ci`` (the column as listed, before any move)."""
    return (col_x(ci) + CARD_PAD, BOARD_Y + _y(cols[ci].cards[:k]), CARD_W, card_h(cols[ci].cards[k]))


def slot_rect(cols, ci, k, card):
    """Where ``card`` would sit at index ``k`` of column ``ci``."""
    return (col_x(ci) + CARD_PAD, BOARD_Y + _y(cols[ci].cards[:k]), CARD_W, card_h(card))


def col_h(cards, extra=0):
    return _y(cards) - CARD_GAP + CARD_PAD + extra


def col_rect(cols, ci, extra=0):
    return (col_x(ci), BOARD_Y, COL_W, col_h(cols[ci].cards, extra))


def cols_top(a, b, h=470):
    """The top of columns ``a`` to ``b``: what a shot of the board frames, since columns run long."""
    return (col_x(a), BOARD_Y, col_x(b) + COL_W - col_x(a), h)


def colhead_rect(ci): return (col_x(ci), BOARD_Y, COL_W, COLHEAD_H)


def win_rect(): return (0, 0, WIN_W, WIN_H)


# ───────────────────────── drawings ─────────────────────────
ICONS = {
    'inbox': '<path d="M3 13h5l2 3h4l2-3h5"/><path d="M5 5h14l2 8v6H3v-6z"/>',
    'me': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    'projects': '<rect x="3" y="4" width="7" height="16" rx="2"/><rect x="14" y="4" width="7" height="10" rx="2"/>',
    'cycles': '<path d="M20 12a8 8 0 1 1-3-6.2"/><path d="M20 4v5h-5"/>',
    'views': '<path d="M3 6h18M3 12h18M3 18h12"/>',
    'search': '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    'move': '<path d="M5 12h14"/><path d="M13 6l6 6-6 6"/>',
    'assign': '<circle cx="9" cy="8" r="4"/><path d="M2 21c1-4 3.5-6 7-6 2 0 3.6.6 4.8 1.8"/><path d="M19 14v6M16 17h6"/>',
    'label': '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
    'date': '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'priority': '<path d="M5 20V10M12 20V4M19 20v-7"/>',
}


@component
def icon(name):
    """One of the interface's line icons by name (``ICONS``)."""
    return f'<svg class="or-ic" viewBox="0 0 24 24">{ICONS[name]}</svg>'


def _c(name): return T.var(name)


@component
def mark(size, mid='or-mark'):
    """Orchard's mark: a fruit and its leaf. ``<mid>-fruit``, ``<mid>-leaf`` for a film that draws it."""
    return (f'<svg class="or-mark" id="{mid}" width="{size}" height="{size}" viewBox="0 0 64 64"><circle id="{mid}-fruit" cx="32" cy="37" r="22" fill="{_c("art_fruit")}"/>'
            f'<path d="M18 32a15 15 0 0 1 9-9" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path id="{mid}-leaf" d="M33 17C33 7 42 2 53 3c0 11-8 17-20 14z" fill="{_c("art_leaf")}"/></svg>')


def _cover(body, bg):
    return (f'<div class="or-cover" style="background:{bg}"><svg viewBox="0 0 242 104" preserveAspectRatio="xMidYMid slice">{body}</svg></div>')


def _checklist():
    rows = ''.join(f'<circle cx="84" cy="{y}" r="7.5" fill="{_c("art_leaf") if on else "none"}" stroke="{_c("art_leaf")}" stroke-width="2"/>'
                   + (f'<path d="M80.5 {y}l2.6 2.8 4.6-5.4" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>' if on else '')
                   + f'<rect x="100" y="{y - 3.5}" width="{w}" height="7" rx="3.5" fill="{_c("art_deep")}" opacity="{.22 if on else .5}"/>'
                   for y, w, on in ((36, 62, 1), (58, 48, 1), (80, 56, 0)))
    return _cover(f'<circle cx="214" cy="18" r="46" fill="{_c("art_sun")}"/><path d="M-6 104C30 60 70 92 110 78S200 60 250 92V110H-6z" fill="{_c("art_fruit")}" opacity=".85"/>'
                  f'<rect x="62" y="14" width="118" height="100" rx="12" fill="{_c("art_paper")}"/>{rows}', _c('art_peach'))


def _report():
    bars = ''.join(f'<rect x="{44 + i * 26}" y="{86 - h}" width="15" height="{h}" rx="4" fill="{_c("art_paper")}" opacity="{.45 + i * .09}"/>' for i, h in enumerate((22, 34, 28, 46, 54, 66)))
    return _cover(f'<circle cx="24" cy="10" r="52" fill="{_c("art_leaf")}" opacity=".7"/>{bars}<path d="M50 58L77 46l26 6 26-18 26-6 28-16" fill="none" stroke="{_c("art_sun")}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
                  f'<circle cx="183" cy="12" r="6.5" fill="{_c("art_fruit")}"/>', _c('art_deep'))


def _night():
    return _cover(f'<circle cx="178" cy="40" r="25" fill="{_c("art_sun")}"/><circle cx="168" cy="33" r="22" fill="{_c("art_sky")}"/><rect x="36" y="30" width="96" height="62" rx="9" fill="{_c("art_window")}"/>'
                  f'<path d="M72 48v26l23-13z" fill="{_c("art_paper")}"/><path d="M0 104c40-22 80-18 120-8s90 2 122-14v30H0z" fill="{_c("art_hill")}"/>', _c('art_sky'))


def _index():
    rings = ''.join(f'<circle cx="104" cy="50" r="{r}" fill="none" stroke="{_c("art_deep")}" stroke-width="3" opacity="{o}"/>' for r, o in ((84, .12), (62, .2), (42, .32)))
    return _cover(f'{rings}<circle cx="104" cy="50" r="23" fill="{_c("art_paper")}" stroke="{_c("art_deep")}" stroke-width="5"/><path d="M121 67l26 24" stroke="{_c("art_deep")}" stroke-width="8" stroke-linecap="round"/>'
                  f'<circle cx="104" cy="50" r="8" fill="{_c("art_fruit")}"/><circle cx="198" cy="24" r="6" fill="{_c("art_leaf")}"/><circle cx="30" cy="80" r="8" fill="{_c("art_sun")}"/>', _c('art_mint'))


COVERS = {'checklist': _checklist, 'report': _report, 'night': _night, 'index': _index}


@component
def avatar(who, extra=''):
    """A person's initials on their colour. ``who``: MK, JS, AL, RT or NV."""
    return f'<span class="or-av" style="background:{person(who)}"{extra}>{who}</span>'


# ───────────────────────── components ─────────────────────────
@component
def card(cid, c, x=0, y=0):
    """A card. ``<cid>-who`` is its assignee."""
    lab = c.label.lower()
    bars = ''.join(f'<i class="{"on" if i < c.pri else ""}" style="height:{4 + i * 4}px"></i>' for i in range(3))
    return (f'<div class="or-card or-ui" id="{cid}" style="left:{R3(x)}px;top:{R3(y)}px;height:{card_h(c)}px">'
            f'{COVERS[c.cover]() if c.cover else ""}<div class="or-id">{c.cid}</div><div class="or-ct">{c.title}</div>'
            f'<div class="or-meta"><span class="or-lab" style="color:{T.var(lab)};background:{T.var(lab + "_soft")}">{c.label}</span>'
            f'<span class="or-pri">{bars}</span><span class="or-due">{c.due}</span><span class="or-who" id="{cid}-who">{avatar(c.who)}</span></div></div>')


@component
def column(wid, i, c, x, y, skip=(), count2=None, count=None):
    """One column as its own layer (``<wid>-col<i>``): header, background (``-colbg<i>``), cards (``<wid>-c<i>-<k>``).
    ``count``: what the header says first (default: the cards listed); ``count2``: what it says after a move (``-n<i>b``)."""
    cards = ''.join(card(f'{wid}-c{i}-{k}', cd, CARD_PAD, _y(c.cards[:k])) for k, cd in enumerate(c.cards) if k not in skip)
    n2 = f'<span class="or-n or-n2" id="{wid}-n{i}b">{count2}</span>' if count2 is not None else ''
    return (f'<div class="or-part or-col or-ui" id="{wid}-col{i}" style="left:{R3(x)}px;top:{R3(y)}px">'
            f'<div class="or-colbg" id="{wid}-colbg{i}" style="height:{col_h(c.cards)}px"></div>'
            f'<div class="or-colhead"><span class="or-ring" style="border-color:{T.var(c.ring)}"></span>{c.name}'
            f'<span class="or-count2"><span class="or-n" id="{wid}-n{i}">{len(c.cards) if count is None else count}</span>{n2}</span><span class="or-plus">+</span></div>'
            f'{cards}</div>')


@component
def sidebar(wid, active='Projects'):
    """The left navigation (``<wid>-side``): Inbox, My issues, Projects, Cycles, Views, and the teams."""
    nav = [('inbox', 'Inbox', '3'), ('me', 'My issues', ''), ('projects', 'Projects', ''), ('cycles', 'Cycles', ''), ('views', 'Views', '')]
    rows = ''.join(f'<div class="or-nav{" is-on" if n == active else ""}">{icon(k)}{n}'
                   f'{f"<span class=or-count>{c}</span>" if c else ""}</div>' for k, n, c in nav)
    teams = ''.join(f'<div class="or-nav"><span class="or-dot" style="background:{T.var(col)}"></span>{n}</div>'
                    for n, col in (('Product', 'accent'), ('Design', 'design'), ('Platform', 'docs')))
    return (f'<div class="or-part or-side" id="{wid}-side"><div class="or-ws">{mark(26, f"{wid}-mark")}Brightside</div>'
            f'{rows}<div class="or-sec">Teams</div>{teams}</div>')


@component
def top(wid):
    """The top bar (``<wid>-top``): breadcrumb, Automations (``-autobtn``), Search ⌘K, people, Share."""
    return (f'<div class="or-part or-top" id="{wid}-top"><div class="or-crumb">Product <i>/</i> Projects <i>/</i> <b>Sprint 14</b></div>'
            f'<span class="or-sp"></span><button class="or-btn or-autobtn" id="{wid}-autobtn"><span class="or-bolt"></span>{T.text("automations")}</button>'
            f'<div class="or-search" id="{wid}-search">{icon("search")}{T.text("search")}<span class="or-kbd">⌘K</span></div>'
            f'<div class="or-avs">{"".join(avatar(w) for w in ("MK", "JS", "AL"))}</div>'
            f'<button class="or-btn is-pri or-share">{T.text("share")}</button></div>')


@component
def head(wid, title='Sprint 14', dates='Nov 10 – Nov 24', progress=62):
    """The board's header (``<wid>-head``): sprint name, dates, progress, Board / List / Timeline."""
    return (f'<div class="or-part or-head" id="{wid}-head"><div class="or-title"><h1>{title}</h1><span>{dates}</span>'
            f'<div class="or-prog"><div class="or-bar"><i style="width:{progress}%"></i></div>{progress}%</div></div>'
            f'<div class="or-tabs"><span class="or-tab is-on">Board</span><span class="or-tab">List</span><span class="or-tab">Timeline</span>'
            f'<span class="or-sp"></span><span class="or-chip">+ Filter</span></div></div>')


PARTS = ('frame', 'sidebg', 'side', 'top', 'head')          # then col0..colN


@component
def window(wid, cols, skip=(), counts2=None):
    """The whole app window at the world's origin. ``skip``: (column, card) pairs left out
    (a card the film animates on its own). ``counts2``: {column: n} the count after a move."""
    counts2 = counts2 or {}
    parts = (f'<div class="or-part or-frame" id="{wid}-frame"></div><div class="or-part or-sidebg" id="{wid}-sidebg"></div>'
             + sidebar(wid) + top(wid) + head(wid)
             + ''.join(column(wid, i, c, col_x(i), BOARD_Y, {k for ci, k in skip if ci == i}, counts2.get(i)) for i, c in enumerate(cols)))
    # the camera crops the window on purpose (close shots, narrow formats)
    return f'<div class="or-win or-ui" id="{wid}" data-layout-allow-overflow="">{parts}</div>'


# ───────────────────────── a teammate's screen ─────────────────────────
SCREEN_PAD, SCREEN_BAR = 10, 46
SCREEN_W = COL_W + 2 * SCREEN_PAD


def screen_rect(x, y, h): return (x, y, SCREEN_W, h)


@component
def screen(sid, who, col, x, y, h, skip=(), count=None, count2=None):
    """The same board on someone else's screen, cropped to one column: ``<sid>-col0``, cards ``<sid>-c0-<k>``."""
    return (f'<div class="or-screen or-ui" id="{sid}" style="left:{R3(x)}px;top:{R3(y)}px;width:{SCREEN_W}px;height:{h}px">'
            f'<div class="or-screen-bar">{avatar(who)}<b>{PEOPLE[who]}</b><span class="or-live"></span></div>'
            f'{column(sid, 0, col, SCREEN_PAD, SCREEN_BAR, skip, count2, count)}</div>')


# ───────────────────────── command palette ─────────────────────────
def palette_h(n_rows):
    return PAL_IN_H + PAL_GRP_H + n_rows * ROW_H + 10 + PAL_FOOT_H


def _rows(pid, rows, tag, hidden=False):
    vis = ';visibility:hidden;opacity:0' if hidden else ''
    return (f'<div id="{pid}-{tag}" class="or-rowset" style="{vis.lstrip(";")}">'
            + ''.join(f'<div class="or-row" id="{pid}-{tag}{i}">{icon(ic)}<span>{lab}</span>'
                      f'{f"<span class=or-kbd>{k}</span>" if k else ""}</div>' for i, (ic, lab, k) in enumerate(rows))
            + '</div>')


@component
def palette(pid, x, y, rows, typed_html='', placeholder='Type a command or search…', ctx=None, alt=None):
    """Command palette. ``rows``: [(icon, label_html, kbd)], ids ``<pid>-r<i>`` in block ``<pid>-r``;
    ``alt``: a second, hidden set (``<pid>-a<i>`` in ``<pid>-a``) for the filtered results.
    The row area ``<pid>-rows`` has an explicit height (tween it when the set changes);
    the selection bar is ``<pid>-sel`` (move it with y). ``typed_html``: e.g. typing spans."""
    rws = _rows(pid, rows, 'r') + (_rows(pid, alt, 'a', hidden=True) if alt else '')
    ctx_html = f'<span class="or-pal-ctx" id="{pid}-ctx">{ctx}</span>' if ctx else ''
    return (f'<div class="or-pal or-ui" id="{pid}" style="left:{R3(x)}px;top:{R3(y)}px">'
            f'<div class="or-pal-in">{icon("search")}{ctx_html}<span class="or-pal-ph" id="{pid}-ph">{placeholder}</span>'
            f'<span class="or-pal-tt" id="{pid}-tt">{typed_html}</span><span class="or-kbd or-pal-esc">esc</span></div>'
            f'<div class="or-pal-grp" id="{pid}-grp">Actions</div>'
            f'<div class="or-pal-rows" id="{pid}-rows" style="height:{len(rows) * ROW_H + 10}px"><div class="or-pal-sel" id="{pid}-sel"></div>{rws}</div>'
            f'<div class="or-pal-foot"><span><span class="or-kbd">↑</span><span class="or-kbd">↓</span> to navigate</span>'
            f'<span><span class="or-kbd">↵</span> to run</span></div></div>')


@component
def toast(tid, html):
    """A confirmation that floats over the board: a green check and one line of ``html``."""
    return f'<div class="or-toast or-ui" id="{tid}" data-layout-allow-overlap=""><i></i><span>{html}</span></div>'


# ───────────────────────── automation rule (sheet) ─────────────────────────
@component
def automation(aid, x, y, rows):
    """An automation rule being written. ``rows``: [(keyword, [(chip id, empty text, filled html), …])].
    Every chip is drawn twice in the same place: ``<aid>-<chip>-e`` (dashed, empty) and
    ``<aid>-<chip>-f`` (filled, hidden); swap them on the word that fills it."""
    body = ''
    for kw, chips in rows:
        cells = ''.join(f'<span class="or-slot"><span class="or-chip-e" id="{aid}-{c}-e">{e}</span>'
                        f'<span class="or-chip-f" id="{aid}-{c}-f">{f}</span></span>' for c, e, f in chips)
        body += f'<div class="or-rule"><span class="or-kw">{kw}</span>{cells}</div>'
    return (f'<div class="or-auto or-ui" id="{aid}" style="left:{R3(x)}px;top:{R3(y)}px">'
            f'<div class="or-auto-h"><span class="or-bolt"></span>{T.text("new_automation")}<span class="or-sp"></span>'
            f'<span class="or-toggle"><b id="{aid}-on"></b><i id="{aid}-knob"></i></span></div>{body}'
            f'<div class="or-auto-f"><span>Runs on every board in <b>Product</b></span><button class="or-btn is-pri" id="{aid}-save">{T.text("save_rule")}</button></div></div>')


def automation_h(n_rows):
    return 72 + n_rows * AUTO_ROW_H + 80


@component
def badge(bid, text, kind='ran'):
    """A small badge that sits on a card's top edge. ``kind``: ran (the rule ran), wait, ok, rule."""
    bolt = '<span class="or-bolt"></span>' if kind in ('ran', 'rule') else ''
    return f'<span class="or-badge is-{kind} or-ui" id="{bid}">{bolt}{text}</span>'


# ───────────────────────── the team channel ─────────────────────────
CHAN_W = 430


@component
def channel(cid, x, y, h, messages):
    """The team's channel inside Orchard. ``messages``: [(message id, who or None for Orchard itself, time, html)]."""
    rows = ''.join(f'<div class="or-msg" id="{cid}-{m}">{avatar(who) if who else mark(30, f"{cid}-{m}-mk")}'
                   f'<div><div class="or-msg-h"><b>{PEOPLE[who] if who else "Orchard"}</b><span>{when}</span></div><div class="or-msg-t">{html}</div></div></div>'
                   for m, who, when, html in messages)
    return (f'<div class="or-chan or-ui" id="{cid}" style="left:{R3(x)}px;top:{R3(y)}px;width:{CHAN_W}px;height:{h}px">'
            f'<div class="or-chan-h">{T.text("channel")}</div>{rows}</div>')
