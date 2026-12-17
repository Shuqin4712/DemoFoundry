"""Frisket 02 · Layouts. Edit this, never the generated HTML.

  demofoundry gen <skills>/demofoundry/examples/frisket/demofoundry/episodes/02-layouts

Selling point 4 in kit/PRODUCT.md, in teaching order: the problem (a phone that the style overflows),
why Layouts, the pages that already fit, the one that does not, the fix, what you get, what happens
next. It reuses Film 1's window, inspector, axis rows, My styles row and toast through kit/map.json; what
is new is the Layouts view. The phone's headline carries the film. The numbers are measured: at 68 px,
weight 860, slant -8, optical size 96, "unforgettable" is 382.7 px wide at width 62 and 345.6 px at 42,
in a 346 px column (Chrome, Roboto Flex as cut in kit/theme/fonts).

"""
import os

from demofoundry import cues, hf, lens, sfx, studio

ROOT = os.path.dirname(os.path.abspath(__file__))
S = studio.Studio(ROOT)
SE = S.kit_module('series.py')
ui, T = SE.ui, SE.T
KIT = S.sync_kit()
w = cues.Cues(ROOT, 'voice/final')
F = SE.Series(S, w)
W, H = F.canvas
RULES = F.rules

# ───────────────────────── the case ─────────────────────────
HT = SE.HEADLINE_TIGHT
FIXED = ui.Style(HT.name, HT.wght, 42, HT.slnt, HT.opsz)
WORD_AT = {62: 382.69, 42: 345.64}                     # measured: "unforgettable" at 68 px in Headline Tight, by width
OVER = round(WORD_AT[62] - ui.PHONE_COL)               # 37
STEPS_W = SE.steps(62, 42, 9)
OVER_STEPS = [f'+{max(0, round(WORD_AT[62] - ui.PHONE_COL - (WORD_AT[62] - WORD_AT[42]) / 20 * (62 - int(v))))} px' for v in STEPS_W]
STYLES = SE.STYLES + [HT]
LAYERS = {'web': 'web', 'poster': 'pp', 'phone': 'ph'}          # the canvas draws one page at a time
COL_X = ui.PHONE[0] + ui.PHONE_PAD + ui.PHONE_COL                # the phone column's right edge, in the window
LINE = ui.phone_line(ui.LONG)
SP_X = -1700                                                     # the specimen of the opening, left of the window

inner = (ui.web_article('web', HT) + ui.poster_layout('pp', HT) + ui.phone_article('ph', HT)
         + ui.overflow_mark('ov', COL_X - ui.CANVAS_X, LINE[1] - ui.TOP_H + 4, LINE[3] - 6, OVER, ui.ticker('ovn', OVER_STEPS)))
canvas = ui.layouts('w', HT, 'phone', {'phone': 'bad'}, f'+{OVER} px', inner)

# the proofs Export proofs writes: one sheet a page, beside the window
PROOF_GAP = 50
PROOF_X, PROOF_Y = ui.WIN_W + 260, 120
PROOFS = [(f'pr{k}', page) for k, page in enumerate(('web', 'phone', 'poster'))]
PROOFS_BOX = (PROOF_X, PROOF_Y, 3 * ui.PROOF_W + 2 * PROOF_GAP, ui.PROOF_H)
SHOT = {
    'spec': F.frame((SP_X + ui.SHEET[0], ui.SHEET[1], ui.SHEET[2], 420), within=(0, 400, W, 640), fill=1.0),
    'phone': F.frame([ui.chip_rect(1), (ui.PHONE[0] - 10, ui.PHONE[1], ui.PHONE_W + 70, 400)], text=ui.TEXT_UI, fill=.97),
    'wide': F.wide,
    'chips': F.frame([ui.TABS['layouts'], ui.chip_rect(0), ui.chip_rect(2)], text=ui.TEXT_UI, fill=.96),
    'web': F.frame([ui.chip_rect(0), (ui.WEB[0], ui.WEB[1], ui.WEB[2], 360)], text=ui.TEXT_UI, fill=.97),      # the page's top: its headline
    'poster': F.frame([ui.chip_rect(2), (*ui.POSTER_PREVIEW[:3], 380)], text=ui.TEXT_UI, fill=.97),
    'fix': F.frame([(ui.PHONE[0] - 10, LINE[1] - 120, ui.PHONE_W + 70, 330), ui.axis_rect(0), ui.axis_rect(1)], text=ui.TEXT_UI, fill=.98),
    'update': F.frame((ui.INSP_X, ui.SAVE[1] - 110, ui.INSP_W, 290), text=ui.TEXT_UI, fill=.9),
    'row': F.frame([ui.styles_rect(4)], text=ui.TEXT_UI, fill=.8),
    'export': F.frame([ui.EXPORT, (ui.INSP_X - 160, 0, ui.INSP_W + 160, 330)], text=ui.TEXT_UI, fill=.9),
    'proofs': F.frame(PROOFS_BOX, fill=.94),
}

tl = hf.Timeline()
snd = sfx.Sound()
rig = lens.Rig(tl, SHOT['spec'], RULES)
rig.init_state()
cur = F.cursor(tl, rig)

WORLD = [
    f'<div class="es-layer fr-ui" id="sp" style="left:{SP_X}px;top:0">{ui.specimen("sp", HT)}</div>',
    ui.window('w', HT, STYLES, on=HT.name, name=HT.name, steps={1: STEPS_W}, view='layouts', canvas=canvas,
              button='update_style', edited=True, states=[HT, FIXED]),
    *(ui.proof(pid, FIXED, page, PROOF_X + k * (ui.PROOF_W + PROOF_GAP), PROOF_Y) for k, (pid, page) in enumerate(PROOFS)),
]
BACK = SE.world('day', 'world', HT)
for sel in ('#web', '#pp', '#w-edited', '#pr0', '#pr1', '#pr2'):
    tl.init(sel, '{autoAlpha: 0}')


def page(t, name, over=True):
    """The canvas shows one page, and its chip is the selected one: the product's state, set at one instant.
    ``over``: the phone still overflows, so its mark shows with it."""
    for k, n in enumerate(ui.LAYOUTS):
        tl.set(f'#{LAYERS[n]}', f'{{autoAlpha: {1 if n == name else 0}}}', t)
        tl.set(f'#w-ch{k}', f'{{className: "fr-chip{" is-on" if n == name else ""}"}}', t)
    tl.set('#ov', f'{{autoAlpha: {1 if name == "phone" and over else 0}}}', t)


def pulse(t, sel, colour):
    tl.to(sel, f'{{boxShadow: "0 0 0 3px {colour}", duration: .2, ease: "power2.out"}}', t)
    tl.to(sel, f'{{boxShadow: "0 0 0 0px {T.rgba("accent", 0)}", duration: .45}}', t + .9)


def click_chip(t, k):
    x, y, cw, ch = ui.chip_rect(k)
    F.click(tl, cur, snd, t, x + cw * .3, y + ch * .55, d=.4)
    page(t + .05, ui.LAYOUTS[k])


# ───────────────────────── "Headline Tight looks right on the specimen. On a phone, one long word can run off the screen." ─────────────────────────
# the film's headline runs off the frame at width 151 and is pulled in to fit, like the film
H0 = ui.Style('', 860, 151, -8, 144)
OVER_HTML = [SE.line('h0', 'One style. Every page.', 110, 80, 176, H0, T.color('world_ink'))]
SE.tune_in(tl, '#h0', H0, .1, d=.9)
t_in = w.event('sec0', 'Tight', 'the headline pulls in to fit the frame', lead=-.1)
SE.axes_to(tl, '#h0', ui.Style('', 860, 62, -8, 144), t_in, .6, 'expo.out')
F.rise(tl, '#sp-sheet', .25)
tl.init('#sp-canvas', f'{{backgroundColor: "{T.rgba("well", 0)}"}}')
t_cut = w.event('sec0', 'On', 'hard cut to the phone, where the long word runs off')
tl.set('#h0', '{autoAlpha: 0}', t_cut)
rig.cut(t_cut, SHOT['phone'])                                                # reason: the same style, somewhere it breaks
snd.at(t_cut, 'tick', .5)
t_run = w.event('sec0', 'run', 'the long word runs past the column')
tl.fromto('#ph-l1', f'{{backgroundColor: "{T.rgba("over", 0)}"}}', f'{{backgroundColor: "{T.rgba("over", .12)}", duration: .3}}', t_run)
tl.to('#ph-l1', f'{{backgroundColor: "{T.rgba("over", 0)}", duration: .4}}', w('sec1', 'Layouts') - .2)
pulse(w.event('sec0', 'screen.', 'the phone\'s verdict lights: the overflow'), '#w-ch1-bad', T.color('over'))

# ───────────────────────── "Layouts sets your style in real pages, so the problem shows here, not after launch." ─────────────────────────
t = rig.glide(w('sec1', 'Layouts') - .35, SHOT['chips'], d=.9)                # reason: where this is: Layouts, three pages
t_lay = w.event('sec1', 'Layouts', 'the Layouts tab lights', lead=.3)
pulse(t_lay, '#w-tab-layouts', T.color('accent'))
t_real = w.event('sec1', 'real', 'the three pages light in turn')
for k in range(3):
    pulse(t_real + k * .14, f'#w-ch{k}', T.color('accent'))
    snd.at(t_real + k * .14, 'tick', .3)
t_here = w.event('sec1', 'shows', 'the phone\'s overflow is the one that shows')
pulse(t_here, '#w-ch1-bad', T.color('over'))

# ───────────────────────── "The web article at 1280 pixels fits. So does the A2 poster." ─────────────────────────
t_web = w.event('sec2', 'web', 'Web article opens', lead=.05)
cur.enter(round(t_web - .5, 3), ui.chip_rect(0)[0] + 70, ui.chip_rect(0)[1] + 30, d=.45)
cur.click(t_web); snd.at(t_web, 'click', .5)
page(t_web + .05, 'web')
t = rig.glide(t_web + .1, SHOT['web'], d=.8)                                # reason: the page, beside its verdict
cur.exit(t_web + .2)
t_fit = w.event('sec2', 'fits.', 'the web article fits')
pulse(t_fit, '#w-ch0-ok', T.color('ok'))
t_a2 = w.event('sec2', 'A2', 'Poster opens', lead=-.1)
t = rig.glide(t_a2 - .6, SHOT['poster'], d=.55)                             # reason: the next page
cur.enter(round(t_a2 - .05 - .4, 3), ui.chip_rect(2)[0] + 70, ui.chip_rect(2)[1] + 30, d=.4)
cur.click(t_a2); snd.at(t_a2, 'click', .5)
page(t_a2 + .05, 'poster')
pulse(w.event('sec2', 'poster.', 'the poster fits'), '#w-ch2-ok', T.color('ok'))
cur.exit(t_a2 + .25)

# ───────────────────────── "The phone is 390 pixels wide, and unforgettable runs 37 pixels past its column." ─────────────────────────
t_ph = w.event('sec3', 'phone', 'Phone opens', lead=.1)
t = rig.glide(t_ph - .55, SHOT['phone'], d=.55)                              # reason: the page that breaks
cur.enter(round(t_ph - .4, 3), ui.chip_rect(1)[0] + 70, ui.chip_rect(1)[1] + 30, d=.4)
cur.click(t_ph); snd.at(t_ph, 'click', .5)
page(t_ph + .05, 'phone')
cur.exit(t_ph + .25)
tl.init('#ov', '{autoAlpha: 0}')
t_word = w.event('sec3', 'unforgettable', 'the long word is marked')
tl.to('#ph-l1', f'{{backgroundColor: "{T.rgba("over", .12)}", duration: .3}}', t_word)
t_37 = w.event('sec3', '37', 'the overflow is drawn: +37 px', lead=-.1)
tl.enter('#ov-hatch', '{scaleX: 0}', '{scaleX: 1, duration: .5, ease: "expo.out"}', t_37)
tl.enter('#ov-n', '{autoAlpha: 0, y: 10}', '{autoAlpha: 1, y: 0, duration: .4, ease: "expo.out"}', t_37 + .1)
snd.at(t_37, 'tick', .5)
t_col = w.event('sec3', 'column.', 'the column edge is drawn down the headline')
tl.fromto('#ov', '{scaleY: 1, transformOrigin: "50% 50%"}', '{scaleY: 1.35, duration: .35, ease: "power2.out", yoyo: true, repeat: 1}', t_col)

# ───────────────────────── "Pull Width from 62 down to 42. The word comes back inside, and the weight stays at 860." ─────────────────────────
t = rig.glide(w.end['sec3'] + .05, SHOT['fix'], d=.7)                     # reason: the word and the slider that fixes it, together
kx, ky = ui.knob(1, 62)
t_grab = w.event('sec4', 'Width', 'the hand takes the Width knob', lead=.05)
cur.enter(round(t_grab - .4, 3), kx, ky, d=.4)
cur.press(t_grab); snd.at(t_grab, 'click', .45)
t0 = t_grab + .1
t_42 = w.event('sec4', '42.', 'Width lands on 42', lead=.3)
d = round(t_42 - t0, 3)
SE.slide(tl, 'w', 1, 62, 42, t0, d, STEPS_W, 'sine.inOut')
SE.axis_to(tl, '#ph-head, #web .fr-v, #pp .fr-v', 'wdth', 42, t0, d, 'sine.inOut')
cur.to(t0, ui.knob(1, 42)[0], ky, d, ease='sine.inOut')
tl.to('#ov-hatch', f'{{scaleX: 0, duration: {d}, ease: "sine.inOut"}}', t0)
for k in range(1, len(STEPS_W)):
    SE.tick(tl, 'ovn', len(STEPS_W), k, t0 + d * k / (len(STEPS_W) - 1))
tl.set('#w-edited', '{autoAlpha: 1}', t0)
cur.release(t_42); snd.at(t_42, 'tick', .5)
SE.tick(tl, 'w-cssv', 2, 1, t_42)
cur.exit(t_42 + .4)
t_in = w.event('sec4', 'inside,', 'the phone fits: the mark goes, the chip says Fits')
tl.to('#ov', '{autoAlpha: 0, duration: .25}', t_in)
tl.to('#ph-l1', f'{{backgroundColor: "{T.rgba("ok", .14)}", duration: .3}}', t_in)
tl.set('#w-ch1-bad', '{autoAlpha: 0}', t_in); tl.set('#w-ch1-ok', '{autoAlpha: 1}', t_in)
pulse(t_in, '#w-ch1-ok', T.color('ok'))
snd.at(t_in, 'chime', .35)
t_wt = w.event('sec4', 'weight', 'Weight still reads 860')
pulse(t_wt, '#w-val0', T.color('accent'))

# ───────────────────────── "All three layouts now fit, with one style." ─────────────────────────
tl.to('#ph-l1', f'{{backgroundColor: "{T.rgba("ok", 0)}", duration: .3}}', w('sec5', 'All'))
for word, name, shot in (('three', 'web', 'web'), ('layouts', 'poster', 'poster'), ('fit,', 'phone', 'phone')):
    tc = w.event('sec5', word, f'hard cut: the {name} page, and Fits')
    rig.cut(tc, SHOT[shot])                                                  # reason: one shot a page, cut on its word
    page(tc, name, over=False)
    snd.at(tc, 'tick', .4)
t_one = w.event('sec5', 'one', 'every page says Fits, with one style')
for k in range(3):
    pulse(t_one + k * .06, f'#w-ch{k}-ok', T.color('ok'))

# ───────────────────────── "Update style keeps the change, and Export proofs sends all three pages for review." ─────────────────────────
rig.cut(w('sec6', 'Update') - .45, SHOT['update'])                          # reason: the button that keeps it
ux, uy = ui.SAVE[0] + ui.SAVE[2] / 2, ui.SAVE[1] + ui.SAVE[3] / 2
t_up = w.event('sec6', 'Update', 'Update style is clicked', lead=.15)
cur.enter(round(t_up - .4, 3), ux, uy, d=.4)
cur.click(t_up); snd.at(t_up, 'click', .5)
tl.to('#w-edited', '{autoAlpha: 0, duration: .2}', t_up + .1)
cur.exit(t_up + .25)
t = rig.glide(t_up + .2, SHOT['row'], d=.5)                                  # reason: the style it changed
t_keep = w.event('sec6', 'keeps', 'Headline Tight\'s numbers change to 42', lead=.3)
SE.tick(tl, 'w-st3-n', 2, 1, t_keep)
SE.axis_to(tl, '#w-st3-ag', 'wdth', 42, t_keep - .2, .4, 'power2.inOut')
pulse(t_keep, '#w-st3', T.color('accent'))
t = rig.glide(t_keep + .3, SHOT['export'], d=.5)                  # reason: the export is in the top bar
ex, ey = ui.EXPORT[0] + ui.EXPORT[2] / 2, ui.EXPORT[1] + ui.EXPORT[3] / 2
t_exp = w.event('sec6', 'Export', 'Export proofs is clicked', lead=.1)
cur.enter(round(t_exp - .4, 3), ex, ey, d=.4)
cur.click(t_exp); snd.at(t_exp, 'click', .5)
cur.exit(t_exp + .2)
t = rig.glide(t_exp + .15, SHOT['proofs'], d=.9)                            # reason: what it writes
t_fan = round(t_exp + .5, 3)                                                # as the camera arrives
t_three = w.event('sec6', 'three', 'the three proofs fan out', lead=round(t_fan + .24 - w('sec6', 'three'), 3))
for k, (pid, *_r) in enumerate(PROOFS):
    tk = round(t_fan + k * .12, 3)
    tl.enter(f'#{pid}', '{autoAlpha: 0}', '{autoAlpha: 1, duration: .1, ease: "none"}', tk)
    tl.fromto(f'#{pid}', f'{{y: 80, rotation: {(k - 1) * 4}}}', '{y: 0, rotation: 0, duration: .7, ease: "expo.out"}', tk)
    snd.at(tk, 'tick', .35)
OVER_HTML.append(ui.toast('toast', f'<b>3 proofs</b> · {T.text("exported")} for review'))
t_rev = w.event('sec6', 'review.', 'the toast: three proofs exported')
F.toast_at(tl, '#toast', t_rev - .2, w.end['sec6'] + .2)
snd.at(t_rev - .2, 'chime', .4)

# ───────────────────────── closing (series) ─────────────────────────
t_out = w.end['sec6'] + .25
cx = rig.scr(PROOF_X + 1.5 * ui.PROOF_W + PROOF_GAP, PROOF_Y, w.end['sec6'])[0]
OVER_HTML.append(F.closing(tl, t_out, cx, w('sec7', 'Frisket.'), w('sec7', 'Tune')))
snd.at(t_out, 'whoosh', .4)

STYLE = ''
OVER_HTML += [SE.CURSOR]
HITS = (t_in, w('sec5', 'fit,'), t_rev, w('sec7', 'Frisket.'))
w.write_timeline(S.out)
F.write('layouts', rig, tl, ''.join(WORLD), ''.join(OVER_HTML), STYLE, w.clips(), KIT, snd, hits=HITS, back=BACK)
print(f'✓ generated: 01-story ({len(tl.T)} timeline lines) · index.html  total={F.total}')
