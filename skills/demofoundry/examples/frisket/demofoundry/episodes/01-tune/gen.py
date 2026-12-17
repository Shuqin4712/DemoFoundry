"""Frisket 01 · Tune. Edit this, never the generated HTML.

  demofoundry gen <skills>/demofoundry/examples/frisket/demofoundry/episodes/01-tune

The product intro: selling points 1 to 3 in kit/PRODUCT.md as payoffs in a row, each a few seconds
from action to visible result. Drag the axes and the letters change (one hard cut per axis), keep the
setting as Headline Tight, export the poster. The specimen carries the film from its first frame to
the poster wall. The worlds, type, transitions, closing and score come from kit/series.py; every event
hangs on a narration word, every shot is computed from the components' boxes, every colour and label
is a token.

Written here beyond the engine: the wall of posters in the other styles (sec5), which only this film has.
"""
import os

from demofoundry import cues, fx, hf, lens, polish, sfx, studio

ROOT = os.path.dirname(os.path.abspath(__file__))
S = studio.Studio(ROOT)
SE = S.kit_module('series.py')
ui, T = SE.ui, SE.T
KIT = S.sync_kit()
w = cues.Cues(ROOT, 'voice/final')            # w('sec1', 'drag') = global time of that word
F = SE.Series(S, w)
W, H = F.canvas
RULES = F.rules

# ───────────────────────── the case ─────────────────────────
D, HT = ui.DEFAULT, SE.HEADLINE_TIGHT
# the four drags, one axis each, and the style after each
DRAGS = [(0, 400, 860), (1, 100, 62), (2, 0, -8), (3, 14, 96)]
STATES = [D]
for i, _, v in DRAGS:
    STATES.append(ui.Style('', **{**{a.tag: STATES[-1].value(a.tag) for a in ui.AXES}, ui.AXES[i].tag: v}))
STEPS = {0: SE.steps(400, 860, 14), 1: SE.steps(100, 62, 8), 2: SE.steps(0, -8, 5), 3: SE.steps(14, 96, 10)}
STYLES = SE.STYLES + [HT]
NEW_ROW = ui.style_rect(3)
NAME = HT.name
SHEET_V = '#w-sheet, #day-glyph'               # everything that follows the axes: the specimen, the wall's letters

# the poster Export poster writes, beside the window; then the wall of the other styles' posters
PX, PY, PGAP = ui.WIN_W + 800, 26, 80
WALL = [('pw0', SE.STYLES[0], PX - ui.POSTER_W - PGAP, 150), ('pw1', SE.STYLES[1], PX + ui.POSTER_W + PGAP, 150),
        ('pw2', SE.STYLES[2], PX + 2 * (ui.POSTER_W + PGAP), 104)]
POSTER = (PX, PY, ui.POSTER_W, ui.POSTER_H)

SHOT = {
    'open': F.frame((ui.SHEET[0], ui.SHEET[1], ui.SHEET[2], 420), within=(0, 470, W, 560), fill=1.0),
    'drag': F.frame([(ui.SHEET[0] + 300, ui.HERO_Y - 6, 440, ui.HERO_RECT[3] + 12), ui.axes_rect()], text=ui.TEXT_UI, fill=.98),
    'ax': [F.frame([(ui.SHEET[0] + 260, ui.HERO_Y - 6, 520, ui.HERO_RECT[3] + 12), ui.axis_rect(i)], text=ui.TEXT_UI, fill=1.0) for i in range(4)],
    'save': F.frame((ui.INSP_X - 30, ui.AXES_Y + 2 * ui.AXIS_H, ui.INSP_W + 60, ui.POP[1] + ui.POP_H - ui.AXES_Y - 2 * ui.AXIS_H + 10), text=ui.TEXT_UI, fill=.94),
    'styles': F.frame([ui.styles_rect(4), (ui.SHEET[0], ui.SHEET[1], 520, 330)], text=ui.TEXT_UI, fill=.96),
    'export': F.frame([ui.EXPORT, (ui.INSP_X - 160, 0, ui.INSP_W + 160, 330)], text=ui.TEXT_UI, fill=.9),
    'poster': F.frame(POSTER, fill=.9, within=(60, 54, 1180, 972)),
    'wall': F.frame([(WALL[0][2], PY, WALL[2][2] + ui.POSTER_W - WALL[0][2], ui.POSTER_H)], fill=.96),
}
SHOT['wall_in'] = SHOT['wall'].but(s=SHOT['wall'].s * 1.06)

tl = hf.Timeline()
snd = sfx.Sound()
rig = lens.Rig(tl, SHOT['open'], RULES)
rig.init_state()
cur = F.cursor(tl, rig)

WORLD = [
    ui.window('w', D, STYLES, steps=STEPS, skip_styles={3}, states=STATES),
    f'<div class="es-layer" id="new-row" style="left:0;top:{NEW_ROW[1]}px">{ui.style_row("nr", HT, on=True)}</div>',
    ui.new_style('pop', HT, '<span class="pt-car" id="pt-caret0"></span>' + fx.typing_html(NAME, 'pt'), ui.POP[0], ui.POP[1]),
    ui.poster('po', HT, PX, PY),
    *(ui.poster(pid, s, x, PY, size) for pid, s, x, size in WALL),
]
BACK = SE.world('day', 'world', D) + SE.world('plate', 'plate', HT, waiting=True)
for sel in ('#pop', '#pt-caret0', '#po', '#pw0', '#pw1', '#pw2', '#new-row'):
    tl.init(sel, '{autoAlpha: 0}')
fx.typing_init(tl, len(NAME), 'pt')

# ───────────────────────── "A variable font holds every weight and width in one file, but you only ever see the few styles someone named." ─────────────────────────
# the specimen tunes itself in under the film's headline: two lines that pull opposite ways
TA, TB = ui.Style('', 900, 30, 0, 144), ui.Style('', 150, 151, -10, 144)
OVER = [SE.line('h0', 'Every style', 118, 66, 176, TA, T.color('world_ink')),
        SE.line('h1', 'in one font.', 118, 226, 176, TB, T.color('world_ink'))]
SE.tune_in(tl, '#h0', TA, .1, d=1.0)
SE.tune_in(tl, '#h1', TB, .42, d=1.1)
F.hide(tl, 'w', ('frame', 'top', 'side', 'insp'))
tl.init('#w-canvas', f'{{backgroundColor: "{T.rgba("well", 0)}"}}')
F.rise(tl, '#w-sheet', .2)
tl.init(SHEET_V, '{"--fr-wght": 100, "--fr-wdth": 25}')
SE.axes_to(tl, SHEET_V, D, .3, 1.1, 'expo.out')
snd.at(.15, 'whoosh', .3)
# "every weight and width": the word swings through both, and back
t_wt = w.event('sec0', 'weight', 'the specimen swings through its weights')
SE.axis_to(tl, SHEET_V, 'wght', 1000, t_wt - .1, .32, 'power2.out'); SE.axis_to(tl, SHEET_V, 'wght', 100, t_wt + .22, .2, 'power2.inOut')
t_wd = w.event('sec0', 'width', 'and its widths')
SE.axis_to(tl, SHEET_V, 'wght', 400, t_wd - .08, .3, 'power2.inOut')
SE.axis_to(tl, SHEET_V, 'wdth', 25, t_wd - .1, .3, 'power2.out'); SE.axis_to(tl, SHEET_V, 'wdth', 151, t_wd + .22, .32, 'power2.inOut')
t_file = w.event('sec0', 'file,', 'the specimen settles back on the defaults')
SE.axis_to(tl, SHEET_V, 'wdth', 100, t_file - .1, .45, 'expo.out')
# "but you only ever see …": the window builds around the sheet, and the named styles light
t_pull = w.event('sec0', 'but', 'the window builds around the specimen', lead=-.2)
SE.tune_out(tl, '#h0', t_pull - .15); SE.tune_out(tl, '#h1', t_pull - .08)
F.assemble(tl, t_pull + .15)
tl.to('#w-canvas', f'{{backgroundColor: "{T.color("well")}", duration: .6}}', t_pull + .2)
t = rig.glide(t_pull, F.wide, d=1.25)                                       # reason: the specimen is one part of a tool
snd.at(t_pull, 'whoosh', .35)
t_few = w.event('sec0', 'styles', 'the few named styles light up', lead=-.1)
for k in range(3):
    tk = t_few + k * .09
    tl.to(f'#w-st{k}', f'{{boxShadow: "0 0 0 3px {T.color("accent")}", backgroundColor: "{T.color("sheet")}", duration: .25, ease: "power2.out"}}', tk)
    tl.to(f'#w-st{k}', f'{{boxShadow: "0 0 0 0px {T.rgba("accent", 0)}", backgroundColor: "{T.rgba("sheet", 0)}", duration: .4, ease: "power2.inOut"}}', tk + 1.0)
    snd.at(tk, 'tick', .3)

# ───────────────────────── "In Frisket, drag Weight and the letters thicken as you move, from 400 to 860." ─────────────────────────
t = rig.glide(w('sec1', 'In') - .1, SHOT['drag'], d=1.0)                    # reason: the slider and the letters it moves, side by side
kx, ky = ui.knob(0, 400)
t_grab = w.event('sec1', 'drag', 'the hand takes the Weight knob', lead=.12)
cur.enter(round(t_grab - .4, 3), kx, ky, d=.4)
cur.press(t_grab); snd.at(t_grab, 'click', .45)
t0 = w.event('sec1', 'Weight', 'the drag starts')
t_land = w.event('sec1', '860.', 'Weight lands on 860', lead=.3)
d = round(t_land - t0, 3)
SE.slide(tl, 'w', 0, 400, 860, t0, d, STEPS[0], 'sine.inOut')
SE.axis_to(tl, SHEET_V, 'wght', 860, t0, d, 'sine.inOut')
cur.to(t0, ui.knob(0, 860)[0], ky, d, ease='sine.inOut')
w.event('sec1', 'thicken', 'the letters thicken under the hand')
cur.release(t_land); snd.at(t_land, 'tick', .5)
SE.tick(tl, 'w-meta', len(STATES), 1, t_land); SE.tick(tl, 'w-cssv', len(STATES), 1, t_land)

# ───────────────────────── "Width, Slant and Optical size answer the same way, number by number." ─────────────────────────
CUTS = [('Width,', 1), ('Slant', 2), ('Optical', 3)]
ENDS = {1: .56, 2: .24, 3: .95}                    # each drag's length: Slant is a flick, it has 0.34 s before Optical
for word, i in CUTS:
    tc = w.event('sec2', word, f'hard cut to {ui.AXES[i].tag}; the drag starts')
    rig.cut(tc, SHOT['ax'][i])                                              # reason: one shot per value, cut on its word
    a, b = DRAGS[i][1], DRAGS[i][2]
    sx, sy = rig.scr(*ui.knob(i, a), tc + .01)
    cur.screen(tc, sx, sy, .02)
    cur.press(tc + .03); snd.at(tc + .03, 'click', .4)
    ts = round(tc + .06, 3)
    SE.slide(tl, 'w', i, a, b, ts, ENDS[i], STEPS[i], 'power2.inOut')
    SE.axis_to(tl, SHEET_V, ui.AXES[i].tag, b, ts, ENDS[i], 'power2.inOut')
    ex, ey = rig.scr(*ui.knob(i, b), tc + .01)
    cur.screen(ts, ex, ey, ENDS[i], 'power2.inOut')
    if i != 2:                                     # Slant is a flick: the hand stays down into Optical size
        cur.release(round(ts + ENDS[i], 3))
    SE.tick(tl, 'w-meta', len(STATES), i + 1, ts + ENDS[i]); SE.tick(tl, 'w-cssv', len(STATES), i + 1, ts + ENDS[i])
cur.exit(w('sec2', 'answer') + .2)
t = rig.glide(w('sec2', 'answer') + .1, SHOT['drag'], d=.9)                  # reason: all four values, and the word they made
t_num = w.event('sec2', 'number', 'the numbers that set it light up')
for sel in ('#w-css', '#w-val0', '#w-val1', '#w-val2', '#w-val3'):
    tl.to(sel, f'{{boxShadow: "0 0 0 2.5px {T.color("accent")}", duration: .2, ease: "power2.out"}}', t_num)
    tl.to(sel, f'{{boxShadow: "0 0 0 0px {T.rgba("accent", 0)}", duration: .5}}', t_num + 1.0)

# ───────────────────────── "Keep it: Save as style, name it Headline Tight, and it joins My styles." ─────────────────────────
t = rig.glide(w('sec3', 'Keep') - .2, SHOT['save'], d=.75)                    # reason: the button and the popover it opens
sx, sy = ui.SAVE[0] + ui.SAVE[2] / 2, ui.SAVE[1] + ui.SAVE[3] / 2
t_save = w.event('sec3', 'Save', 'Save as style is clicked; the plate takes over', lead=.1)
cur.enter(round(t_save - .45, 3), sx, sy, d=.45)
cur.click(t_save); snd.at(t_save, 'click', .5)
SE.plate_in(tl, 'plate', t_save + .05, rig.scr(sx, sy, t_save)[0], F.canvas)
snd.at(t_save + .05, 'whoosh', .4)
F.isolate(tl, t_save + .05, ('frame', 'top', 'side', 'canvas'))
tl.to('#w-insp', f'{{boxShadow: "{polish.soft_shadow(40)}", borderRadius: 14, duration: .3}}', t_save + .05)
tl.enter('#pop', '{autoAlpha: 0, y: -14, scale: .96, transformOrigin: "50% 0%"}', '{autoAlpha: 1, y: 0, scale: 1, duration: .45, ease: "expo.out"}', t_save + .25)
tl.show('#pt-caret0', t_save + .4)
cur.exit(t_save + .35)
t_type0 = w.event('sec3', 'name', 'the name is typed')
t_type1 = w('sec3', 'Tight,') + .3
fx.typing(tl, len(NAME), t_type0, t_type1, 'pt')
for k, ch in enumerate(NAME):
    if ch != ' ':
        snd.at(round(t_type0 + (t_type1 - t_type0) * k / (len(NAME) - 1), 3), 'key', .2)
okx, oky = ui.POP_SAVE[0] + ui.POP_SAVE[2] / 2, ui.POP_SAVE[1] + ui.POP_SAVE[3] / 2
t_ok = round(t_type1 + .35, 3)
cur.enter(round(t_ok - .4, 3), okx, oky, d=.4)
cur.click(t_ok); snd.at(t_ok, 'click', .5)
tl.to('#pop', '{autoAlpha: 0, scale: .9, duration: .22, ease: "power3.in"}', t_ok + .08)
SE.plate_out(tl, 'plate', t_ok + .1, rig.scr(okx, oky, t_ok)[0], F.canvas, d=.5)
cur.exit(t_ok + .2)
F.rejoin(tl, t_ok + .55, ('frame', 'top', 'side', 'canvas'))              # once the plate has thinned away
tl.to('#w-insp', '{boxShadow: "none", borderRadius: 0, duration: .3}', t_ok + .25)
t = rig.glide(t_ok + .3, SHOT['styles'], d=.8)                               # reason: where the style went
t_join = w.event('sec3', 'joins', 'Headline Tight joins My styles', lead=.25)
tl.enter('#new-row', '{autoAlpha: 0, x: 160}', '{autoAlpha: 1, x: 0, duration: .6, ease: "expo.out"}', t_join)
snd.at(t_join + .3, 'tick', .5)

# ───────────────────────── "Export poster sets your style as a specimen, ready to print, in one click." ─────────────────────────
t = rig.glide(w('sec3', 'styles.') + .45, SHOT['export'], d=.75)            # reason: the export is in the top bar
ex, ey = ui.EXPORT[0] + ui.EXPORT[2] / 2, ui.EXPORT[1] + ui.EXPORT[3] / 2
t_exp = w.event('sec4', 'Export', 'Export poster is clicked', lead=.15)
cur.enter(round(t_exp - .45, 3), ex, ey, d=.45)
cur.click(t_exp); snd.at(t_exp, 'click', .5)
cur.exit(t_exp + .25)
t = rig.glide(t_exp + .2, SHOT['poster'], d=1.0)                            # reason: the poster it writes
F.rise(tl, '#po', t_exp + .25, 60, .8)
snd.at(t_exp + .3, 'whoosh', .35)
tl.init('#po-block', '{yPercent: 100}')
tl.init('#po-big', '{yPercent: 45}')
t_name = w.event('sec4', 'sets', 'the style sets its own name on the poster')
SE.tune_in(tl, '#po-name', HT, t_name, d=1.0)
t_blk = w.event('sec4', 'specimen,', 'the red block prints, the g cut out of it', lead=-.2)
tl.to('#po-block', '{yPercent: 0, duration: .75, ease: "expo.out"}', t_blk)
tl.to('#po-big', '{yPercent: 0, duration: .95, ease: "expo.out"}', t_blk + .1)
t_ready = w.event('sec4', 'ready', 'the four axes print as sliders')
for i in range(4):
    tl.enter(f'#po-a{i} i', '{scaleX: 0, transformOrigin: "0% 50%"}', '{scaleX: 1, duration: .5, ease: "expo.out"}', t_ready + i * .07)
    tl.enter(f'#po-a{i} b', '{scale: 0}', '{scale: 1, duration: .35, ease: "back.out(2.4)"}', t_ready + .25 + i * .07)
toast = ui.toast('toast', f'<b>{HT.name.lower().replace(" ", "-")}-specimen.pdf</b> · {T.text("exported")}', 'file')
OVER.append(toast)
t_toast = w.event('sec4', 'click.', 'the toast: the file is written')
F.toast_at(tl, '#toast', t_toast - .1, w('sec5', 'send') - .1, x=1530)
snd.at(t_toast - .1, 'chime', .4)

# ───────────────────────── "Pin it up, or send it round: everyone sets type with the same four numbers." ─────────────────────────
t_pin = w.event('sec5', 'Pin', 'the poster is pinned to a wall', lead=-.1)
t = rig.glide(t_pin, SHOT['wall'], d=1.15)                                   # reason: the wall it joins
t_send = w.event('sec5', 'send', 'the other styles\' posters arrive')
for k, (pid, *_rest) in enumerate(WALL):
    side = -1 if k == 0 else 1
    tl.enter(f'#{pid}', f'{{autoAlpha: 0, x: {side * 260}}}', '{autoAlpha: 1, x: 0, duration: .9, ease: "expo.out"}', round(t_pin + .15 + k * .12, 3))
t_four = w.event('sec5', 'four', 'the four numbers light on every poster')
for pid in ('po', 'pw0', 'pw1', 'pw2'):
    for i in range(4):
        tl.fromto(f'#{pid}-a{i} b', '{scale: 1}', '{scale: 2.1, duration: .16, ease: "power2.out", yoyo: true, repeat: 1}', round(t_four + i * .08, 3))
rig.move(t + .05, w.end['sec5'] - t - .1, SHOT['wall_in'], 'sine.inOut')         # reason: a slow push while the wall is read
snd.at(t_four, 'tick', .4)

# ───────────────────────── closing (series) ─────────────────────────
t_out = w.end['sec5'] + .05
cx = rig.scr(PX + ui.POSTER_W / 2, PY, w.end['sec5'])[0]
OVER.append(F.closing(tl, t_out, cx, w('sec6', 'Frisket.'), w('sec6', 'Tune')))
snd.at(t_out, 'whoosh', .4)

STYLE = f'''
      .pt-car{{display:inline-block;width:2px;height:22px;margin-right:-2px;background:{T.color("accent")};vertical-align:-4px}}
      .pt-ch{{display:inline}}
'''
OVER += [SE.CURSOR]
HITS = (t_land, t_join + .3, t_blk, t_toast, w('sec6', 'Frisket.'))
w.write_timeline(S.out)
F.write('tune', rig, tl, ''.join(WORLD), ''.join(OVER), STYLE, w.clips(), KIT, snd, hits=HITS, back=BACK)
print(f'✓ generated: 01-story ({len(tl.T)} timeline lines) · index.html  total={F.total}')
