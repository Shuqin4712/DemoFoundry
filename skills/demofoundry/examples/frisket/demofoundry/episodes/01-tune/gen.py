"""Frisket 01 · Tune. Edit this, never the generated HTML.

  demofoundry gen <skills>/demofoundry/examples/frisket/demofoundry/episodes/01-tune

The product intro: selling points 1 to 3 in kit/PRODUCT.md as payoffs in a row, each a few seconds
from action to visible result. Drag the axes and the letters change (all four in one held shot), keep
the setting as Headline Tight, export the poster. The specimen carries the film from its first frame to
the poster wall. The narration says only what the picture cannot: no values, no summing up. The worlds, type, transitions, closing and score come from kit/series.py; every event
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
    'save': F.frame((ui.INSP_X - 30, ui.AXES_Y + 2 * ui.AXIS_H, ui.INSP_W + 60, ui.POP[1] + ui.POP_H - ui.AXES_Y - 2 * ui.AXIS_H + 10), text=ui.TEXT_UI, fill=.94),
    'poster': F.frame(POSTER, fill=.9, within=(60, 54, 1180, 972)),
    'wall': F.frame([(WALL[0][2], PY, WALL[2][2] + ui.POSTER_W - WALL[0][2], ui.POSTER_H)], fill=.96),
}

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

# ───────────────────────── "A variable font holds hundreds of styles. Most people use three of them." ─────────────────────────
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
# "hundreds of styles": the word steps through eight of them, one every few frames, and settles back
FLICK = [(900, 30, 0, 144), (200, 151, -10, 144), (1000, 100, -10, 96), (100, 60, 0, 8), (700, 140, 0, 144),
         (300, 25, -6, 36), (1000, 25, 0, 144), (500, 151, -10, 14)]
t_many = w.event('sec0', 'hundreds', 'the specimen steps through eight of its styles')
for k, (a, b, c, d) in enumerate(FLICK):
    tk = round(t_many + k * .11, 3)
    tl.set(SHEET_V, f'{{"--fr-wght": {a}, "--fr-wdth": {b}, "--fr-slnt": {c}, "--fr-opsz": {d}}}', tk)
    snd.at(tk, 'tick', .18)
SE.axes_to(tl, SHEET_V, D, round(t_many + len(FLICK) * .11, 3), .35, 'expo.out')
# "Most people use three": the window builds around the sheet, and its three named styles light
t_pull = w.event('sec0', 'Most', 'the window builds around the specimen', lead=-.35)
SE.tune_out(tl, '#h0', t_pull - .15); SE.tune_out(tl, '#h1', t_pull - .08)
F.assemble(tl, t_pull + .15)
tl.to('#w-canvas', f'{{backgroundColor: "{T.color("well")}", duration: .6}}', t_pull + .2)
t = rig.glide(t_pull, F.wide, d=1.1)                                        # reason: the specimen is one part of a tool
snd.at(t_pull, 'whoosh', .35)
t_few = w.event('sec0', 'three', 'the three named styles light up', lead=-.05)
for k in range(3):
    tk = t_few + k * .09
    tl.to(f'#w-st{k}', f'{{boxShadow: "0 0 0 3px {T.color("accent")}", backgroundColor: "{T.color("sheet")}", duration: .25, ease: "power2.out"}}', tk)
    tl.to(f'#w-st{k}', f'{{boxShadow: "0 0 0 0px {T.rgba("accent", 0)}", backgroundColor: "{T.rgba("sheet", 0)}", duration: .4, ease: "power2.inOut"}}', tk + 1.0)
    snd.at(tk, 'tick', .3)

# ───────────────────────── "In Frisket, drag a slider and the letters change as you go." / "Width. Slant. Optical size." ─────────────────────────
# one held shot for all four axes: they sit in one panel, and the eye stays on the letters
t = rig.glide(w('sec1', 'In') - .2, SHOT['drag'], d=.9)                      # reason: the sliders beside the letters they move
kx, ky = ui.knob(0, 400)
t_grab = w.event('sec1', 'drag', 'the hand takes the Weight knob', lead=.1)
cur.enter(round(t_grab - .4, 3), kx, ky, d=.4)
cur.press(t_grab); snd.at(t_grab, 'click', .45)
t0 = round(t_grab + .12, 3)
t_land = w.event('sec1', 'go.', 'Weight lands', lead=.2)
d = round(t_land - t0, 3)
SE.slide(tl, 'w', 0, 400, 860, t0, d, STEPS[0], 'sine.inOut')
SE.axis_to(tl, SHEET_V, 'wght', 860, t0, d, 'sine.inOut')
cur.to(t0, ui.knob(0, 860)[0], ky, d, ease='sine.inOut')
w.event('sec1', 'change', 'the letters thicken under the hand')
cur.release(t_land); snd.at(t_land, 'tick', .45)
SE.tick(tl, 'w-meta', len(STATES), 1, t_land); SE.tick(tl, 'w-cssv', len(STATES), 1, t_land)
LEN = {1: .6, 2: .32, 3: .85}                    # each drag's length: Slant is a flick before Optical size
for word, i in (('Width.', 1), ('Slant.', 2), ('Optical', 3)):
    a, b = DRAGS[i][1], DRAGS[i][2]
    tw = w.event('sec2', word, f'the {ui.AXES[i].tag} knob is dragged')
    cur.to(round(tw - .22, 3), *ui.knob(i, a), .2, ease='power2.inOut')
    cur.press(round(tw - .02, 3)); snd.at(tw, 'click', .35)
    ts = round(tw + .06, 3)
    SE.slide(tl, 'w', i, a, b, ts, LEN[i], STEPS[i], 'power2.inOut')
    SE.axis_to(tl, SHEET_V, ui.AXES[i].tag, b, ts, LEN[i], 'power2.inOut')
    cur.to(ts, ui.knob(i, b)[0], ui.knob(i, b)[1], LEN[i], ease='power2.inOut')
    cur.release(round(ts + LEN[i], 3))
    SE.tick(tl, 'w-meta', len(STATES), i + 1, ts + LEN[i]); SE.tick(tl, 'w-cssv', len(STATES), i + 1, ts + LEN[i])

# ───────────────────────── "When it looks right, Save as style and give it a name." ─────────────────────────
t = rig.glide(w('sec3', 'When') - .1, SHOT['save'], d=.7)                     # reason: the button and the popover it opens
sx, sy = ui.SAVE[0] + ui.SAVE[2] / 2, ui.SAVE[1] + ui.SAVE[3] / 2
t_save = w.event('sec3', 'Save', 'Save as style is clicked; the plate takes over', lead=.1)
cur.to(round(t_save - .45, 3), sx, sy, .45)
cur.click(t_save); snd.at(t_save, 'click', .5)
SE.plate_in(tl, 'plate', t_save + .05, rig.scr(sx, sy, t_save)[0], F.canvas)
snd.at(t_save + .05, 'whoosh', .4)
F.isolate(tl, t_save + .05, ('frame', 'top', 'side', 'canvas'))
tl.to('#w-insp', f'{{boxShadow: "{polish.soft_shadow(40)}", borderRadius: 14, duration: .3}}', t_save + .05)
tl.enter('#pop', '{autoAlpha: 0}', '{autoAlpha: 1, duration: .1, ease: "none"}', t_save + .25)            # solid at once: it opens over a change of world
tl.fromto('#pop', '{y: -14, scale: .96, transformOrigin: "50% 0%"}', '{y: 0, scale: 1, duration: .45, ease: "expo.out"}', t_save + .25)
tl.show('#pt-caret0', t_save + .4)
cur.exit(t_save + .35)
t_type0 = w.event('sec3', 'give', 'the name is typed')
t_type1 = round(w('sec3', 'name.') + .25, 3)
fx.typing(tl, len(NAME), t_type0, t_type1, 'pt')
for k, ch in enumerate(NAME):
    if ch != ' ':
        snd.at(round(t_type0 + (t_type1 - t_type0) * k / (len(NAME) - 1), 3), 'key', .2)
okx, oky = ui.POP_SAVE[0] + ui.POP_SAVE[2] / 2, ui.POP_SAVE[1] + ui.POP_SAVE[3] / 2
t_ok = round(t_type1 + .3, 3)
cur.enter(round(t_ok - .35, 3), okx, oky, d=.35)
cur.click(t_ok); snd.at(t_ok, 'click', .5)
tl.to('#pop', '{autoAlpha: 0, scale: .9, duration: .22, ease: "power3.in"}', t_ok + .08)
SE.plate_out(tl, 'plate', t_ok + .1, rig.scr(okx, oky, t_ok)[0], F.canvas, d=.45)
cur.exit(t_ok + .2)
F.rejoin(tl, t_ok + .5, ('frame', 'top', 'side', 'canvas'))
tl.to('#w-insp', '{boxShadow: "none", borderRadius: 0, duration: .3}', t_ok + .5)
t = rig.glide(t_ok + .45, F.wide, d=.75)                                     # reason: the style lands in My styles, beside Export poster
t_join = round(t_ok + .85, 3)
tl.enter('#new-row', '{autoAlpha: 0, x: 160}', '{autoAlpha: 1, x: 0, duration: .6, ease: "expo.out"}', t_join)
snd.at(t_join + .3, 'tick', .5)

# ───────────────────────── "Export poster turns it into a specimen the whole team can pin up." ─────────────────────────
ex, ey = ui.EXPORT[0] + ui.EXPORT[2] / 2, ui.EXPORT[1] + ui.EXPORT[3] / 2
t_exp = w.event('sec4', 'Export', 'Export poster is clicked', lead=.1)
cur.enter(round(t_exp - .45, 3), ex, ey, d=.45)
cur.click(t_exp); snd.at(t_exp, 'click', .5)
cur.exit(t_exp + .25)
t = rig.glide(t_exp + .15, SHOT['poster'], d=.9)                            # reason: the poster it writes
F.rise(tl, '#po', t_exp + .2, 60, .8)
F.isolate(tl, t_exp + 1.0, ('frame', 'top', 'side', 'canvas', 'insp'))       # the camera has left the window: it goes, so the wall stands alone
snd.at(t_exp + .3, 'whoosh', .35)
tl.init('#po-block', '{yPercent: 100}')
tl.init('#po-big', '{yPercent: 45}')
t_name = w.event('sec4', 'turns', 'the style sets its own name on the poster')
SE.tune_in(tl, '#po-name', HT, t_name, d=.9)
t_blk = w.event('sec4', 'specimen', 'the red block prints, the g cut out of it, the axes print as sliders', lead=-.15)
tl.to('#po-block', '{yPercent: 0, duration: .7, ease: "expo.out"}', t_blk)
tl.to('#po-big', '{yPercent: 0, duration: .9, ease: "expo.out"}', t_blk + .1)
for i in range(4):
    tl.enter(f'#po-a{i} i', '{scaleX: 0, transformOrigin: "0% 50%"}', '{scaleX: 1, duration: .45, ease: "expo.out"}', t_blk + .2 + i * .06)
    tl.enter(f'#po-a{i} b', '{scale: 0}', '{scale: 1, duration: .3, ease: "back.out(2.4)"}', t_blk + .4 + i * .06)
toast = ui.toast('toast', f'<b>{HT.name.lower().replace(" ", "-")}-specimen.pdf</b> · {T.text("exported")}', 'file')
OVER.append(toast)
t_toast = round(t_blk + .7, 3)
t_team = w.event('sec4', 'team', 'the poster joins a wall of the other styles')
F.toast_at(tl, '#toast', t_toast, t_team - .1, x=1530)
snd.at(t_toast, 'chime', .4)
t = rig.glide(t_team, SHOT['wall'], d=1.0)                                   # reason: the wall it joins
for k, (pid, *_rest) in enumerate(WALL):
    side = -1 if k == 0 else 1
    tl.init(f'#{pid}', '{autoAlpha: 0}')
    F.arrive(tl, f'#{pid}', f'x: {side * 260}', round(t_team + .15 + k * .12, 3), .9)
    snd.at(round(t_team + .15 + k * .12, 3), 'tick', .3)

# ───────────────────────── closing (series) ─────────────────────────
t_out = round(w.end['sec4'] + 1.05, 3)
cx = rig.scr(PX + ui.POSTER_W / 2, PY, t_out)[0]
OVER.append(F.closing(tl, t_out, cx, w('sec5', 'Frisket.'), w('sec5', 'Tune')))
snd.at(t_out, 'whoosh', .4)

STYLE = f'''
      .pt-car{{display:inline-block;width:2px;height:22px;margin-right:-2px;background:{T.color("accent")};vertical-align:-4px}}
      .pt-ch{{display:inline}}
'''
OVER += [SE.CURSOR]
HITS = (t_land, t_join + .3, t_blk, t_team, w('sec5', 'Frisket.'))
w.write_timeline(S.out)
F.write('tune', rig, tl, ''.join(WORLD), ''.join(OVER), STYLE, w.clips(), KIT, snd, hits=HITS, back=BACK)
print(f'✓ generated: 01-story ({len(tl.T)} timeline lines) · index.html  total={F.total}')
