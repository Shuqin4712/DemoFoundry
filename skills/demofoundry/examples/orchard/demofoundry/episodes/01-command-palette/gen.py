"""Orchard 01 · Command palette. Edit this, never the generated HTML.

  demofoundry gen <skills>/demofoundry/examples/orchard/demofoundry/episodes/01-command-palette

Selling point 1 in kit/PRODUCT.md: move any card without the mouse. Teaching order: the
problem (dragging by hand), why the palette, the two steps, what you get, what happens next.
The worlds, the opening and the closing come from kit/series.py; this file only writes the
selling point. Every event hangs on a narration word, every shot is computed from the
components' boxes, every colour and label is a token.
"""
import os

from demofoundry import cues, fx, hf, lens, look, polish, recipes, sfx, stage, studio

ROOT = os.path.dirname(os.path.abspath(__file__))
S = studio.Studio(ROOT)
SE = S.kit_module('series.py')
ui, T = SE.ui, SE.T
KIT = S.sync_kit()
w = cues.Cues(ROOT, 'voice/final')            # w('sec1', 'card') = global time of that word
F = SE.Series(S, w)                           # worlds, framing rules, shared shots, opening, closing
COLS, RULES = SE.BOARD, F.rules
ACC = T.color('accent')

# ───────────────────────── world ─────────────────────────
HOT = (1, 0)                                    # the onboarding card: it carries the film
HOT_CARD = COLS[1].cards[0]
SRC = ui.card_rect(COLS, *HOT)
DST = ui.slot_rect(COLS, 2, 0, HOT_CARD)
DX, DY = DST[0] - SRC[0], DST[1] - SRC[1]
SHIFT = ui.card_h(HOT_CARD) + ui.CARD_GAP
N1, N2 = len(COLS[1].cards), len(COLS[2].cards)
ROWS = [('move', 'Move to…', 'M'), ('assign', 'Assign to…', 'A'), ('label', 'Add label…', 'L'),
        ('date', 'Set due date…', 'D'), ('priority', 'Change priority…', 'P')]
GOAL = T.text('review')
TYPED = 'move to review'
ALT = [('move', f'<mark>Move to {GOAL}</mark>', '↵'), ('assign', f'<mark>Move to {GOAL}</mark> and ask for a review', '')]
PAL_BOX = (0, 0, ui.PAL_W, ui.palette_h(len(ROWS)))                # in the dark world, held on the screen
CHIP = (58, 18)                                                    # the card's name in the palette's input

SCREEN_H, SCREEN_GAP = ui.SCREEN_BAR + ui._y([HOT_CARD]) + 12 + round(ui.COVER_H * .8), 30                                     # teammates' screens, around the column the card landed in
SX, SY = ui.col_x(2) - ui.SCREEN_PAD, ui.BOARD_Y - ui.SCREEN_BAR
SCREENS = [('sc0', 'MK', SX - ui.SCREEN_W - SCREEN_GAP), ('sc1', 'AL', SX), ('sc2', 'JS', SX + ui.SCREEN_W + SCREEN_GAP)]
AFTER = ui.Column(COLS[2].name, COLS[2].ring, [HOT_CARD] + COLS[2].cards)

top_of = lambda a, b, h=470: (ui.col_x(a), ui.BOARD_Y, ui.col_x(b) + ui.COL_W - ui.col_x(a), h)       # the top of columns a..b
SHOT = {
    'board': F.top_at(lens.frame(top_of(0, 2), RULES, text=ui.TEXT_BODY, fill=1.0, keep=top_of(1, 2), name='board'), ui.BOARD_Y, 26),
    # the top bar around Search ⌘K: where the palette lives, read at its own text size
    'search': lens.frame((ui.SEARCH[0] - 170, 0, ui.WIN_W - ui.SEARCH[0] + 170, 190), RULES, text=ui.TEXT_BAR, fill=1.0, anchor='centre'),
    'card': F.top_at(lens.frame(top_of(1, 1, 300), RULES, text=ui.TEXT_BODY, fill=.84), ui.BOARD_Y, 34),
    'pal': lens.frame(PAL_BOX, RULES, text=ui.TEXT_ROW, fill=.94, anchor='centre'),
    'move': lens.frame(top_of(1, 2, 490), RULES, text=ui.TEXT_BODY, fill=1.0, keep=top_of(1, 2, 400), name='move'),
    'team': F.top_at(lens.frame((SCREENS[0][2], SY, SCREENS[2][2] + ui.SCREEN_W - SCREENS[0][2], SCREEN_H), RULES, text=ui.TEXT_BODY, anchor='centre',
                                within=(36, 40, F.canvas[0] - 72, 1000), fill=1.0, keep=(SX - 60, SY, ui.SCREEN_W + 120, SCREEN_H), name='team'), SY, 70),
    'alex': lens.frame((SX, SY, ui.SCREEN_W, SCREEN_H), RULES, text=ui.TEXT_BODY, fill=1.0, anchor='centre'),
}

tl = hf.Timeline()
snd = sfx.Sound()                               # interface sound, cued with the picture
rig = lens.Rig(tl, F.macro(SRC), RULES)
rig.init_state()
cur = stage.Cursor(tl, rig, size=S.theme.cursor_size)
cur.init_state()

WORLD = [
    ui.window('w', COLS, skip={HOT}, counts2={1: N1 - 1, 2: N2 + 1}),
    f'<div class="es-layer" id="es-slot" data-layout-allow-overlap="" style="left:{DST[0]}px;top:{DST[1]}px;width:{DST[2]}px;height:{DST[3]}px"></div>',
    *(ui.screen(sid, who, AFTER, x, SY, SCREEN_H, **({} if sid == 'sc1' else dict(count=N2, count2=N2 + 1))) for sid, who, x in sorted(SCREENS, key=lambda v: v[0] == 'sc1')),      # Alex's last: the others come out from behind it
    f'<div class="es-layer" id="es-hot" data-layout-allow-overlap="" data-layout-allow-occlusion="" style="left:{SRC[0]}px;top:{SRC[1]}px;width:{SRC[2]}px;height:{SRC[3]}px">'
    f'{ui.card("hot", HOT_CARD)}</div>',
]
PAL_AT = F.place(0, 0, SHOT['pal'])
OVER = [F.held('pal-at', ui.palette('pal', 0, 0, ROWS, typed_html='<span class="pt-car" id="pt-caret0"></span>' + fx.typing_html(TYPED, 'pt'), ctx=HOT_CARD.cid, alt=ALT), 0, 0, SHOT['pal']),
        F.held('fold', ui.card('fold-card', HOT_CARD), SRC[0], SRC[1], SHOT['card'], z=18),        # the card on its way into the palette and out again
        stage.cursor_svg(S.theme).replace('id="es-cur"', 'id="es-cur" data-layout-allow-overflow=""'),
        look.keys('kk', ['⌘', 'K'], S.canvas, y=884), look.keys('ke', ['↵'], S.canvas, y=884),
        f'<div id="alex" data-layout-ignore=""><svg viewBox="0 0 64 64"><path d="M11 6v43l11-11 9 19 9-5-9-18h17z" fill="{ui.person("AL")}" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"/></svg><b>{ui.PEOPLE["AL"]}</b></div>',
        ui.toast('toast', f'<b>{HOT_CARD.cid}</b> moved to <u>{GOAL}</u> · synced to 6 people')]
for sel in ('#pal', '#w-n1b', '#w-n2b', '#pt-caret0', '#es-slot', '#alex', '#fold', '#ke', '#sc0', '#sc1', '#sc2', '#sc0-n0b', '#sc2-n0b'):
    tl.init(sel, '{autoAlpha: 0}')
fx.typing_init(tl, len(TYPED), 'pt')


def ring(t, sel='#hot', d=.3, on=True):
    """The card's outline in the accent colour: it is the one being acted on."""
    tl.to(sel, f'{{boxShadow: "0 0 0 {3 if on else 1}px {ACC if on else T.rgba("ink", .09)}, {polish.soft_shadow(22 if on else 3)}", duration: {d}, ease: "power2.out"}}', t)


# ───────────────────────── "On a full board, moving one card means finding it, grabbing it, and dropping it in exactly the right spot." ─────────────────────────
OVER.insert(0, F.opening(tl, rig, SRC, 'Move a card without the mouse.', 6, ['mouse.', 'without', 'mouse'],
                         pull_at=w('sec0', 'On') - .08, out_at=w('sec0', 'means') - .3, apart={HOT}))
snd.at(.1, 'tick', .5); snd.at(w('sec0', 'On'), 'whoosh', .35)
t = rig.glide(w('sec0', 'finding') - .32, SHOT['board'])                # reason: close enough to hunt for a card
t_find = w.event('sec0', 'finding', 'every other card steps back')
F.spotlight(tl, t_find, w('sec0', 'dropping') - .1, apart={HOT})
t_grab = max(w.event('sec0', 'grabbing', 'the cursor grabs the card'), t + .34)
GRAB = (SRC[0] + SRC[2] * .56, SRC[1] + SRC[3] * .58)
cur.enter(t, *GRAB, d=.32)
cur.press(t_grab)
snd.at(t_grab, 'click', .5)
recipes.lift(tl, '#es-hot', '#hot', t_grab, z=0, tilt=-3.2, d=.25)
t_room = w.event('sec0', 'dropping', f'{GOAL} opens a gap and a dashed slot', lead=-.15)


def room(t, open_=True, d=.42):
    """In review makes room for the card under the hand (or closes again)."""
    for k in range(N2):
        tl.to(f'#w-c2-{k}', f'{{y: {SHIFT if open_ else 0}, duration: {d}, ease: "power3.inOut"}}', t + (N2 - 1 - k if open_ else k) * .035)
    tl.to('#w-colbg2', f'{{height: "{"+" if open_ else "-"}={SHIFT}", duration: {d}, ease: "power3.inOut"}}', t)


def gap(t, d=.42):
    """In progress closes over the place the card left."""
    for k in range(1, N1):
        tl.to(f'#w-c1-{k}', f'{{y: {-SHIFT}, duration: {d}, ease: "power3.inOut"}}', t + k * .035)
    tl.to('#w-colbg1', f'{{height: "-={SHIFT}", duration: {d}, ease: "power3.inOut"}}', t)


room(t_room)
tl.to('#es-slot', '{autoAlpha: 1, duration: .3}', t_room)
t_drop = w.event('sec0', 'spot', 'the card settles in the slot', lead=-.05)
legs = [(t_grab + .28, .85, DX * .62, DY + 120, 'power2.inOut'),        # a hand aiming: too low,
        (t_grab + 1.13, .75, DX * 1.1, DY - 34, 'sine.inOut'),          # then past it,
        (t_grab + 1.88, round(t_drop - t_grab - 1.88, 3), DX, DY, 'power2.out')]      # then in
for t0, d, x, y, ease in legs:
    cur.to(t0, GRAB[0] + x, GRAB[1] + y, d, ease=ease)
    tl.to('#es-hot', f'{{x: {x}, y: {y}, duration: {d}, ease: "{ease}"}}', t0)
tl.to('#es-hot', '{rotation: 2.2, duration: .5, ease: "sine.inOut"}', legs[1][0])
cur.release(t_drop)
recipes.land(tl, '#es-hot', '#hot', t_drop)
snd.at(t_drop, 'tick')
cur.exit(t_drop + .3)
t_undo = w.end['sec0'] + .12                                            # not the way: the board takes it back
tl.js(f'// {t_undo}: the hand drag is undone')
tl.to('#es-hot', '{x: 0, y: 0, rotation: 0, duration: .55, ease: "power3.inOut"}', t_undo)
room(t_undo + .05, False)
tl.to('#es-slot', '{autoAlpha: 0, duration: .25}', t_undo)

# ───────────────────────── "The command palette moves it by name instead. Select the card, and press Command K." ─────────────────────────
t = rig.glide(w('sec1', 'command') - .05, SHOT['search'], d=.85)        # reason: show where the palette lives
t_pal = w.event('sec1', 'palette', 'Search ⌘K lights', lead=.25)
SEARCH_OFF = f'0 0 0 0px {T.rgba("accent", 0)}'
tl.fromto('#w-search', f'{{boxShadow: "{SEARCH_OFF}"}}', f'{{boxShadow: "0 0 0 4px {T.rgba("accent", .9)}", duration: .3, ease: "power2.out"}}', t_pal)
tl.fromto('#w-search .or-kbd', '{scale: 1}', '{scale: 1.3, duration: .18, ease: "power2.out", yoyo: true, repeat: 1}', w('sec1', 'name'))
snd.at(w('sec1', 'name'), 'key', .4)
t = rig.glide(w('sec1', 'instead.') + .4, SHOT['card'], d=.95)          # reason: the two steps act on the card
tl.to('#w-search', f'{{boxShadow: "{SEARCH_OFF}", duration: .3}}', t)
t_card = w.event('sec1', 'card', 'the card is selected', lead=-.05)
ring(t_card)
F.spotlight(tl, t_card, t_card + 2.2, apart={HOT})
snd.at(t_card, 'click', .4)
t_kk = w.event('sec1', 'Command', '⌘ K caps', lead=-.12)
look.keys_press(tl, 'kk', 2, t_kk, hold=.3)
snd.at(t_kk + .3, 'key'); snd.at(t_kk + .35, 'key')
t_open = w.event('sec1', 'K.', 'the palette opens', lead=.06)

# the keys open the dark world; the card folds into the palette as the thing to act on
t_dark = F.enter_focus(tl, t_open, (F.canvas[0] / 2 + 66, 940))
snd.at(t_open, 'whoosh', .5); snd.at(t_open + .2, 'pop')
tl.set('#fold', '{autoAlpha: 1}', t_open); tl.set('#es-hot', '{autoAlpha: 0}', t_open)
tl.set('#fold-card', f'{{boxShadow: "0 0 0 3px {ACC}, {polish.soft_shadow(22)}"}}', t_open)
CARD_AT = F.place(SRC[0], SRC[1], SHOT['card'])
CHIP_AT = (round(PAL_AT[0] + CHIP[0] * PAL_AT[2], 2), round(PAL_AT[1] + CHIP[1] * PAL_AT[2], 2), round(PAL_AT[2] * 96 / SRC[2], 4))
lens.fold(tl, '#fold', t_open, CARD_AT, CHIP_AT, d=.5)
tl.to('#fold', '{autoAlpha: 0, duration: .12, ease: "power1.in"}', t_open + .42)
tl.enter('#pal', '{y: 64, scale: .9, transformOrigin: "50% 20%"}', '{y: 0, scale: 1, duration: .62, ease: "expo.out"}', t_open + .27)
tl.to('#pal', '{autoAlpha: 1, duration: .1}', t_open + .27)               # solid at once: a half-clear panel over two worlds is mud
tl.enter('#pal-ctx', '{autoAlpha: 0, scale: 1.25}', '{autoAlpha: 1, scale: 1, duration: .28, ease: "power3.out"}', t_open + .44)
for i in range(len(ROWS)):
    tl.enter(f'#pal-r{i}', '{autoAlpha: 0, y: 14}', '{autoAlpha: 1, y: 0, duration: .4, ease: "power3.out"}', t_open + .36 + i * .045)
F.isolate(tl, t_dark, (1, 2), d=.01)                                     # under the dark, the window clears down to the two columns
t = rig.glide(t_dark, SHOT['move'], d=.6)                                # and the camera goes where the result will land
tl.show('#pt-caret0', t)

# ───────────────────────── "Type what should happen, like move to review, and press Enter." ─────────────────────────
t_type0, t_type1 = w.event('sec2', 'move', 'typing starts', lead=-.15), w('sec2', 'review') + .35
tl.set('#pal-ph', '{display: "none"}', t_type0)
fx.typing(tl, len(TYPED), t_type0, t_type1, 'pt')
for i, ch in enumerate(TYPED):                                          # one soft key per character
    if ch != ' ':
        snd.at(t_type0 + (t_type1 - t_type0) * i / (len(TYPED) - 1), 'key', .22)
t_filter = t_type0 + (t_type1 - t_type0) * 4 / (len(TYPED) - 1)          # after "move": five actions become two
tl.to('#pal-r', '{autoAlpha: 0, duration: .1}', t_filter)
tl.set('#pal-a', '{autoAlpha: 1}', t_filter + .06)
for i in range(len(ALT)):
    tl.enter(f'#pal-a{i}', '{autoAlpha: 0, y: 16}', '{autoAlpha: 1, y: 0, duration: .36, ease: "power3.out"}', t_filter + .06 + i * .06)
tl.to('#pal-rows', f'{{height: {len(ALT) * ui.ROW_H + 10}, duration: .4, ease: "power3.inOut"}}', t_filter)
t_enter = w.event('sec2', 'Enter', '↵ pressed, the palette closes')
look.keys_press(tl, 'ke', 1, t_enter - .12, hold=.3)
t_hit = t_enter + .18
snd.at(t_hit, 'key', .6)
tl.to('#pal-sel', f'{{backgroundColor: "{ACC}", duration: .08}}', t_hit)
tl.to('#pal-a0, #pal-a0 mark', f'{{color: "{T.color("on_accent")}", duration: .08}}', t_hit)
tl.to('#pal-a0 .or-ic', f'{{stroke: "{T.color("on_accent")}", duration: .08}}', t_hit)

# ───────────────────────── "The card moves itself to In review, and the board makes room." ─────────────────────────
t_close = t_hit + .16
tl.to('#pal', '{scale: .86, transformOrigin: "14% 8%", duration: .2, ease: "power2.in"}', t_close)
tl.to('#pal', '{autoAlpha: 0, duration: .1}', t_close + .1)
HOME_AT = F.place(SRC[0], SRC[1], SHOT['move'])                           # the chip unfolds into the card, back in its column
tl.to('#fold', '{autoAlpha: 1, duration: .08}', t_close)
t_home = lens.fold(tl, '#fold', t_close, CHIP_AT, HOME_AT, d=.62)
F.leave_focus(tl, t_close + .06, (HOME_AT[0] + SRC[2] / 2 * HOME_AT[2], HOME_AT[1] + SRC[3] / 2 * HOME_AT[2]))
tl.set('#es-hot', '{autoAlpha: 1}', round(t_close + .66, 3))
tl.set('#fold', '{autoAlpha: 0}', round(t_close + .68, 3))
t_lift, t_fly = max(w('sec3', 'card') - .06, t_close + .7), w.event('sec3', 'moves', f'the card flies to {GOAL}', lead=.05)
t_fly = max(t_fly, round(t_lift + recipes.LIFT_D, 3))
t_land, _ = recipes.move_card(tl, '#es-hot', '#hot', t_lift, t_fly, DX, DY, ring=ACC, d_fly=.78)
snd.at(t_fly, 'whoosh')
room(t_fly + .12, d=.5)
gap(t_fly + .3, d=.5)
snd.at(t_land + .12, 'tick')
for a, b in (('#w-n1', '#w-n1b'), ('#w-n2', '#w-n2b')):
    tl.set(a, '{autoAlpha: 0}', t_land); tl.set(b, '{autoAlpha: 1}', t_land)
t_ring = w.event('sec3', 'room', 'the light on the landed card')
tl.fromto('#hot', f'{{boxShadow: "0 0 0 3px {T.rgba("accent", 1)}, 0 0 0 0px {T.rgba("accent", .5)}"}}',
          f'{{boxShadow: "0 0 0 1px {T.rgba("ink", .09)}, 0 0 0 22px {T.rgba("accent", 0)}", duration: .8, ease: "power2.out"}}', t_ring)      # the one glint of the film

# ───────────────────────── "Everyone on the sprint sees it land, so the reviewer can start right away." ─────────────────────────
t_all = w.event('sec4', 'Everyone', 'the column becomes one of three screens', lead=-.1)
tl.js(f'// {t_all}: the column turns out to be Alex\'s screen; Maya and Jo have the same board')
tl.to('#sc1', '{autoAlpha: 1, duration: .2}', t_all)
tl.set('#es-hot', '{autoAlpha: 0}', t_all + .22)
for sel in ('#w-col1', '#w-col2'):
    tl.to(sel, '{autoAlpha: 0, duration: .2}', t_all + .02)
rig.glide(t_all, SHOT['team'], d=.95)                                    # reason: the same board, on everyone's screen
for sid, side in (('sc0', 1), ('sc2', -1)):
    tl.enter(f'#{sid}', f'{{autoAlpha: 0, x: {side * (ui.SCREEN_W + SCREEN_GAP)}, scale: .9}}', '{autoAlpha: 1, x: 0, scale: 1, duration: .85, ease: "expo.out"}', t_all + .16)
    tl.init(f'#{sid}-c0-0', '{autoAlpha: 0}')
    for k in range(1, N2 + 1):
        tl.init(f'#{sid}-c0-{k}', f'{{y: {-SHIFT}}}')
t_toast = w.event('sec4', 'land', 'the card lands on every screen', lead=-.12)
for i, sid in enumerate(('sc0', 'sc2')):
    t0 = t_toast + i * .09
    for k in range(1, N2 + 1):
        tl.to(f'#{sid}-c0-{k}', '{y: 0, duration: .45, ease: "power3.inOut"}', t0 - .12)
    tl.enter(f'#{sid}-c0-0', '{autoAlpha: 0, y: -70, rotation: -4}', '{autoAlpha: 1, y: 0, rotation: 0, duration: .5, ease: "expo.out"}', t0)
    tl.set(f'#{sid}-n0', '{autoAlpha: 0}', t0 + .1); tl.set(f'#{sid}-n0b', '{autoAlpha: 1}', t0 + .1)
    snd.at(t0 + .05, 'tick', .5)
F.toast_at(tl, '#toast', t_toast + .1, w('sec4', 'reviewer') - .2)
snd.at(t_toast + .1, 'chime', .5)
t = rig.glide(w('sec4', 'reviewer') - .1, SHOT['alex'], d=.8)            # reason: the reviewer's turn
for sid, side in (('sc0', -1), ('sc2', 1)):
    tl.to(f'#{sid}', f'{{autoAlpha: 0, x: {side * 160}, duration: .4, ease: "power2.in"}}', t - .8)
t_rev = w.event('sec4', 'right', 'Alex opens the card', lead=.15)
tip = lambda wx, wy: (lambda p: (round(p[0] - 19, 1), round(p[1] - 10, 1)))(rig.scr(wx, wy, t))
ax, ay = tip(DST[0] + DST[2] * .6, DST[1] + DST[3] * .56)
tl.enter('#alex', f'{{autoAlpha: 0, x: {F.canvas[0] + 40}, y: {ay + 330}}}', f'{{autoAlpha: 1, x: {ax}, y: {ay}, duration: .5, ease: "power3.out"}}', t - .12)
tl.to('#alex svg', '{scale: .84, transformOrigin: "17% 9%", duration: .1, ease: "power2.in"}', t_rev)
tl.to('#alex svg', '{scale: 1, transformOrigin: "17% 9%", duration: .2, ease: "power2.out"}', t_rev + .102)
ring(t_rev + .04, '#sc1-c0-0', d=.2)
snd.at(t_rev + .05, 'click', .5)

# ───────────────────────── closing (series) ─────────────────────────
t_out = w.end['sec4'] + .35
OVER.append(F.closing(tl, t_out, (ax + 19, ay + 10), w('sec5', 'Orchard'), w('sec5', 'Plan')))
snd.at(t_out, 'whoosh', .45); snd.at(w('sec5', 'Orchard') - .25, 'tick', .6)

STYLE = f'''
      #es-slot{{border:2.5px dashed {T.rgba("accent", .85)};border-radius:{T.size("radius")}px;background:{T.rgba("accent", .07)}}}
      .pt-car{{display:inline-block;width:2.5px;height:26px;margin-right:-2.5px;background:{ACC};vertical-align:-5px}}
      #alex{{position:absolute;left:0;top:0;z-index:18}} #alex svg{{display:block;width:112px;height:112px;filter:drop-shadow(0 8px 12px rgba(10,27,19,.35))}}
      #alex b{{position:absolute;left:84px;top:84px;padding:9px 18px;border-radius:6px 22px 22px 22px;background:{ui.person("AL").replace("var(--or-p-al)", T.color("p_al"))};color:#fff;font:700 32px/1.1 "DM Sans",sans-serif}}
      #alex path{{fill:{T.color("p_al")}}}
''' + stage.cursor_css(S.theme)
w.write_timeline(S.out)                         # for df audit: the cues in SCRIPT.md against these events
F.write('command-palette', rig, tl, ''.join(WORLD), ''.join(OVER), STYLE, w.clips(), KIT, snd)
print(f'✓ generated: 01-story ({len(tl.T)} timeline lines) · index.html  total={F.total}')
