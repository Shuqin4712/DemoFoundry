"""Orchard's series: what every Orchard film shares.

THE PLACE. Orchard is named after an orchard, so its films happen in one. Two worlds:
  day     a wall in morning light, leaf shadows moving over it. The board lives here.
  focus   the same orchard after dark. An action takes over: the palette, a rule being written.
A key or a click opens `focus` as a circle from where it was pressed; finishing closes it
back into the thing that changed. The viewer always knows whether they are looking or acting.

THE CAST. One card carries a film from its first frame to its last: it fills the opening, the
camera pulls back to find it on a full board, everything that happens, happens to it.

THE CAMERA. Interface is seen flat and large, never tilted. Moves are `rig.glide`. What a beat is
about is kept (`isolate`) and the rest of the window leaves, so no shot shows half a sentence.

THE TYPE. Orchard's own, written here (the engine draws no headline): DM Sans, heavy and tight,
centred above the card; each word rises out of its own mask, the way a plant comes up out of soil,
and leaves upward when the camera pulls back. The name at the end is the same type, very large.
"""
from demofoundry import hf, io, lens, light, look, polish, stage
from demofoundry.num import R3

import importlib.util, os
_spec = importlib.util.spec_from_file_location('orchard_ui', os.path.join(os.path.dirname(__file__), 'ui.py'))
ui = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ui)
T = ui.T

# LOOK: every colour is a token; headline 104 px / 750 / -0.045 em, name 236 px / 800 / -0.06 em, tagline 62 px / 550
LOOK = look.Look(font=T.font('ui'), grain=.045, key=(T.color('key_top'), T.color('key_side'), T.color('stage_ink')))
DAY = light.World(lift=T.color('day_lift'), base=T.color('day_base'), centre=(40, 30), ink=T.color('stage_ink'),
                  lights=[(20, 4, 980, T.rgb('day_sun'), .85)],
                  pattern=light.leaves(T.color('day_leaf'), seed=11, blur=12), pattern_alpha=.34)
FOCUS = light.World(lift=T.color('focus_lift'), base=T.color('focus_base'), centre=(50, 45), ink=T.color('stage_ink_focus'),
                    lights=[(50, 112, 900, T.rgb('focus_glow'), .34), (84, -6, 700, T.rgb('day_sun'), .16)],
                    pattern=light.leaves(T.color('focus_leaf'), seed=23, blur=16), pattern_alpha=.62)
TAGLINE = 'Plan at the speed of thought.'
CURSOR = stage.cursor_svg(T.color('inverse'), T.color('on_inverse'))          # dark with a pale edge, and the other way round when the product is dark
NARRATION_GAIN_DB = 6.5          # Kokoro reads at about -25 LUFS; lifted (then limited at -1 dBTP) the film lands near -16
END_HOLD = 1.9                   # after the last word



# ───────────────────────── type ─────────────────────────
TYPE_CSS = (f'      .es-title{{position:absolute;left:0;right:0;text-align:center;font-family:{T.font("ui")};color:{T.color("stage_ink")};z-index:20;pointer-events:none}}\n'
            '      .es-title .w{display:inline-block;overflow:hidden;vertical-align:top;padding:0 .12em .08em;margin:0 -.06em}\n'
            '      .es-title .w>span{display:inline-block}\n')


def title(tid, text, y, size=96, weight=700, track=-0.035, accent=None, ink=None, kind='headline'):
    """A line of Orchard type centred at screen ``y`` (top), each word in its own mask. ``accent``: words in
    the accent colour; ``ink``: the line's colour on another world than the day's; ``kind``: what ``df audit`` reads it as."""
    accent = set(accent or ())
    words = ''.join(f'<span class="w"><span id="{tid}-w{i}"{" style=color:var(--acc)" if w.strip(".,!?") in accent else ""}>{w}</span></span> '
                    for i, w in enumerate(text.split()))
    # masked words: hidden ones sit under their mask, which HyperFrames' layout check reads as overlap
    return (f'<div class="es-title" id="{tid}" data-layout-ignore="" data-df-type="{kind}" style="top:{y}px;font-size:{size}px;font-weight:{weight};letter-spacing:{track}em;line-height:1.08{f";color:{ink}" if ink else ""}">'
            f'{words.strip()}</div>')


def title_in(tl, tid, n, t, stagger=0.06, d=0.7):
    """Words rise out of their masks, one after another."""
    for i in range(n):
        ti = R3(t + i * stagger)
        tl.set(f'#{tid}-w{i}', '{autoAlpha: 1}', ti)            # hidden until its turn: a mask alone leaks tall glyphs
        tl.fromto(f'#{tid}-w{i}', '{yPercent: 110}', f'{{yPercent: 0, duration: {d}, ease: "expo.out"}}', ti)


def title_out(tl, tid, n, t, stagger=0.035, d=0.4):
    for i in range(n):
        tl.to(f'#{tid}-w{i}', f'{{yPercent: -110, duration: {d}, ease: "power3.in"}}', R3(t + i * stagger))
        tl.set(f'#{tid}-w{i}', '{autoAlpha: 0}', R3(t + i * stagger + d))


def title_init(tl, tid, n):
    for i in range(n):
        tl.init(f'#{tid}-w{i}', '{yPercent: 110, autoAlpha: 0}')


C = ui.Card
BOARD = [
    ui.Column(T.text('backlog'), 'ring_backlog', [C('ORC-160', 'Keyboard shortcuts cheat sheet', 'Docs', 'AL', 'Nov 28', 1),
                                                  C('ORC-158', 'Dark mode for embeds', 'Feature', 'JS', 'Dec 2', 2, cover='night'),
                                                  C('ORC-155', 'Audit colour contrast', 'Design', 'NV', 'Dec 4', 1),
                                                  C('ORC-152', 'Expire old invite links', 'Bug', 'RT', 'Dec 5', 1)]),
    ui.Column(T.text('progress'), 'ring_progress', [C('ORC-142', 'Redesign the onboarding checklist', 'Design', 'MK', 'Nov 18', 3, cover='checklist'),
                                                    C('ORC-139', 'Rate-limit the public API', 'Infra', 'RT', 'Nov 20', 2),
                                                    C('ORC-151', 'Fix flicker when dragging', 'Bug', 'JS', 'Nov 19', 3)]),
    ui.Column(T.text('review'), 'ring_review', [C('ORC-128', 'Export sprint report as PDF', 'Feature', 'AL', 'Nov 17', 2, cover='report'),
                                                C('ORC-133', 'Migration guide for v3', 'Docs', 'MK', 'Nov 21', 1)]),
    ui.Column(T.text('done'), 'ring_done', [C('ORC-119', 'New empty states', 'Design', 'NV', 'Nov 11', 1),
                                            C('ORC-121', 'Faster search index', 'Infra', 'RT', 'Nov 12', 3, cover='index'),
                                            C('ORC-117', 'Single sign-on for teams', 'Feature', 'JS', 'Nov 13', 3)]),
]
WIN = ui.win_rect()


class Series:
    """The series for one format: framing rules, the shared shots, worlds, opening and closing."""

    def __init__(self, studio, cues):
        self.studio, self.cues = studio, cues
        self.total = round(cues.end[cues.clips()[-1]['clip']] + END_HOLD, 2)
        W, H = self.canvas = studio.canvas
        self.rules = lens.Frame(canvas=studio.canvas, min_text=28, safe=.05, max_zoom=4.2)
        self.above_toast = (110, 40, W - 220, H - 200)          # leaves the bottom band for a toast
        s = (W * .9) / ui.WIN_W                                 # the window under a headline, running off the bottom edge
        self.wide = lens.Shot(ui.WIN_W / 2, 0, s, oy=300 - H / 2)

    # ── the opening ──
    def macro(self, rect):
        """The first frame: the film's card, large, under the headline."""
        return lens.frame(rect, self.rules, within=(0, 320, self.canvas[0], 700), fill=1.0)

    def opening(self, tl, rig, rect, headline, n_words, accent, pull_at, out_at, apart=(), extra=()):
        """The film's card lands under the headline; on the first words the camera pulls back and
        the sprint pours in around it. ``rig`` starts on ``macro(rect)``.
        ``apart``: (column, card) pairs the episode draws itself; ``extra``: layers of its own that pour in with the board."""
        tl.js('// opening: the card, then the board it lives on')
        tl.fromto('#es-hot', '{y: 70, rotation: 5, scale: 1.1, transformOrigin: "50% 50%"}', '{y: 0, rotation: 0, scale: 1, duration: .95, ease: "expo.out"}', 0.0)
        title_init(tl, 'open-t', n_words)
        title_in(tl, 'open-t', n_words, 0.0, stagger=.05, d=.7)
        for sel in ('w-frame', 'w-sidebg', 'w-side', 'w-top', 'w-head'):
            tl.init(f'#{sel}', '{autoAlpha: 0}')
            tl.to(f'#{sel}', '{autoAlpha: 1, duration: .24, ease: "power1.out"}', pull_at + (.72 if sel in ('w-frame', 'w-sidebg') else .82))   # once it has sunk below the headline
        k = 0
        for ci, col in enumerate(BOARD):                                # cards arrive from where the camera is going
            tl.init(f'#w-col{ci}', '{autoAlpha: 0}')
            tl.to(f'#w-col{ci}', '{autoAlpha: 1, duration: .3}', pull_at + .12 + ci * .05)
            for j in range(len(col.cards)):
                if (ci, j) in apart:
                    continue
                tl.enter(f'#w-c{ci}-{j}', f'{{y: {190 + j * 46}, autoAlpha: 0}}', '{y: 0, autoAlpha: 1, duration: .8, ease: "expo.out"}', pull_at + .16 + k * .035)
                k += 1
        for sel in extra:
            tl.enter(f'#{sel}', '{y: 210, autoAlpha: 0}', '{y: 0, autoAlpha: 1, duration: .8, ease: "expo.out"}', pull_at + .3)
        title_out(tl, 'open-t', n_words, out_at)
        rig.glide(pull_at, self.wide, d=1.3)                               # reason: the card is one of many
        return title('open-t', headline, 104, size=104, weight=750, track=-.045, accent=accent)

    def cursor(self, tl, rig):
        """The pointer; its element is ``CURSOR``, in the screen layer."""
        cur = stage.Cursor(tl, rig, size=T.size('cursor'))
        cur.init_state()
        return cur

    # ── keeping only what a beat is about ──
    def isolate(self, tl, t, cols, d=.45):
        """The window leaves; the columns in ``cols`` stay, on the wall."""
        for sel in ['w-frame', 'w-sidebg', 'w-side', 'w-top', 'w-head'] + [f'w-col{i}' for i in range(len(BOARD)) if i not in cols]:
            tl.to(f'#{sel}', f'{{autoAlpha: 0, duration: {d}, ease: "power2.inOut"}}', t)

    def rejoin(self, tl, t, cols, d=.45):
        """What ``isolate`` sent away comes back. ``cols``: the columns that had stayed."""
        for sel in ['w-frame', 'w-sidebg', 'w-side', 'w-top', 'w-head'] + [f'w-col{i}' for i in range(len(BOARD)) if i not in cols]:
            tl.to(f'#{sel}', f'{{autoAlpha: 1, duration: {d}, ease: "power2.inOut"}}', t)

    def spotlight(self, tl, t, t1, apart=()):
        """Every card on the board but those in ``apart`` (column, card: drawn by the episode) steps back between ``t`` and ``t1``: the eye goes to what is left."""
        for ci in range(len(BOARD)):
            for j in range(len(BOARD[ci].cards)):
                if (ci, j) not in apart:
                    tl.to(f'#w-c{ci}-{j}', '{opacity: .38, duration: .3, ease: "power2.out"}', t)
                    tl.to(f'#w-c{ci}-{j}', '{opacity: 1, duration: .35, ease: "power2.inOut"}', t1)

    # ── worlds ──
    # `focus` covers the board; what is acted in sits above it, held in place on the screen by `held`.
    def enter_focus(self, tl, t, at):
        """An action takes over: the orchard goes dark from screen point ``at``."""
        return light.flood(tl, 'focus', t, at, self.canvas, d=.55)

    def leave_focus(self, tl, t, at):
        """The action is done: the dark closes into ``at``, where the change is."""
        return light.drain(tl, 'focus', t, at, self.canvas, d=.6)

    # the engine's helpers with this format's rules filled in
    def place(self, x, y, shot): return lens.place(x, y, shot, self.rules)
    def held(self, hid, html, x, y, shot, z=17): return lens.held(hid, html, x, y, shot, self.rules, z)
    def top_at(self, shot, world_y, screen_y): return lens.top_at(shot, world_y, screen_y, self.rules)

    # ── the closing ──
    def closing(self, tl, t, at, name_at, tag_at):
        """The last click opens the dark world once more; the fruit drops into it, and the name."""
        t_full = light.flood(tl, 'close', t, at, self.canvas, d=.7)
        tl.set('#es-cam', '{autoAlpha: 0}', t_full)                     # covered for good: nothing left to draw under it
        W, H = self.canvas
        t_mark = max(t + .35, name_at - .5)
        tl.init('#es-end', '{autoAlpha: 0}')
        tl.set('#es-end', '{autoAlpha: 1}', t_mark)
        tl.fromto('#end-m', '{y: -620, rotation: -28}', '{y: 0, rotation: 0, duration: .62, ease: "bounce.out"}', t_mark)   # a fruit falls: the one thing in the film allowed to bounce
        tl.fromto('#end-m-leaf', '{scale: 0, rotation: -60, svgOrigin: "33 17"}', '{scale: 1, rotation: 0, duration: .5, ease: "back.out(2.2)"}', t_mark + .42)
        title_init(tl, 'close-n', 1); title_init(tl, 'close-t', len(TAGLINE.split()))
        title_in(tl, 'close-n', 1, name_at - .04, d=.8)
        title_in(tl, 'close-t', len(TAGLINE.split()), tag_at - .06, stagger=.06)
        ink = FOCUS.ink
        return (f'<div id="es-end" class="or-ui" data-layout-ignore="" style="position:absolute;left:{W / 2 - 105}px;top:{H * .155}px;z-index:21">{ui.mark(210, "end-m")}</div>'
                + title('close-n', 'Orchard', H * .37, size=236, weight=800, track=-.06, ink=ink, kind='name')
                + title('close-t', TAGLINE, H * .645, size=62, weight=550, track=-.022, ink=ink))

    def toast_at(self, tl, sel, t, t_out, y=None):
        """A toast in screen space, centred in the bottom band. Its 15 px text reads at 31 px."""
        tl.init(sel, f'{{xPercent: -50, left: "50%", top: {y or self.canvas[1] - 148}, scale: 2.05, transformOrigin: "50% 50%", zIndex: 22, autoAlpha: 0}}')
        tl.enter(sel, '{autoAlpha: 0, y: 70}', '{autoAlpha: 1, y: 0, duration: .5, ease: "expo.out"}', t)
        tl.to(sel, f'{{autoAlpha: 0, y: 34, duration: {polish.exit_duration(.5)}, ease: "{polish.ROLE["exit"]}"}}', t_out)

    def write(self, slug, rig, tl, world, over, style, clips, kit, sound=None):
        """Write the story composition and index.html into the format's project; ``sound``: an ``sfx.Sound``."""
        studio, total = self.studio, self.total
        root = studio.out
        for wid in ('day', 'focus'):
            light.sway(tl, wid, 0, total)
        back = light.ground([('day', DAY)])
        focus = light.ground([('focus', FOCUS)], waiting=True, z=16)           # over the board, under what is `held`
        close = light.ground([('close', FOCUS)], waiting=True, z=19)          # above the interface, under the name
        css = f'''
      #root{{position:absolute;inset:0;width:{studio.canvas[0]}px;height:{studio.canvas[1]}px;overflow:hidden;--acc:{T.color("stage_accent")}}}
{rig.css()}{look.css(LOOK)}{TYPE_CSS}{light.css()}{style}{stage.cursor_css(T.size("cursor"))}'''
        init_js, tl_js = tl.script()
        body = rig.html(world, back=back, front=focus + close + over + look.finish())
        script = f'''{init_js}
      const tl = gsap.timeline({{ paused: true }});
      {tl_js}'''
        io.write(root, 'compositions/frames/01-story.html',
                 hf.composition_html('story', total, f'      <div class="clip" id="story-clip" data-start="0" data-duration="{total}">{body}</div>',
                                     style=css, script=script, links=[f'{kit}/css/tokens.css', f'{kit}/css/orchard.css'], canvas=studio.canvas))
        io.write(root, 'index.html', hf.index_html(
            slug, total, [('scene-story', 'story', 'compositions/frames/01-story.html', 0, total)],
            clips, 'voice/final/clips', T.color('day_base'), vo_bus=studio.mix['vo_bus'], bgm=None, canvas=studio.canvas,
            vo_chain=hf.gain_limiter(NARRATION_GAIN_DB),
            extra_audio=sound.write(root) if sound else ()))
