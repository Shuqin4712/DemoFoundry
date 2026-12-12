"""Orchard 02 · Automations. Edit this, never the generated HTML.

  demofoundry gen <skills>/demofoundry/examples/orchard/demofoundry/episodes/02-automations

Selling point 2 in kit/PRODUCT.md: reviews that start themselves. Teaching order: the problem
(a card waits until someone remembers), the rule, where it lives, writing it as a sentence,
an ordinary drag, and what now happens by itself. Same worlds, opening and closing as every
Orchard film (kit/series.py); time passing is told with the orchard's own light.
"""
import os

from demofoundry import cues, hf, lens, light, look, polish, recipes, sfx, stage, studio

ROOT = os.path.dirname(os.path.abspath(__file__))
S = studio.Studio(ROOT)
SE = S.kit_module('series.py')
ui, T = SE.ui, SE.T
KIT = S.sync_kit()
w = cues.Cues(ROOT, 'voice/final')
F = SE.Series(S, w)
COLS, RULES = SE.BOARD, F.rules
ACC = T.color('accent')

# ───────────────────────── world ─────────────────────────
WAITING, MOVING = (2, 0), (1, 0)                # the report card waits; the onboarding card is the one dragged
WAIT_CARD, HOT_CARD = COLS[2].cards[0], COLS[1].cards[0]
WAIT, SRC = ui.card_rect(COLS, *WAITING), ui.card_rect(COLS, *MOVING)
DST = ui.slot_rect(COLS, 2, 0, HOT_CARD)
DX, DY = DST[0] - SRC[0], DST[1] - SRC[1]
SHIFT = ui.card_h(HOT_CARD) + ui.CARD_GAP
N1, N2 = len(COLS[1].cards), len(COLS[2].cards)
GOAL = T.text('review')
BTN = ui.AUTO_BTN
RULE = [
    ('When', [('trig', 'Pick a trigger', 'Card moves to'),
              ('stat', 'Pick a status', f'<span class="or-ring" style="border-color:{T.var("ring_review")}"></span>{GOAL}')]),
    ('Then', [('act1', 'Add an action', 'Assign'), ('who', 'Someone', f'{ui.avatar("AL")}Alex Lee')]),
    ('And', [('act2', 'Add an action', 'Notify'), ('chan', 'A channel', T.text('channel'))]),
]
AUTO_BOX = (0, 0, ui.AUTO_W, ui.automation_h(len(RULE)))
CHAN = (ui.col_x(2) + ui.COL_W + 36, ui.BOARD_Y, ui.CHAN_W, 312)

top_of = lambda a, b, h=470: (ui.col_x(a), ui.BOARD_Y, ui.col_x(b) + ui.COL_W - ui.col_x(a), h)
SHOT = {
    'wait': F.top_at(lens.frame(top_of(2, 2, 300), RULES, text=ui.TEXT_BODY, fill=.84), ui.BOARD_Y, 60),
    'button': lens.frame((BTN[0] - 30, 0, ui.WIN_W - BTN[0] + 30, 190), RULES, text=ui.TEXT_BAR, fill=1.0, anchor='centre'),
    'auto': lens.frame(AUTO_BOX, RULES, text=ui.TEXT_ROW, fill=.9, anchor='centre'),
    'move': lens.frame(top_of(1, 2, 490), RULES, text=ui.TEXT_BODY, fill=1.0, keep=top_of(1, 2, 400), name='move'),
    'result': F.top_at(lens.frame((ui.col_x(2), ui.BOARD_Y, CHAN[0] + CHAN[2] - ui.col_x(2), 400), RULES, text=ui.TEXT_BODY, fill=1.0), ui.BOARD_Y, 70),
}

tl = hf.Timeline()
snd = sfx.Sound()
rig = lens.Rig(tl, F.macro(WAIT), RULES)
rig.init_state()
cur = stage.Cursor(tl, rig, size=S.theme.cursor_size)
cur.init_state()


def layer(lid, rect, html):
    return (f'<div class="es-layer" id="{lid}" data-layout-allow-overlap="" data-layout-allow-occlusion="" '
            f'style="left:{rect[0]}px;top:{rect[1]}px;width:{rect[2]}px;height:{rect[3]}px">{html}</div>')


WAIT_TXT = ('Waiting 1 day', 'Waiting 2 days', 'Waiting 3 days')
WORLD = [
    ui.window('w', COLS, skip={WAITING, MOVING}, counts2={1: N1 - 1, 2: N2 + 1}),
    ui.channel('ch', *CHAN[:2], CHAN[3], [
        ('m0', 'MK', '9:12', 'Sprint demo is on Thursday at 3.'),
        ('m1', None, 'just now', f'<b>@Alex</b> {HOT_CARD.title} is ready for your review.'),
        ('m2', 'AL', 'just now', 'On it.')]),
    layer('es-hot', WAIT, ui.card('wait', WAIT_CARD)
          + '<div class="es-tags">' + ''.join(ui.badge(f'wait{i}', t, 'wait') for i, t in enumerate(WAIT_TXT)) + ui.badge('wrule', 'Ask a reviewer, every time', 'rule') + '</div>'),
    layer('es-drag', SRC, ui.card('drag', HOT_CARD)
          + f'<div class="es-tags">{ui.badge("ran", "Automation ran")}{ui.badge("now", "Review asked just now", "ok")}</div>'),
]
OVER = [light.nights_html(),
        F.held('auto-at', ui.automation('au', 0, 0, RULE), 0, 0, SHOT['auto']),
        stage.cursor_svg(S.theme).replace('id="es-cur"', 'id="es-cur" data-layout-allow-overflow=""')]
for sel in ('#au', '#wait0', '#wait1', '#wait2', '#wrule', '#ran', '#now', '#w-n1b', '#w-n2b', '#ch', '#ch-m1', '#ch-m2', '#es-drag'):
    tl.init(sel, '{autoAlpha: 0}')


def tag_in(sel, t, d=.42):
    """A tag pops on the card's edge."""
    tl.enter(sel, '{autoAlpha: 0, scale: .6, y: 10, transformOrigin: "100% 100%"}', f'{{autoAlpha: 1, scale: 1, y: 0, duration: {d}, ease: "back.out(1.9)"}}', t)


# ───────────────────────── "A card lands in In review, and then it waits, until someone remembers to ask for a review." ─────────────────────────
OVER.insert(0, F.opening(tl, rig, WAIT, 'Let the board do the follow-up.', 6, ['follow-up'],
                         pull_at=w('sec0', 'A') - .08, out_at=w('sec0', 'review') + .1, apart={WAITING, MOVING}, extra=('es-drag',)))
snd.at(.1, 'tick', .5); snd.at(w('sec0', 'A'), 'whoosh', .35)
t = rig.glide(w('sec0', 'review') + .22, SHOT['wait'], d=.95)            # reason: close to the card nobody is looking at
F.spotlight(tl, t - .5, w('sec1', 'rule') + .2, apart={WAITING, MOVING})
tl.to('#es-drag', '{opacity: .38, duration: .3}', t - .5); tl.to('#es-drag', '{opacity: 1, duration: .35}', w('sec1', 'rule') + .2)
t_wait = w.event('sec0', 'waits,', 'the waiting badge appears')
tag_in('#wait0', t_wait)
snd.at(t_wait, 'pop', .3)
t_n1, t_n2 = w('sec0', 'until') + .42, w('sec0', 'remembers') + .02       # two nights go by
tl.js(f'// nights at {round(t_n1, 2)} and {round(t_n2, 2)}: the light leaves and comes back, the card is still there')
light.nights(tl, (t_n1, t_n2), d=.6)
for i, tn in ((1, t_n1), (2, t_n2)):
    tl.set(f'#wait{i - 1}', '{autoAlpha: 0}', tn); tl.set(f'#wait{i}', '{autoAlpha: 1}', tn)
    snd.at(tn, 'tick', .3)
t_ask = w('sec0', 'ask')
tl.to('#wait2', '{scale: 1.14, duration: .22, ease: "power2.out", yoyo: true, repeat: 1, transformOrigin: "100% 100%"}', t_ask)

# ───────────────────────── "An automation turns that reminder into a rule. Open Automations from the top bar." ─────────────────────────
t_turn = w.event('sec1', 'turns', 'the waiting badge becomes a rule')
tl.to('#wait2', '{autoAlpha: 0, scaleX: 1.5, scaleY: 1, duration: .16, ease: "power2.in", transformOrigin: "100% 50%"}', t_turn)
tl.enter('#wrule', '{autoAlpha: 0, scaleX: .6, transformOrigin: "100% 50%"}', '{autoAlpha: 1, scaleX: 1, duration: .4, ease: "expo.out"}', t_turn + .12)
snd.at(t_turn + .12, 'spark', .4)
tl.to('#wrule', '{autoAlpha: 0, y: -8, duration: .25, ease: "power2.in"}', w('sec1', 'rule') + .25)
t = rig.glide(w('sec1', 'rule') + .1, SHOT['button'], d=.8)               # reason: where Automations lives
BTN_C = (BTN[0] + BTN[2] * .6, BTN[1] + BTN[3] * .62)
cur.enter(t, *BTN_C, d=.3)
t_btn = max(w.event('sec1', 'Automations', 'Automations clicked in the top bar', lead=.1), t + .32)
tl.fromto('#w-autobtn', f'{{boxShadow: "0 0 0 0px {T.rgba("accent", 0)}"}}', f'{{boxShadow: "0 0 0 4px {T.rgba("accent", .9)}", duration: .22, ease: "power2.out"}}', t_btn - .16)
cur.click(t_btn)
snd.at(t_btn, 'click')

# the click opens the dark world: a rule is being written
t_open = round(t_btn + .16, 3)
bx, by, _ = F.place(*BTN_C, SHOT['button'])
t_dark = F.enter_focus(tl, t_open, (bx, by))
snd.at(t_open, 'whoosh', .5); snd.at(t_open + .2, 'pop')
tl.to('#es-cur', '{autoAlpha: 0, duration: .14}', t_open + .12)
tl.enter('#au', '{y: 74, scale: .9, transformOrigin: "60% 0%"}', '{y: 0, scale: 1, duration: .65, ease: "expo.out"}', t_open + .27)
tl.to('#au', '{autoAlpha: 1, duration: .1}', t_open + .27)                # solid at once: a half-clear panel over two worlds is mud
F.isolate(tl, t_dark, (1, 2), d=.01)                                      # under the dark, the window clears down to the two columns
tl.set('#w-autobtn', '{clearProps: "boxShadow"}', t_dark)
rig.glide(t_dark, SHOT['move'], d=.6)                                     # and the camera goes to where the rule will act

# ───────────────────────── "When a card moves to In review, assign Alex, and notify the review channel. Then save the rule." ─────────────────────────
for chip, word, n, what in (('trig', 'moves', 1, 'When Card moves to'), ('stat', 'review,', 1, GOAL),
                            ('act1', 'assign', 1, 'Then Assign'), ('who', 'Alex,', 1, 'Alex Lee'),
                            ('act2', 'notify', 1, 'And Notify'), ('chan', 'channel.', 1, T.text('channel'))):
    tc = w.event('sec2', word, f'chip fills: {what}', lead=-.05, n=n)
    tl.to(f'#au-{chip}-e', '{autoAlpha: 0, duration: .1}', tc)
    tl.enter(f'#au-{chip}-f', '{autoAlpha: 0, scale: .8, transformOrigin: "0% 50%"}', '{autoAlpha: 1, scale: 1, duration: .4, ease: "back.out(1.7)"}', tc)
    snd.at(tc, 'click', .3)
ax, ay, ak = F.place(0, 0, SHOT['auto'])
sx, sy = ax + (ui.AUTO_W - 70) * ak, ay + (AUTO_BOX[3] - 34) * ak         # Save rule, on the screen
t_save = w.event('sec2', 'save', 'the rule switches on and Save rule is pressed', lead=.12)
tl.set('#es-cur', f'{{x: {round(sx - cur.tipx, 1)}, y: {cur.below}, autoAlpha: 1}}', t_save - .62)
tl.to('#es-cur', f'{{y: {round(sy - cur.tipy, 1)}, duration: .46, ease: "power3.out"}}', t_save - .62)
cur.click(t_save)
tl.to('#au-save', '{scale: .94, duration: .1, ease: "power2.in"}', t_save)
tl.to('#au-save', '{scale: 1, duration: .2, ease: "power2.out"}', t_save + .11)
tl.to('#au-on', '{opacity: 1, duration: .22}', t_save + .12)
tl.to('#au-knob', '{x: 21, duration: .32, ease: "power3.out"}', t_save + .12)
snd.at(t_save, 'click'); snd.at(t_save + .2, 'spark', .35)
cur.exit(t_save + .4)
t_close = w.end['sec2'] + .1
hx, hy, _ = F.place(DST[0] + DST[2] / 2, DST[1] + DST[3] / 2, SHOT['move'])
tl.to('#au', '{autoAlpha: 0, duration: .12}', t_close + .28)
tl.to('#au', f'{{scale: .34, x: {round((hx - ax) / ak - 110, 1)}, y: {round((hy - ay) / ak - 60, 1)}, transformOrigin: "0% 0%", duration: .4, ease: "power3.in"}}', t_close)   # into the column it now watches
F.leave_focus(tl, t_close + .12, (hx, hy))

# ───────────────────────── "Now drag any card into review, and the rule runs on its own." ─────────────────────────
GRAB = (SRC[0] + SRC[2] * .56, SRC[1] + SRC[3] * .58)
t_drag = max(w.event('sec3', 'drag', 'the cursor grabs the onboarding card', lead=.05), t_close + 1.06)
cur.enter(round(t_drag - .42, 3), *GRAB, d=.36)
cur.press(t_drag)
snd.at(t_drag, 'click')
recipes.lift(tl, '#es-drag', '#drag', t_drag, ring=ACC, z=0, tilt=-3, d=.25)
t_go = t_drag + .16
d_go = round(max(.7, w('sec3', 'review,') + .25 - t_go), 3)
cur.to(t_go, GRAB[0] + DX, GRAB[1] + DY, d_go, ease='power3.inOut')
tl.to('#es-drag', f'{{x: {DX}, y: {DY}, duration: {d_go}, ease: "power3.inOut"}}', t_go)
snd.at(t_go + .1, 'whoosh', .3)
tl.to('#es-hot', f'{{y: {SHIFT}, duration: .5, ease: "power3.inOut"}}', t_go + .2)      # the column makes room, the bottom card first
for k in range(1, N2):
    tl.to(f'#w-c2-{k}', f'{{y: {SHIFT}, duration: .5, ease: "power3.inOut"}}', t_go + .16)
tl.to('#w-colbg2', f'{{height: "+={SHIFT}", duration: .5, ease: "power3.inOut"}}', t_go + .16)
for k in range(1, N1):
    tl.to(f'#w-c1-{k}', f'{{y: {-SHIFT}, duration: .5, ease: "power3.inOut"}}', t_go + .3 + k * .035)
tl.to('#w-colbg1', f'{{height: "-={SHIFT}", duration: .5, ease: "power3.inOut"}}', t_go + .3)
t_drop = round(t_go + d_go, 3)
cur.release(t_drop)
recipes.land(tl, '#es-drag', '#drag', t_drop)
snd.at(t_drop, 'tick')
for a, b in (('#w-n1', '#w-n1b'), ('#w-n2', '#w-n2b')):
    tl.set(a, '{autoAlpha: 0}', t_drop); tl.set(b, '{autoAlpha: 1}', t_drop)
cur.exit(t_drop + .25)
t_run = w.event('sec3', 'runs', 'Automation ran on the card', lead=-.08)
tag_in('#ran', t_run)
tl.fromto('#drag', f'{{boxShadow: "0 0 0 3px {T.rgba("accent", 1)}, 0 0 0 0px {T.rgba("accent", .5)}"}}',
          f'{{boxShadow: "0 0 0 1px {T.rgba("ink", .09)}, 0 0 0 22px {T.rgba("accent", 0)}", duration: .8, ease: "power2.out"}}', t_run)      # the one glint of the film
snd.at(t_run, 'spark', .6)

# ───────────────────────── "Alex is asked right away, and the channel hears about it, with no reminder from anyone." ─────────────────────────
tl.to('#w-col1', '{autoAlpha: 0, duration: .4, ease: "power2.inOut"}', w('sec4', 'Alex') - .2)
rig.glide(w('sec4', 'Alex') - .25, SHOT['result'], d=.85)                 # reason: the two things the rule did, side by side
t_asked = w.event('sec4', 'asked', 'the card is assigned to Alex', lead=.1)
tl.to('#drag-who', '{scaleX: 0, duration: .13, ease: "power2.in"}', t_asked)
tl.set('#drag-who .or-av', f'{{backgroundColor: "{T.color("p_al")}", innerText: "AL"}}', t_asked + .13)
tl.to('#drag-who', '{scaleX: 1, duration: .16, ease: "power2.out"}', t_asked + .13)
tl.to('#drag-who', '{scale: 1.7, duration: .22, ease: "power2.out", yoyo: true, repeat: 1}', t_asked + .3)
snd.at(t_asked + .13, 'pop', .4)
t_chan = w.event('sec4', 'channel', 'Orchard posts in the channel')
tl.enter('#ch', '{autoAlpha: 0, x: 130}', '{autoAlpha: 1, x: 0, duration: .65, ease: "expo.out"}', w('sec4', 'Alex') + .12)
for m, tm, s_ in (('m1', t_chan + .12, 'chime'), ('m2', w('sec4', 'no') + .05, 'pop')):
    tl.enter(f'#ch-{m}', '{autoAlpha: 0, y: 26}', '{autoAlpha: 1, y: 0, duration: .45, ease: "expo.out"}', tm)
    snd.at(tm, s_, .45)
t_now = w.event('sec4', 'reminder', 'recall: asked just now, against three days', lead=-.05)
tl.to('#ran', '{autoAlpha: 0, duration: .14}', t_now - .08)
tag_in('#now', t_now)
tag_in('#wait2', t_now + .22)                                             # the hook's three days, right below it
snd.at(t_now, 'tick', .35)

# ───────────────────────── closing (series) ─────────────────────────
t_out = w.end['sec4'] + .5
ex, ey, _ = F.place(DST[0] + DST[2] - 24, DST[1] + DST[3] - 24, SHOT['result'])
OVER.append(F.closing(tl, t_out, (ex, ey), w('sec5', 'Orchard.'), w('sec5', 'Plan')))          # opens from Alex, who is on it
snd.at(t_out, 'whoosh', .45); snd.at(w('sec5', 'Orchard.') - .25, 'tick', .6)

STYLE = '''
      .es-tags{position:absolute;right:-8px;top:-16px}
      .es-tags .or-badge{right:0;top:0}
''' + stage.cursor_css(S.theme)
w.write_timeline(S.out)                         # for df audit: the cues in SCRIPT.md against these events
F.write('automations', rig, tl, ''.join(WORLD), ''.join(OVER), STYLE, w.clips(), KIT, snd)
print(f'✓ generated: 01-story ({len(tl.T)} timeline lines) · index.html  total={F.total}')
