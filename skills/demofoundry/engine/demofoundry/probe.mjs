/* Read an episode's compositions in headless Chrome for `demofoundry audit`.
 *
 * Takes a JSON job on stdin, prints {motion: [[t0, t1], …], hits: [{t, a, b, area}, …], subjects: [{t, ids, size, off}, …],
 * entries: [{t, id, box}, …], type: [{t, pieces: [{id, kind, box, size, words}], boxes: [{cat, id, box}]}, …]} in episode time.
 * ``entries`` are elements that fade in from nothing although they can already be seen just before: candidates for a
 * flash, confirmed by the audit on real frames. ``type`` samples every element marked ``data-df-type`` every
 * ``job.type.step`` seconds: the box its visible letters cover on screen (masks and clips applied), their smallest
 * size on screen, and the boxes of ``job.type.categories`` (the interface) at the same moment.
 * Needs PUPPETEER_MODULE and CHROME_BIN. Each composition mounts on its own page and is seeked by its
 * own timeline: bounding boxes are what is projected on screen, tween spans are what GSAP really runs.
 */
import fs from 'node:fs';
import {createRequire} from 'node:module';

const job = JSON.parse(fs.readFileSync(0, 'utf8'));
const {rules, step, canvas: [W, H]} = job;
const puppeteer = createRequire(import.meta.url)(process.env.PUPPETEER_MODULE);

const within = (list, t) => (list || []).some(([a, b]) => t >= a && t <= b);
const subjectsAt = t => new Set((rules.subjects || []).filter(([a, b]) => t >= a && t <= b).flatMap(s => s[2]));
const peripheral = new Set(rules.peripheral || []);
const allowed = (a, b) => (rules.allow || []).some(([x, y]) => (x === a || x === '*') && (y === b || y === '*') || (x === b || x === '*') && (y === a || y === '*'));
const minArea = rules.min_area ?? 300;

function collide(boxes, t) {
  const subject = subjectsAt(t), out = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const A = boxes[i], B = boxes[j];
    if (A.id === B.id || allowed(A.cat, B.cat)) continue;
    const node = A.cat === 'node' ? A : B.cat === 'node' ? B : null, other = node === A ? B : A;
    if (node && other.cat !== 'node' && peripheral.has(other.cat) && !subject.has(node.id)) continue;
    const w = Math.min(A.box[2], B.box[2]) - Math.max(A.box[0], B.box[0]);
    const h = Math.min(A.box[3], B.box[3]) - Math.max(A.box[1], B.box[1]);
    if (w > 0 && h > 0 && w * h >= minArea) out.push({t: Math.round(t * 100) / 100, a: `${A.cat}:${A.id}`, b: `${B.cat}:${B.id}`, area: Math.round(w * h)});
  }
  return out;
}

const browser = await puppeteer.launch({executablePath: process.env.CHROME_BIN, headless: true, args: ['--no-sandbox']});
const motion = [], hits = [], subjects = [], entries = [], type = [];
for (const scene of job.scenes) {
  const page = await browser.newPage();
  await page.setViewport({width: W, height: H});
  await page.goto(new URL(scene.src, job.base).href, {waitUntil: 'domcontentloaded'});
  // HyperFrames resolves a composition's paths from the project root, not from the file's folder.
  const broken = await page.evaluate(async base => {
    const b = document.createElement('base');
    b.href = base;
    document.head.prepend(b);
    const loads = [...document.querySelectorAll('link[rel=stylesheet]')].map(old => new Promise(done => {
      const link = document.createElement('link');
      link.rel = 'stylesheet';
      link.href = new URL(old.getAttribute('href'), base).href;
      link.onload = () => done(null);
      link.onerror = () => done(old.getAttribute('href'));
      old.replaceWith(link);
    }));
    return (await Promise.all(loads)).filter(Boolean);
  }, job.base);
  if (broken.length) {                          // boxes measured without the kit's CSS would be wrong
    console.error(`${scene.src}: stylesheet did not load: ${broken.join(', ')}`);
    process.exit(3);
  }
  for (let left = 3; ; left--) {                // GSAP comes from a CDN: ride out a dropped connection, then say so
    const failed = await page.addScriptTag({url: job.gsap}).then(() => null, e => e);
    if (!failed) break;
    if (left === 1) {
      console.error(`could not load ${job.gsap}: is this machine online?`);
      process.exit(3);
    }
    await new Promise(done => setTimeout(done, 2000));
  }
  const {duration, spans} = await page.evaluate(id => {
    window.__timelines = {};
    const frag = document.querySelector('template').content.cloneNode(true);
    const scripts = [...frag.querySelectorAll('script')];
    scripts.forEach(s => s.remove());
    document.body.style.margin = 0;
    document.body.appendChild(frag);
    for (const m of document.querySelectorAll('video,audio')) { m.removeAttribute('src'); m.load?.(); }
    scripts.forEach(s => new Function(s.textContent)());
    const tl = window.__timelines[id], spans = [];
    window.__entries = [];
    const walk = (parent, base) => {
      for (const c of parent.getChildren(false, true, true)) {
        const start = base + c.startTime();
        if (c.getChildren) { walk(c, start); continue; }
        spans.push([start, start + c.totalDuration()]);
        const from = c.vars.startAt;                              // gsap.fromTo
        if (from && (from.autoAlpha === 0 || from.opacity === 0)) window.__entries.push([start, c.targets().filter(n => n.id)]);
      }
    };
    walk(tl, 0);
    for (const v of document.querySelectorAll('video[data-start][data-duration]')) {
      const s = Number(v.dataset.start);
      spans.push([s, s + Number(v.dataset.duration)]);
    }
    return {duration: tl.duration(), spans};
  }, scene.id);
  // sample to the scene's end, not to its last tween: a film that holds still at the end (a name on an end card)
  // is still on screen, and its type is read there
  const sampled = Math.max(duration, scene.duration || 0);
  for (const [a, b] of spans) motion.push([scene.start + a, scene.start + Math.max(b, a + .3)]);
  await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.complete || new Promise(r => { i.onload = i.onerror = r; }))]));
  const flashes = await page.evaluate(({id, W, H}) => {
    const tl = window.__timelines[id], out = [];
    const shown = el => {
      let o = 1;
      for (let n = el; n instanceof Element; n = n.parentElement) {
        const s = getComputedStyle(n);
        if (s.display === 'none' || s.visibility === 'hidden') return 0;
        o *= Number(s.opacity);
      }
      return o;
    };
    for (const [t, els] of window.__entries) {
      if (t < .05) continue;
      tl.seek(t - .02, false);
      for (const el of els) {
        const r = el.getBoundingClientRect();
        const box = [Math.max(0, r.left), Math.max(0, r.top), Math.min(W, r.right), Math.min(H, r.bottom)];
        if (shown(el) > .2 && box[2] - box[0] > 8 && box[3] - box[1] > 8) out.push({t, id: el.id, box});
      }
    }
    return out;
  }, {id: scene.id, W, H});
  entries.push(...flashes.map(f => ({...f, t: Math.round((scene.start + f.t) * 1000) / 1000})));
  if (job.type) for (let i = 0; i * job.type.step <= sampled + 1e-6; i++) {
    const local = i * job.type.step;
    const got = await page.evaluate(({local, id, cats}) => {
      window.__timelines[id].seek(local, false);
      const seen = el => {
        let o = 1;
        for (let n = el; n instanceof Element; n = n.parentElement) {
          const s = getComputedStyle(n);
          if (s.display === 'none' || s.visibility === 'hidden') return 0;
          o *= Number(s.opacity);
        }
        return o;
      };
      const clipped = (el, r) => {            // what a mask (overflow) leaves of a rect; the frame's own edge is not a clip
        let [x0, y0, x1, y1] = [r.left, r.top, r.right, r.bottom];
        for (let n = el.parentElement; n instanceof Element && n !== document.body; n = n.parentElement) {
          const s = getComputedStyle(n);
          if (s.overflowX === 'visible' && s.overflowY === 'visible') continue;
          const c = n.getBoundingClientRect();
          x0 = Math.max(x0, c.left); y0 = Math.max(y0, c.top); x1 = Math.min(x1, c.right); y1 = Math.min(y1, c.bottom);
        }
        return x1 - x0 >= 1 && y1 - y0 >= 1 ? [x0, y0, x1, y1] : null;
      };
      const pieces = [];
      for (const el of document.querySelectorAll('[data-df-type]')) {
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, size = Infinity, text = '';
        const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        for (let n = walk.nextNode(); n; n = walk.nextNode()) {
          const p = n.parentElement;
          if (!n.data.trim() || seen(p) < .5) continue;
          const range = document.createRange();
          range.selectNodeContents(n);
          let shown = false;
          for (const r of range.getClientRects()) {
            const c = r.width >= 1 && r.height >= 1 && clipped(p, r);
            if (!c) continue;
            x0 = Math.min(x0, c[0]); y0 = Math.min(y0, c[1]); x1 = Math.max(x1, c[2]); y1 = Math.max(y1, c[3]);
            shown = true;
          }
          if (!shown) continue;
          const scale = p.offsetHeight ? p.getBoundingClientRect().height / p.offsetHeight : 1;   // its transforms and the camera's
          size = Math.min(size, parseFloat(getComputedStyle(p).fontSize) * scale);
          text += n.data + ' ';
        }
        if (x0 !== Infinity) pieces.push({id: el.id || el.dataset.dfType, kind: el.dataset.dfType, box: [x0, y0, x1, y1].map(v => Math.round(v)),
                                          size: Math.round(size * 10) / 10, words: text.trim().split(/\s+/).length});
      }
      const boxes = [];
      if (pieces.length) for (const [cat, sels] of Object.entries(cats)) for (const sel of sels) for (const el of document.querySelectorAll(sel)) {
        if (seen(el) < .2) continue;
        const r = el.getBoundingClientRect();
        if (r.width >= 4 && r.height >= 4) boxes.push({cat, id: el.id || el.closest('[id]')?.id || sel, box: [r.left, r.top, r.right, r.bottom]});
      }
      return {pieces, boxes};
    }, {local, id: scene.id, cats: job.type.categories});
    if (got.pieces.length) type.push({t: Math.round((scene.start + local) * 1000) / 1000, ...got});
  }
  const measure = Object.keys(rules.categories).length || (rules.subjects || []).length;
  if (measure) for (let i = 0; i * step <= sampled + 1e-6; i++) {
    const local = i * step, t = scene.start + local;
    if (within(rules.skip, t)) continue;
    const boxes = await page.evaluate(({local, id, cats, W, H}) => {
      window.__timelines[id].seek(local, false);
      const seen = el => {
        let o = 1;
        for (let n = el; n instanceof Element; n = n.parentElement) {
          const s = getComputedStyle(n);
          if (s.display === 'none' || s.visibility === 'hidden') return 0;
          o *= Number(s.opacity);
        }
        return o;
      };
      // An empty frame is nothing to collide with: a headline that has left keeps its box, its words are hidden.
      const bare = s => s.backgroundColor === 'rgba(0, 0, 0, 0)' && s.backgroundImage === 'none' && s.boxShadow === 'none' && !parseFloat(s.borderTopWidth);
      const draws = n => n.matches('img,svg,video,canvas') || [...n.childNodes].some(c => c.nodeType === 3 && c.data.trim());
      const left = el => {
        if (draws(el) || !bare(getComputedStyle(el))) return false;
        const inner = [...el.querySelectorAll('*')], painted = inner.filter(n => draws(n) || !bare(getComputedStyle(n)));
        return painted.length > 0 && painted.every(n => seen(n) < .2);
      };
      const out = [];
      for (const [cat, sels] of Object.entries(cats)) for (const sel of sels) for (const el of document.querySelectorAll(sel)) {
        if (seen(el) < .2 || left(el)) continue;
        const r = el.getBoundingClientRect();
        const x0 = Math.max(0, r.left), y0 = Math.max(0, r.top), x1 = Math.min(W, r.right), y1 = Math.min(H, r.bottom);
        if (x1 - x0 < 4 || y1 - y0 < 4) continue;
        out.push({cat, id: el.id || el.closest('[id]')?.id || sel, box: [x0, y0, x1, y1]});
      }
      return out;
    }, {local, id: scene.id, cats: rules.categories, W, H});
    if (!within(rules.static_hide, t)) for (const [cat, list] of Object.entries(rules.static || {})) for (const [x, y, w, h] of list) boxes.push({cat, id: 'static', box: [x, y, x + w, y + h]});
    hits.push(...collide(boxes, t));
    const ids = [...subjectsAt(t)];
    if (ids.length) {
      const box = await page.evaluate(ids => {
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const id of ids) {
          const el = document.getElementById(id);
          if (!el) continue;
          const r = el.getBoundingClientRect();
          if (r.width < 1 || r.height < 1) continue;
          x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom);
        }
        return x0 === Infinity ? null : [x0, y0, x1, y1];
      }, ids);
      if (box) subjects.push({t: Math.round(t * 100) / 100, ids, size: Math.max((box[2] - box[0]) / W, (box[3] - box[1]) / H),
                                off: [Math.round((box[0] + box[2]) / 2 - W * 0.5), Math.round((box[1] + box[3]) / 2 - H * 0.47)]});   // from the optical centre
    }
  }
  await page.close();
}
await browser.close();
console.log(JSON.stringify({motion, hits, subjects, entries, type}));
