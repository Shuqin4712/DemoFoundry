"""The look of a film, kept apart from the product's UI: ground, light, type, keys.

The same kit can read as a calm tutorial or a launch film depending on this
layer. Everything is plain markup and timeline lines, deterministic (no random,
no onUpdate), so a seek always shows the same frame.

    ground   the stage behind the world: gradient, coloured glows, vignette, grain
    glow     a soft light behind a subject, in world space, so it moves with the camera
    title    big kinetic type in screen space (words rise out of a mask)
    keys     key caps on screen while a shortcut is pressed
"""
from dataclasses import dataclass, field

R3 = lambda v: round(v, 3)

GRAIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch' seed='7'/>"
         "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)'/></svg>")


@dataclass
class Look:
    """A film's look. Colours are CSS; ``glows`` are [(x%, y%, radius px, 'r,g,b', alpha)]."""
    base: str = '#07070b'
    lift: str = '#15151f'                  # centre of the ground gradient
    ink: str = '#f4f4f6'
    ink_mute: str = '#9a9aa6'
    accent_rgb: str = '91,91,214'
    glows: list = field(default_factory=lambda: [(22, 18, 900, '91,91,214', .28), (82, 86, 1000, '214,64,159', .16)])
    grain: float = .05
    vignette: float = .55
    font: str = '"DM Sans", Inter, system-ui, sans-serif'
    key: tuple = ('#2a2a35', '#1b1b23', '#f4f4f6')      # key caps: face top, face bottom, legend


MIN_LIFT = 8          # brightness levels (of 255) a light must change the ground by to survive H.264


def _lum(rgb):
    r, g, b = (int(v) for v in str(rgb).split(','))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _hex_lum(h):
    h = h.lstrip('#')
    return _lum(','.join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4)))


def lint(look):
    """Video facts about a look, as warnings (empty when it is fine):

    - a light that changes the ground by fewer than ``MIN_LIFT`` brightness levels disappears
      after compression, or bands: make it stronger (atmosphere 15-25 %) or drop it;
    - a dark gradient ground with no grain bands in H.264: keep some grain (0.03-0.08).
    The ground itself is always radial: a full-screen linear gradient on a dark ground bands.
    """
    out, base = [], _hex_lum(look.base)
    for x, y, r, rgb, a in look.glows:
        change = abs(a * (_lum(rgb) - base))                   # pale grounds are tinted darker, dark ones lighter
        if change < MIN_LIFT:
            out.append(f'light at {x}%,{y}% (rgb {rgb}, alpha {a}) changes the ground by {change:.1f} levels (< {MIN_LIFT}): '
                       'it will vanish or band after compression; raise its alpha or drop it')
    if look.grain <= 0 and abs(_hex_lum(look.lift) - base) > 4:
        out.append('a gradient ground with no grain bands in H.264: set grain to 0.03-0.08')
    return out


def css(look, p='es'):
    import sys
    for w in lint(look):
        print(f'! look: {w}', file=sys.stderr)
    return (f'      #{p}-ground{{position:absolute;inset:0;background:radial-gradient(120% 90% at 50% 45%,{look.lift} 0%,{look.base} 70%)}}\n'
            f'      .{p}-glow{{position:absolute;border-radius:50%;pointer-events:none}}\n'
            f'      #{p}-vig{{position:absolute;inset:0;pointer-events:none;background:radial-gradient(130% 100% at 50% 50%,transparent 55%,rgba(0,0,0,{look.vignette}) 100%);z-index:30}}\n'
            f'      #{p}-grain{{position:absolute;inset:0;pointer-events:none;opacity:{look.grain};background-image:url("{GRAIN}");mix-blend-mode:overlay;z-index:31}}\n'
            f'      .{p}-title{{position:absolute;left:0;right:0;text-align:center;font-family:{look.font};color:{look.ink};z-index:20;pointer-events:none}}\n'
            f'      .{p}-title .w{{display:inline-block;overflow:hidden;vertical-align:top;padding:0 .12em .08em;margin:0 -.06em}}\n'
            f'      .{p}-title .w>span{{display:inline-block}}\n'
            f'      .{p}-keys{{position:absolute;display:flex;gap:18px;z-index:22;pointer-events:none}}\n'
            f'      .{p}-key{{display:flex;align-items:center;justify-content:center;min-width:112px;height:112px;padding:0 26px;border-radius:24px;'
            f'background:linear-gradient(180deg,{look.key[0]},{look.key[1]});color:{look.key[2]};font:600 54px/1 {look.font};'
            f'box-shadow:0 0 0 1px rgba(255,255,255,.08) inset,0 -6px 0 0 rgba(0,0,0,.45) inset,0 18px 40px -10px rgba(0,0,0,.7)}}\n')


def ground(look, p='es'):
    """Stage background. Put it in ``Rig.html(back=...)``."""
    gl = ''.join(f'<div class="{p}-glow" style="left:{x}%;top:{y}%;width:{r * 2}px;height:{r * 2}px;margin:-{r}px 0 0 -{r}px;'
                 f'background:radial-gradient(closest-side,rgba({rgb},{a}),rgba({rgb},0))"></div>' for x, y, r, rgb, a in look.glows)
    # the backdrop never covers anything; 3D hit-testing in layout checks can think it does
    return f'<div id="{p}-ground" data-layout-allow-occlusion="">{gl}</div>'


def finish(p='es'):
    """Vignette and grain above everything. Put it in ``Rig.html(front=...)`` after the overlays."""
    return f'<div id="{p}-vig"></div><div id="{p}-grain"></div>'


def glow(gid, box, rgb, spread=1.5, alpha=.55, z=-60):
    """A soft light behind a world box (a window, a panel): the subject seems lit from behind."""
    x, y, w, h = box
    gw, gh = w * spread, h * spread
    return (f'<div class="es-layer" id="{gid}" style="left:{R3(x + w / 2 - gw / 2)}px;top:{R3(y + h / 2 - gh / 2)}px;'
            f'width:{R3(gw)}px;height:{R3(gh)}px;transform:translateZ({z}px);border-radius:50%;'
            f'background:radial-gradient(closest-side,rgba({rgb},{alpha}),rgba({rgb},{alpha * .35}) 45%,rgba({rgb},0))"></div>')


# ───────────────────────── type ─────────────────────────
def title(tid, text, y, size=96, weight=700, track=-0.035, accent=None, p='es', ink=None):
    """Big centred headline at screen ``y`` (top). Words wrapped for the rise; ``accent``: words drawn in the
    accent colour; ``ink``: this line's colour when it sits on another world than the look's."""
    accent = set(accent or ())
    words = ''.join(f'<span class="w"><span id="{tid}-w{i}"{" style=color:var(--acc)" if w.strip(".,!?") in accent else ""}>{w}</span></span> '
                    for i, w in enumerate(text.split()))
    # masked kinetic type: hidden words sit under their mask, which layout checks read as overlap
    return (f'<div class="{p}-title" id="{tid}" data-layout-ignore="" style="top:{y}px;font-size:{size}px;font-weight:{weight};letter-spacing:{track}em;line-height:1.08{f";color:{ink}" if ink else ""}">'
            f'{words.strip()}</div>')


def title_in(tl, tid, n, t, stagger=0.06, d=0.7):
    """Words rise out of their mask, one after another."""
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


# ───────────────────────── keys ─────────────────────────
def keys(kid, caps, canvas=(1920, 1080), y=None, p='es'):
    """Key caps centred near the bottom of the screen. ``caps``: ['⌘', 'K']."""
    W, H = canvas
    caps_html = ''.join(f'<div class="{p}-key" id="{kid}-k{i}">{c}</div>' for i, c in enumerate(caps))
    top = y if y is not None else H - 220
    return f'<div class="{p}-keys" id="{kid}" data-layout-ignore="" style="left:0;right:0;justify-content:center;top:{top}px">{caps_html}</div>'


def keys_press(tl, kid, n, t, hold=0.7):
    """Caps pop in, press down together, release, and leave."""
    tl.init(f'#{kid}', '{autoAlpha: 0}')
    tl.fromto(f'#{kid}', '{autoAlpha: 0, y: 30, scale: .92}', '{autoAlpha: 1, y: 0, scale: 1, duration: .32, ease: "back.out(1.6)"}', t)
    for i in range(n):
        sel = f'#{kid}-k{i}'
        tl.to(sel, '{y: 6, duration: .08, ease: "power2.in"}', R3(t + .3 + i * .05))
        tl.to(sel, '{y: 0, duration: .22, ease: "power2.out"}', R3(t + .3 + i * .05 + .1 + .12))
    tl.to(f'#{kid}', '{autoAlpha: 0, y: 16, duration: .3, ease: "power2.in"}', R3(t + hold + .3))


# ───────────────────────── captions ─────────────────────────
def captions_css(look, p='es'):
    return (f'      .{p}-cap{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;display:flex;flex-wrap:wrap;justify-content:center;gap:0 .28em;'
            f'max-width:86%;padding:.28em .6em;border-radius:.5em;background:rgba(10,10,16,.72);'
            f'font:700 var(--cap-size,52px)/1.18 {look.font};letter-spacing:-.01em;color:{look.ink};z-index:23;pointer-events:none;'
            f'box-shadow:0 12px 30px -10px rgba(0,0,0,.6)}}\n'
            f'      .{p}-cap span{{opacity:.38}}\n')


def captions(tl, cues, clips, y, size=52, accent=(), p='es'):
    """Narration on screen, one clip at a time, each word lighting as it is spoken.

    ``cues``: a ``Cues``; ``clips``: which clips to caption; ``y``: top of the caption on
    screen. Times come from the same word list as every picture event, so a new take
    re-times the captions too. Returns the markup."""
    accent = {a.lower() for a in accent}
    out = []
    for c in clips:
        words = cues.words(c)
        cid = f'{p}-cap-{c}'
        spans = ''.join(f'<span id="{cid}-{i}"{" style=color:var(--acc)" if wd.get("text", wd.get("word", "")).strip(".,!?").lower() in accent else ""}>'
                        f'{wd.get("text", wd.get("word", ""))}</span>' for i, wd in enumerate(words))
        out.append(f'<div class="{p}-cap" id="{cid}" data-layout-ignore="" style="top:{y}px;--cap-size:{size}px">{spans}</div>')
        t0, t1 = cues.start[c], cues.end[c]
        tl.init(f'#{cid}', '{autoAlpha: 0}')
        tl.fromto(f'#{cid}', '{autoAlpha: 0, y: 14}', '{autoAlpha: 1, y: 0, duration: .22, ease: "power2.out"}', round(t0 - 0.12, 3))
        for i, wd in enumerate(words):
            tl.to(f'#{cid}-{i}', '{opacity: 1, duration: .08}', round(t0 + wd['start'], 3))
        tl.to(f'#{cid}', '{autoAlpha: 0, duration: .2, ease: "power2.in"}', round(t1 + 0.25, 3))
    return ''.join(out)
