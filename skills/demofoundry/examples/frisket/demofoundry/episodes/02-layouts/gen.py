"""Frisket 02 · Layouts. Edit this, never the generated HTML.

  demofoundry gen <skills>/demofoundry/examples/frisket/demofoundry/episodes/02-layouts

Selling point 4 in kit/PRODUCT.md: the problem (a phone that the style overflows), Layouts, the pages
that fit and the one that does not, the fix, then update and export. The narration says only what the
picture cannot: the excess is on screen, so it is not read out, and nothing is summed up. It reuses Film 1's window, inspector, axis rows, My styles row and toast through kit/map.json; what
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
canvas = ui.layouts('w', HT, 'phone', {'phone': 'bad'}, ui.ticker('chn', OVER_STEPS), inner)        # the chip counts down with the mark

# the proofs Export proofs writes: one sheet a page, beside the window
PROOF_GAP = 50
PROOF_X, PROOF_Y = ui.WIN_W + 260, 120
PROOFS = [(f'pr{k}', page) for k, page in enumerate(('web', 'phone', 'poster'))]
PROOFS_BOX = (PROOF_X, PROOF_Y, 3 * ui.PROOF_W + 2 * PROOF_GAP, ui.PROOF_H)
SHOT = {
    'spec': F.frame((SP_X + ui.SHEET[0], ui.SHEET[1], ui.SHEET[2], 420), within=(0, 400, W, 640), fill=1.0),
    'phone': F.frame([ui.chip_rect(1), (ui.PHONE[0] - 10, ui.PHONE[1], ui.PHONE_W + 70, 400)], text=ui.TEXT_UI, fill=.97),
    # one held shot for the tabs, the three verdicts and the open page: clicking between pages moves no camera
    'pages': F.frame((ui.CANVAS_X, 0, ui.CANVAS_W, 500), text=ui.TEXT_UI, fill=1.0),
    # the word, the slider that fixes it and Update style, together
    'fix': F.frame([(ui.PHONE[0] - 10, LINE[1] - 120, ui.PHONE_W + 70, 330), ui.axis_rect(0), ui.axis_rect(1), ui.SAVE], text=ui.TEXT_UI, fill=.98),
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


# ───────────────────────── "Headline Tight looks right on the specimen. On a phone, it breaks." ─────────────────────────
# the film's headline runs off the frame at width 151 and is pulled in to fit, like the film
H0 = ui.Style('', 860, 151, -8, 144)
OVER_HTML = [SE.line('h0', 'One style. Every page.', 110, 80, 176, H0, T.color('world_ink'))]
SE.tune_in(tl, '#h0', H0, .1, d=.9)
t_in = w.event('sec0', 'Tight', 'the headline pulls in to fit the frame', lead=-.25)
SE.axes_to(tl, '#h0', ui.Style('', 860, 62, -8, 144), t_in, .45, 'expo.out')
F.rise(tl, '#sp-sheet', .25)
tl.init('#sp-canvas', f'{{backgroundColor: "{T.rgba("well", 0)}"}}')
t_cut = w.event('sec0', 'On', 'hard cut to the phone: the long word runs past its column')
tl.set('#h0', '{autoAlpha: 0}', t_cut)
rig.cut(t_cut, SHOT['phone'])                                                # reason: the same style, somewhere it breaks
snd.at(t_cut, 'tick', .5)
tl.init('#ov', '{autoAlpha: 0}')
tl.set('#ov', '{autoAlpha: 1}', t_cut)                                       # Frisket draws the excess as soon as the page shows
t_brk = w.event('sec0', 'breaks.', 'the long word is marked')
tl.fromto('#ph-l1', f'{{backgroundColor: "{T.rgba("over", 0)}"}}', f'{{backgroundColor: "{T.rgba("over", .12)}", duration: .3}}', t_brk)
tl.fromto('#ov', '{scaleY: 1, transformOrigin: "50% 50%"}', '{scaleY: 1.3, duration: .3, ease: "power2.out", yoyo: true, repeat: 1}', t_brk)

# ───────────────────────── "Layouts sets your style in real pages before anything ships." ─────────────────────────
t = rig.glide(w('sec1', 'Layouts') - .35, SHOT['pages'], d=.85)              # reason: where this is, and the other pages
tl.to('#ph-l1', f'{{backgroundColor: "{T.rgba("over", 0)}", duration: .4}}', t - .3)
t_lay = w.event('sec1', 'Layouts', 'the Layouts tab lights', lead=.3)
pulse(t_lay, '#w-tab-layouts', T.color('accent'))
t_real = w.event('sec1', 'real', 'the three pages light in turn')
for k in range(3):
    pulse(t_real + k * .14, f'#w-ch{k}', T.color('accent'))
    snd.at(t_real + k * .14, 'tick', .3)

# ───────────────────────── "The article fits. So does the poster. The phone doesn't." ─────────────────────────
for word, k, cue in (('article', 0, 'Web article opens; it fits'), ('poster.', 2, 'Poster opens; it fits'), ('phone', 1, 'Phone opens: the overflow')):
    tk = w.event('sec2', word, cue, lead=-.05)
    x, y, cw, ch = ui.chip_rect(k)
    (cur.enter if k == 0 else cur.to)(round(tk - .35, 3), x + 70, y + 30, .35)
    cur.click(tk); snd.at(tk, 'click', .5)
    page(tk + .05, ui.LAYOUTS[k])
    pulse(tk + .25, f'#w-ch{k}-{"bad" if k == 1 else "ok"}', T.color('over' if k == 1 else 'ok'))
cur.exit(w('sec2', "doesn't.") + .2)

# ───────────────────────── "Narrow the width until the long word fits." ─────────────────────────
t = rig.glide(w.end['sec2'] + .05, SHOT['fix'], d=.6)                       # reason: the word and the slider that fixes it, together
kx, ky = ui.knob(1, 62)
t_grab = w.event('sec3', 'Narrow', 'the hand takes the Width knob', lead=.1)
cur.enter(round(t_grab - .4, 3), kx, ky, d=.4)
cur.press(t_grab); snd.at(t_grab, 'click', .45)
t0 = round(t_grab + .1, 3)
t_fit = w.event('sec3', 'fits.', 'the word fits: the mark goes, the verdict turns to Fits')
d = round(t_fit - .1 - t0, 3)
SE.slide(tl, 'w', 1, 62, 42, t0, d, STEPS_W, 'sine.inOut')
SE.axis_to(tl, '#ph-head, #web .fr-v, #pp .fr-v', 'wdth', 42, t0, d, 'sine.inOut')
cur.to(t0, ui.knob(1, 42)[0], ky, d, ease='sine.inOut')
tl.to('#ov-hatch', f'{{scaleX: 0, duration: {d}, ease: "sine.inOut"}}', t0)
for k in range(1, len(STEPS_W)):
    for tid in ('ovn', 'chn'):
        SE.tick(tl, tid, len(STEPS_W), k, t0 + d * k / (len(STEPS_W) - 1))
tl.set('#w-edited', '{autoAlpha: 1}', t0)
cur.release(t_fit - .1); snd.at(t_fit - .1, 'tick', .5)
SE.tick(tl, 'w-cssv', 2, 1, t_fit - .1)
tl.to('#ov', '{autoAlpha: 0, duration: .25}', t_fit)
tl.fromto('#ph-l1', f'{{backgroundColor: "{T.rgba("ok", 0)}"}}', f'{{backgroundColor: "{T.rgba("ok", .14)}", duration: .3}}', t_fit)
tl.set('#w-ch1-bad', '{autoAlpha: 0}', t_fit); tl.set('#w-ch1-ok', '{autoAlpha: 1}', t_fit)
snd.at(t_fit, 'chime', .35)

# ───────────────────────── "Update style keeps it. Export proofs sends every page for review." ─────────────────────────
ux, uy = ui.SAVE[0] + ui.SAVE[2] / 2, ui.SAVE[1] + ui.SAVE[3] / 2
t_up = w.event('sec4', 'Update', 'Update style is clicked; the edited mark clears', lead=.1)
tl.to('#ph-l1', f'{{backgroundColor: "{T.rgba("ok", 0)}", duration: .3}}', t_up)
cur.to(round(t_up - .4, 3), ux, uy, .4)
cur.click(t_up); snd.at(t_up, 'click', .5)
tl.to('#w-edited', '{autoAlpha: 0, duration: .2}', t_up + .1)
SE.tick(tl, 'w-st3-n', 2, 1, t_up + .1)
cur.exit(t_up + .25)
t = rig.glide(t_up + .35, SHOT['export'], d=.5)                              # reason: the export is in the top bar
ex, ey = ui.EXPORT[0] + ui.EXPORT[2] / 2, ui.EXPORT[1] + ui.EXPORT[3] / 2
t_exp = w.event('sec4', 'Export', 'Export proofs is clicked', lead=.1)
cur.enter(round(t_exp - .4, 3), ex, ey, d=.4)
cur.click(t_exp); snd.at(t_exp, 'click', .5)
cur.exit(t_exp + .2)
t = rig.glide(t_exp + .15, SHOT['proofs'], d=.9)                            # reason: what it writes
t_fan = round(t_exp + .5, 3)                                                # as the camera arrives
t_every = w.event('sec4', 'every', 'one proof a page fans out', lead=round(t_fan + .24 - w('sec4', 'every'), 3))
for k, (pid, *_r) in enumerate(PROOFS):
    tk = round(t_fan + k * .12, 3)
    tl.enter(f'#{pid}', '{autoAlpha: 0}', '{autoAlpha: 1, duration: .1, ease: "none"}', tk)
    tl.fromto(f'#{pid}', f'{{y: 80, rotation: {(k - 1) * 4}}}', '{y: 0, rotation: 0, duration: .7, ease: "expo.out"}', tk)
    snd.at(tk, 'tick', .35)
OVER_HTML.append(ui.toast('toast', f'<b>3 proofs</b> · {T.text("exported")} for review'))
t_rev = w.event('sec4', 'review.', 'the toast: three proofs exported')
F.toast_at(tl, '#toast', t_rev - .2, w.end['sec4'] + .8)
snd.at(t_rev - .2, 'chime', .4)

# ───────────────────────── closing (series) ─────────────────────────
t_out = round(w.end['sec4'] + .95, 3)
cx = rig.scr(PROOF_X + 1.5 * ui.PROOF_W + PROOF_GAP, PROOF_Y, t_out)[0]
OVER_HTML.append(F.closing(tl, t_out, cx, w('sec5', 'Frisket.'), w('sec5', 'Tune')))
snd.at(t_out, 'whoosh', .4)

STYLE = ''
OVER_HTML += [SE.CURSOR]
HITS = (t_fit, t_rev, w('sec5', 'Frisket.'))
w.write_timeline(S.out)
F.write('layouts', rig, tl, ''.join(WORLD), ''.join(OVER_HTML), STYLE, w.clips(), KIT, snd, hits=HITS, back=BACK)
print(f'✓ generated: 01-story ({len(tl.T)} timeline lines) · index.html  total={F.total}')
