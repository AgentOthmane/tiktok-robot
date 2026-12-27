/* Couche documentaire commune, dessinée par-dessus la scène et sous les sous-titres :
   recadrages toutes les 3,5 s, particules, et plans pleins (chiffres, graphiques, frises, cartes).
   Usage dans scene.js :
     import {makeDoc} from './doc.js';
     const DOC=await makeDoc(g,meta,CARDS,{particles:'dust'});
     // ajouter DOC.events aux bruitages, DOC.cuts(cuts) aux plans, DOC.draw(t) juste avant captions(t)
   Carte = {id, word, n?, shift?, dur?, type, title?, ...}
   types : stat {value, unit?, label, prefix?} · bars {items:[[nom, valeur, affiché?]]} · donut {pct, label}
           timeline {items:[[année, texte]], on} · people {total, on, label} · map {center:[lon,lat], zoom, focus?:[pays], pins?, route?} */
import {feature} from './node_modules/topojson-client/src/index.js';

export async function makeDoc(g, meta, cards, opt = {}) {
  const W = 1080, H = 1920, TAU = Math.PI * 2;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = clamp(x); return x * x * (3 - 2 * x); }, lerp = (a, b, t) => a + (b - a) * t;
  const out = x => 1 - Math.pow(1 - clamp(x), 3);
  const hash = i => { const s = Math.sin(i * 91.7 + 17.3) * 43758.5453; return s - Math.floor(s); };
  const S = {}; meta.forEach(m => S[m.id] = m);
  const END = meta[meta.length - 1].b;
  const norm = x => x.toLowerCase().replace(/[.,?!:«»]/g, '');

  const list = [];
  for (const c of cards) {
    const m = S[c.id]; if (!m) continue;
    const found = c.word ? m.words.filter(w => norm(w.w).startsWith(norm(c.word)))[c.n || 0] : m.words[0];
    if (!found) { console.log('doc: mot absent', c.id, c.word); continue; }
    const a = Math.max(.6, found.t + (c.shift || 0) - .08), b = Math.min(END - .4, a + (c.dur || 2.6));
    list.push({ ...c, a, b });
  }
  list.sort((x, y) => x.a - y.a);
  for (let i = 1; i < list.length; i++) if (list[i - 1].b > list[i].a) list[i - 1].b = list[i].a;

  let feats = null;
  if (list.some(c => c.type === 'map')) {
    const atlas = await (await fetch('./node_modules/world-atlas/countries-50m.json')).json();
    feats = feature(atlas, atlas.objects.countries).features.filter(f => f.geometry).map(f => ({
      name: f.properties.name,
      rings: (f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates).map(p => p[0])
    }));
  }

  const SND = { stat: 'slam', bars: 'riser', donut: 'ping', timeline: 'tick', people: 'rattle', map: 'flip' };
  const events = [];
  for (const c of list) { events.push([+c.a.toFixed(3), c.snd || SND[c.type], c.vol || .7]); events.push([+(c.a + .45).toFixed(3), 'scratch', .5]); }

  function text(s, x, y, size, color = '#fff', max = 960) {
    g.font = `900 ${size}px Mont`; const w = g.measureText(s).width; if (w > max) { size *= max / w; g.font = `900 ${size}px Mont`; }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = size * .14; g.strokeStyle = '#05070d'; g.strokeText(s, x, y); g.fillStyle = color; g.fillText(s, x, y);
  }
  function wrap(s, x, y, size, color, max = 900) {
    g.font = `900 ${size}px Mont`; const lines = []; let cur = '';
    for (const w of s.split(' ')) { const n = cur ? cur + ' ' + w : w; if (g.measureText(n).width > max && cur) { lines.push(cur); cur = w; } else cur = n; }
    lines.push(cur); lines.forEach((l, i) => text(l, x, y + i * size * 1.25, size, color, max));
  }
  const box = (x, y, w, h, r, fill) => { g.fillStyle = fill; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
  const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  const accent = opt.accent || '#ff2d55';

  function backdrop(u, t) {
    const gr = g.createRadialGradient(540, 760, 60, 540, 760, 1300); gr.addColorStop(0, '#152642'); gr.addColorStop(1, '#04060d'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    g.strokeStyle = 'rgba(90,150,230,.13)'; g.lineWidth = 2; const o = (t * 46) % 90;
    for (let x = -90 + o; x < W + 90; x += 90) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
    for (let y = -90 + o; y < H + 90; y += 90) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    for (let i = 0; i < 70; i++) { const y = (hash(i) * H - t * (40 + hash(i + 1) * 90)) % H; g.fillStyle = `rgba(150,200,255,${.12 + .3 * hash(i + 2)})`; g.beginPath(); g.arc(hash(i + 3) * W, y < 0 ? y + H : y, 2 + hash(i + 4) * 5, 0, TAU); g.fill(); }
    g.strokeStyle = 'rgba(120,190,255,.22)'; g.lineWidth = 6; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(540, 800, 430 + i * 90, t * (i % 2 ? -.6 : .5) + i, t * (i % 2 ? -.6 : .5) + i + 1.7); g.stroke(); }
  }
  function heading(s, u) { if (!s) return; const k = out(u / .3); g.save(); g.globalAlpha = k; g.translate((1 - k) * -300, 0); box(140, 250, 800 * k, 12, 6, accent); text(s, 540, 345, 74, '#fff'); g.restore(); }

  const draws = {
    stat(c, u) {
      const k = out(u / .9), num = typeof c.value === 'number' ? (c.prefix || '') + fmt(c.value * (c.still ? 1 : k)) : c.value;
      const s = lerp(2.2, 1, out(u / .25)); g.save(); g.translate(540, 760); g.scale(s, s); text(num, 0, 0, 290, c.color || '#ffd23f', 940); g.restore();
      if (c.unit) text(c.unit, 540, 990, 100, '#fff');
      box(540 - 390 * out(u / .7), 1060, 780 * out(u / .7), 14, 7, accent);
      wrap(c.label, 540, 1140, 54, '#d3def5');
    },
    bars(c, u) {
      const max = Math.max(...c.items.map(i => i[1])), n = c.items.length, step = Math.min(260, 780 / n);
      c.items.forEach(([name, v, shown], i) => {
        const k = out((u - .15 - i * .22) / .8), y = 500 + i * step;
        g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = '900 50px Mont'; g.fillStyle = '#cdd8ef'; g.fillText(name, 90, y);
        box(90, y + 42, 900, 84, 42, 'rgba(255,255,255,.08)');
        const w = Math.max(84, 900 * v / max * k); box(90, y + 42, w, 84, 42, v === max ? accent : '#3f8fe0');
        if (k > .05) text(shown ?? fmt(v * k), clamp(90 + w - 130, 220, 860), y + 86, 56, '#fff', 240);
      });
    },
    donut(c, u) {
      const k = out(u / 1.1), a = -Math.PI / 2;
      g.lineWidth = 120; g.lineCap = 'butt'; g.strokeStyle = 'rgba(255,255,255,.1)'; g.beginPath(); g.arc(540, 800, 320, 0, TAU); g.stroke();
      g.strokeStyle = accent; g.beginPath(); g.arc(540, 800, 320, a, a + TAU * c.pct / 100 * k); g.stroke();
      text(c.shown || Math.round(c.pct * k) + ' %', 540, 800, 170, '#ffd23f', 480);
      wrap(c.label, 540, 1185, 50, '#d3def5');
    },
    timeline(c, u) {
      const n = c.items.length, step = n > 1 ? Math.min(300, 600 / (n - 1)) : 0, k = out(u / 1);
      box(195, 500, 10, (step * (n - 1) + 40) * k, 5, '#35507e');
      c.items.forEach(([year, label], i) => {
        const y = 520 + i * step, q = out((u - i * .18) / .35), on = i === c.on; if (q <= 0) return;
        g.save(); g.globalAlpha = q; g.translate((1 - q) * 250, 0);
        g.fillStyle = on ? accent : '#6c8fd0'; g.beginPath(); g.arc(200, y, on ? 34 + Math.sin(u * 8) * 4 : 20, 0, TAU); g.fill();
        g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = `900 ${on ? 104 : 74}px Mont`; g.fillStyle = on ? '#ffd23f' : '#8fa3cc'; g.fillText(year, 270, y - 26);
        g.font = '900 52px Mont'; const w = g.measureText(label).width; g.font = `900 ${Math.min(52, 52 * 720 / w)}px Mont`; g.fillStyle = on ? '#fff' : '#8fa3cc'; g.fillText(label, 272, y + 52);
        g.restore();
      });
    },
    people(c, u) {
      const cols = c.total <= 10 ? Math.min(5, c.total) : 10, rows = Math.ceil(c.total / cols), dx = Math.min(200, 860 / cols), x0 = 540 - dx * cols / 2, s = dx / 200, dy = Math.min(dx * 1.6, 620 / rows);
      for (let i = 0; i < c.total; i++) {
        const q = out((u - i * (.5 / c.total)) / .25); if (q <= 0) continue;
        const x = x0 + dx * (i % cols + .5), y = 500 + dy * Math.floor(i / cols) + dy / 2, lit = i < c.on && u > .55 + i * (.8 / c.total);
        g.save(); g.translate(x, y); g.scale(s * q, s * q); g.fillStyle = lit ? accent : '#4d5f86';
        g.beginPath(); g.arc(0, -95, 42, 0, TAU); g.fill(); g.beginPath(); g.roundRect(-58, -42, 116, 150, 46); g.fill(); g.restore();
      }
      if (c.value) text(c.value, 540, 1070, 110, '#ffd23f');
      wrap(c.label, 540, 1170, 46, '#d3def5');
    },
    map(c, u, t) {
      const z = c.zoom * lerp(c.from || .55, 1.06, sm(u / 2.2)), cl = Math.cos(c.center[1] * Math.PI / 180);
      const P = ([lon, lat]) => [540 + (lon - c.center[0]) * z * cl, 820 - (lat - c.center[1]) * z];
      for (const f of feats) {
        const hi = (c.focus || []).includes(f.name);
        g.beginPath();
        for (const r of f.rings) { let prev = null; for (const p of r) { const [x, y] = P(p); if (prev !== null && Math.abs(p[0] - prev) < 180) g.lineTo(x, y); else g.moveTo(x, y); prev = p[0]; } }
        g.fillStyle = hi ? accent : '#1d3558'; if (hi) g.globalAlpha = .75 + .25 * Math.sin(t * 6); g.fill(); g.globalAlpha = 1;
        g.strokeStyle = hi ? '#fff' : '#4aa8e8'; g.lineWidth = hi ? 5 : 2.5; g.stroke();
      }
      if (c.route) {
        const k = out((u - .4) / 1.3), [x1, y1] = P(c.route[0]), [x2, y2] = P(c.route[1]);
        g.save(); g.strokeStyle = '#ffd23f'; g.lineWidth = 11; g.lineCap = 'round'; g.setLineDash([30, 20]); g.lineDashOffset = -t * 100;
        g.beginPath(); g.moveTo(x1, y1); g.lineTo(lerp(x1, x2, k), lerp(y1, y2, k)); g.stroke(); g.setLineDash([]); g.fillStyle = '#fff'; g.beginPath(); g.arc(lerp(x1, x2, k), lerp(y1, y2, k), 16, 0, TAU); g.fill(); g.restore();
      }
      (c.pins || []).forEach(([pos, name, dy = -80], i) => {
        const q = out((u - .25 - i * .3) / .3); if (q <= 0) return; const [x, y] = P(pos);
        g.strokeStyle = '#ffd23f'; g.lineWidth = 6; for (let r = 0; r < 2; r++) { const p = (u * .9 + r / 2) % 1; g.globalAlpha = 1 - p; g.beginPath(); g.arc(x, y, 18 + p * 90, 0, TAU); g.stroke(); }
        g.globalAlpha = q; g.fillStyle = '#ffd23f'; g.beginPath(); g.arc(x, y, 18, 0, TAU); g.fill(); text(name, x, y + dy - (1 - q) * 50, 64, '#fff', 620); g.globalAlpha = 1;
      });
    }
  };

  const snap = document.createElement('canvas'); snap.width = W; snap.height = H; const sg = snap.getContext('2d');
  function reframe(z, ox, oy) {
    sg.clearRect(0, 0, W, H); sg.drawImage(g.canvas, 0, 0);
    g.drawImage(snap, -(z - 1) * W * ox, -(z - 1) * H * oy, W * z, H * z);
  }
  function particles(t) {
    const kind = opt.particles || 'dust', n = kind === 'snow' || kind === 'rain' ? 90 : 46;
    g.save();
    for (let i = 0; i < n; i++) {
      const sp = kind === 'rain' ? 1500 : kind === 'ash' ? 130 : kind === 'embers' ? -120 : kind === 'snow' ? 100 : -35;
      const y = (((hash(i) * H + t * sp * (.5 + hash(i + 1))) % H) + H) % H, x = ((hash(i + 2) * W + Math.sin(t * (.6 + hash(i + 3)) + i) * 60 + t * 25) % W), r = 2 + hash(i + 4) ** 3 * 14;
      g.globalAlpha = .12 + .32 * hash(i + 5);
      if (kind === 'rain') { g.strokeStyle = '#bcd4ff'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 8, y + 50); g.stroke(); continue; }
      g.fillStyle = kind === 'embers' ? '#ff9a3c' : kind === 'ash' ? '#d8d0c8' : '#dfeaff';
      g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
    }
    g.restore();
  }

  function draw(t) {
    if (t >= END - .2) return;
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.shadowBlur = 0; g.setLineDash([]);
    const c = list.find(c => t >= c.a && t < c.b);
    if (!c) {
      /* nouveau cadrage toutes les 3,5 s, avec une lente avancée */
      const step = Math.floor(t / 3.5), q = t / 3.5 - step, v = step % 4;
      const z = [1.0, 1.035, 1.01, 1.045][v] + q * .015;
      if (opt.reframe !== false && step > 0 && z > 1.001) reframe(z, [.5, .46, .54, .5][v], .48);
      particles(t);
    } else {
      const u = t - c.a, d = c.b - c.a;
      g.save(); backdrop(u, t); const z = 1 + .06 * (u / d); g.translate(540, 820); g.scale(z, z); g.translate(-540, -820);
      draws[c.type](c, u, t); heading(c.title, u); g.restore();
      /* entrée et sortie : bandes, flash, décalage */
      const edge = Math.min(u, c.b - t);
      if (edge < .16) {
        const k = 1 - edge / .16; sg.clearRect(0, 0, W, H); sg.drawImage(g.canvas, 0, 0);
        for (let i = 0; i < 14; i++) { const y = hash(i + Math.floor(t * 30)) * H, h = 30 + hash(i) * 110; g.drawImage(snap, 0, y, W, h, (hash(i * 3 + Math.floor(t * 30)) - .5) * 300 * k, y, W, h); }
        g.fillStyle = `rgba(255,255,255,${.5 * k * k})`; g.fillRect(0, 0, W, H);
      }
    }
    g.restore();
  }

  /* miniature pour les scènes qui n'en ont pas */
  function cover(lines) {
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
    g.fillStyle = 'rgba(4,8,20,.45)'; g.fillRect(0, 0, W, H); g.fillStyle = 'rgba(6,10,22,.84)'; g.fillRect(0, 640, W, 640);
    g.fillStyle = accent; g.fillRect(0, 640, W, 14); g.fillRect(0, 1266, W, 14);
    lines.forEach(([s, size, color], i) => text(s, 540, 640 + (i + .5) * 626 / lines.length + 7, size, color, 990));
    g.restore();
  }

  return { events, draw, cover, list, cuts: cuts => [...new Set([...cuts, ...list.flatMap(c => [c.a, c.b])])].sort((a, b) => a - b) };
}
