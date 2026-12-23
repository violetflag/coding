// 2D 저사양 모드의 방: 3D 방을 의자에 앉은 눈 자리에서 찍어 둔 사진(tools/lite-photo.mjs) 위에 움직이는 것만 얹는다.
// 사진은 두 가지다.
//  1) 빛 층 사진(P.layers, tools/photoroom 의 Blender 계산): 같은 방을 불빛 세기만 바꿔 계산한 사진 석 장을 겹쳐 두고, 투명도로 그 사이를 잇는다.
//     불꽃은 실제 연소처럼 계산한 동영상(P.flame)이고, 검은 바탕을 밝은 쪽만 더하는 방식(screen)으로 얹는다. 앞의 장작 더미가 가리는 곳은 동영상에서 이미 잘려 있다.
//  2) 3D 방을 찍은 사진(tools/lite-photo.mjs): 층(아래에서 위로)은 화실 속 불(미리 만든 불 동영상, 없으면 2D로 그린 불꽃) → 화구 구멍을 뚫은 방 사진 → 불빛 일렁임 → 촛불 빛.
// 어느 쪽이든 일렁임은 겹친 층의 투명도만 바꾸므로 그래픽카드는 화면을 합치기만 한다(3D 계산 없음).
import { matrix3d, readBake } from '../fire/bakedFiles.js';

// ---- 작은 그리기 도구 (견본 demo.html 에서 옮김)
const rng = (a) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16), f = (v) => Math.max(0, Math.min(255, Math.round(k >= 0 ? v + (255 - v) * k : v * (1 + k)))); return `rgb(${f(n >> 16)},${f(n >> 8 & 255)},${f(n & 255)})`; };
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
const radial = (c, x, y, r, stops, sx = 1, sy = 1) => { c.save(); c.translate(x, y); c.scale(sx, sy); const gr = c.createRadialGradient(0, 0, 0, 0, 0, r); for (const [o, col] of stops) gr.addColorStop(o, col); c.fillStyle = gr; c.fillRect(-r, -r, r * 2, r * 2); c.restore(); };
const mk = (w, h) => Object.assign(document.createElement('canvas'), { width: Math.max(1, Math.round(w)), height: Math.max(1, Math.round(h)) });
const el = (tag, css, props = {}) => { const e = Object.assign(document.createElement(tag), props); if (css) e.style.cssText = css; return e; };

// 불빛의 일렁임(0.6 ~ 1.06, 평균 0.86): 여러 사인파를 겹친다
export function flicker(t) { return Math.max(0.6, Math.min(1.06, 0.86 + 0.07 * Math.sin(t * 7.3) + 0.045 * Math.sin(t * 13.7 + 1.3) + 0.03 * Math.sin(t * 23.1 + 0.5) + 0.025 * Math.sin(t * 3.1 + 2))); }

// 불의 혀 하나: 아래가 넓고 위가 뾰족한 곡선 모양이 흔들린다
function tongue(c, x, base, w, h, lean, t, ph, col0, col1) {
  const s = Math.sin(t * 3.1 + ph) * 0.5 + Math.sin(t * 5.3 + ph * 1.7) * 0.3 + Math.sin(t * 8.9 + ph * 0.6) * 0.2;
  const hh = h * (0.84 + 0.16 * Math.sin(t * 4.7 + ph * 2.1) + 0.07 * Math.sin(t * 11.3 + ph));
  const tx = x + lean + s * w * 0.38, ty = base - hh, mx = s * w * 0.2;
  const gr = c.createLinearGradient(0, base, 0, ty); gr.addColorStop(0, col0); gr.addColorStop(1, col1); c.fillStyle = gr;
  c.beginPath(); c.moveTo(x - w / 2, base);
  c.bezierCurveTo(x - w * 0.66 + mx * 0.4, base - hh * 0.36, x - w * 0.16 + mx, base - hh * 0.6, tx, ty);
  c.bezierCurveTo(x + w * 0.2 + mx, base - hh * 0.52, x + w * 0.7 + mx * 0.4, base - hh * 0.3, x + w / 2, base); c.closePath(); c.fill();
}
const TONGUES = [[-64, 44, 92, -8, 0.3], [-30, 62, 150, 4, 1.9], [4, 70, 186, -6, 3.4], [40, 58, 142, 8, 5.2], [72, 42, 96, 4, 6.6], [-12, 40, 116, 0, 8.1], [22, 36, 100, -4, 9.7]];

// 2D 불꽃: 바깥 붉은 층, 주황 층, 노란 속, 흰 심지, 떨어져 나가는 작은 불꽃과 불티. power 0~1 이 높이와 혀의 수를 정한다
function drawFire(c, parts, cx, base, sc, t, dt, power) {
  c.save(); c.globalCompositeOperation = 'lighter';
  radial(c, cx, base - 20 * sc, 190 * sc, [[0, `rgba(255,150,50,${0.42 * power})`], [0.5, `rgba(255,90,20,${0.16 * power})`], [1, 'rgba(255,60,10,0)']]);
  const n = power > 0.9 ? 7 : power > 0.7 ? 5 : power > 0.3 ? 3 : 2, hk = 0.45 + 0.55 * power;
  const layer = (wk, hk2, dtp, c0, c1, step = 1) => { for (let i = 0; i < n; i += step) { const [dx, w, h, lean, ph] = TONGUES[i]; tongue(c, cx + dx * sc, base, w * sc * wk, h * sc * hk * hk2, lean * sc, t + dtp, ph, c0, c1); } };
  layer(1.25, 1, 0, 'rgba(255,96,16,.78)', 'rgba(190,30,8,0)');
  layer(0.9, 0.8, 0.13, 'rgba(255,170,40,.85)', 'rgba(255,110,20,0)');
  layer(0.56, 0.56, 0.27, 'rgba(255,232,130,.9)', 'rgba(255,190,60,0)');
  layer(0.3, 0.32, 0.4, 'rgba(255,250,220,.85)', 'rgba(255,236,150,0)', 2);
  if (parts.lets.length < 5 && Math.random() < dt * 4 * power) parts.lets.push({ x: cx + (Math.random() - 0.5) * 90 * sc, y: base - (110 + Math.random() * 60) * sc * hk, life: 0, ph: Math.random() * 7 });
  for (const p of parts.lets) { p.life += dt * 1.9; p.y -= dt * 150 * sc; const k = 1 - p.life; if (k > 0) tongue(c, p.x, p.y + 16 * sc, 20 * sc * k, 38 * sc * k, 0, t, p.ph, `rgba(255,170,50,${0.7 * k})`, 'rgba(255,90,20,0)'); }
  parts.lets = parts.lets.filter((p) => p.life < 1);
  if (parts.sparks.length < 26 && Math.random() < dt * 9 * power) parts.sparks.push({ x: cx + (Math.random() - 0.5) * 110 * sc, y: base - 30 * sc, vx: (Math.random() - 0.5) * 46, vy: -(90 + Math.random() * 150), life: 0, ph: Math.random() * 7 });
  for (const p of parts.sparks) { p.life += dt * (0.55 + Math.random() * 0.1); p.vx += Math.sin(t * 6 + p.ph) * 60 * dt; p.vy += 26 * dt; p.x += p.vx * dt * sc; p.y += p.vy * dt * sc; const k = 1 - p.life; if (k > 0) { c.fillStyle = `rgba(255,${150 + 90 * k | 0},${60 + 100 * k | 0},${k})`; c.beginPath(); c.arc(p.x, p.y, 1.2 + 1.6 * k, 0, 7); c.fill(); } }
  parts.sparks = parts.sparks.filter((p) => p.life < 1);
  c.restore();
}
// 화실 안쪽 벽돌(한 번만 그린다)
function paintBricks(w, h) {
  const a = mk(w, h), c = a.getContext('2d'), r = rng(13); c.fillStyle = '#2a140c'; c.fillRect(0, 0, w, h);
  for (let row = 0; row * 22 < h; row++) for (let x = -(row % 2) * 30; x < w; x += 60) { c.fillStyle = shade('#8a4326', (r() - 0.5) * 0.3); rr(c, x + 2, row * 22 + 2, 56, 18, 2); c.fill(); }
  return a;
}

// ---- 미리 만든 불 동영상: 사진과 같은 눈 자리에서 만든 것만 쓴다. 두 동영상을 번갈아 틀어 이음매 없이 되풀이한다
const FADE = 0.8, NEAR = 0.03, EMBER = 0.294;   // EMBER: 장작이 하나도 없을 때의 불 세기(fuelPower([0,0,0]) / POWER_MAX)
class BakedLite {
  constructor(stage, P) { this.stage = stage; this.P = P; this.seat = null; this.cur = -1; this.ready = false; this.fading = null; this.level = 1; this.on = false; }
  async load() {
    const b = await readBake().catch((e) => { console.warn('미리 만든 불을 읽지 못했습니다', e); return null; });
    const E = this.P.eye, seat = b?.seats.find((s) => Math.hypot(s.eye[0] - E[0], s.eye[1] - E[1], s.eye[2] - E[2]) < NEAR);
    if (!seat) return false;
    this._mount(b.info, seat);
    // 동영상 네모의 네 귀퉁이(방 좌표)를 사진을 찍은 카메라 행렬로 사진 위 픽셀로 옮긴다
    const m = this.P.matrix, px = ([x, y, z]) => { const w = m[3] * x + m[7] * y + m[11] * z + m[15]; return [((m[0] * x + m[4] * y + m[8] * z + m[12]) / w + 1) / 2 * this.P.w, (1 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) / 2 * this.P.h]; };
    this.box.style.transform = matrix3d(b.info.w, b.info.h, seat.quad.map(px));
    this.stage.prepend(this.box);
    return true;
  }
  _mount(info, seat) {
    this.info = info; this.seat = seat;
    this.box = el('div', `position:absolute;left:0;top:0;width:${info.w}px;height:${info.h}px;transform-origin:0 0;background:#000;opacity:0;transition:opacity .45s;pointer-events:none`);
    this.videos = [0, 1].map(() => { const v = el('video', 'position:absolute;inset:0;width:100%;height:100%;object-fit:fill;opacity:0'); v.muted = true; v.playsInline = true; v.preload = 'auto'; v.disablePictureInPicture = true; return v; });
    this.box.append(this.videos[1], this.videos[0]);
  }
  _set(i, clip) { const v = this.videos[i]; if (v._clip !== clip) { v._clip = clip; v.src = clip.url; v.load(); } else { try { v.currentTime = 0; } catch { /* 아직 못 읽음 */ } } v.pause(); }
  _ok(i) { const v = this.videos[i]; return v.readyState >= 2 && !v.seeking; }
  _show(i, o) { this.videos[i].style.opacity = o; }
  pause() { if (!this.seat) return; for (const v of this.videos) v.pause(); this.cur = -1; this.ready = false; this.fading = null; this.on = false; this.box.style.opacity = 0; }
  // logs: 타고 있는 장작 수. 돌려주는 값: 동영상이 화면에 나오는 중인지
  update(dt, logs) {
    if (!this.seat) return false;
    const want = this.seat.clips['loop' + logs] || this.seat.clips.loop3 || Object.values(this.seat.clips)[0];
    if (this.cur < 0) { this.cur = 0; this._set(0, want); this._show(0, 1); this._show(1, 0); this.ready = false; }
    if (!this.ready) { if (this._ok(this.cur)) { this.ready = true; this.videos[this.cur].play().catch(() => {}); } else return this.on; }
    const i = this.cur, o = 1 - i, v = this.videos[i], end = (isFinite(v.duration) && v.duration > 0 ? v.duration : v._clip.dur) - 0.1, left = end - v.currentTime;
    const next = v._clip !== want ? want : left <= FADE + 0.3 || v.ended ? v._clip : null;
    if (!this.fading && next) { this._set(o, next); this.fading = { t: 0, started: false }; }
    if (this.fading) {
      const F = this.fading, fade = Math.min(FADE, Math.max(0.2, v._clip.dur / 4));
      if (!F.started && this._ok(o) && (v._clip !== this.videos[o]._clip || left <= fade || v.ended)) { F.started = true; this.videos[o].play().catch(() => {}); }
      if (F.started) {
        F.t += dt; const k = Math.min(1, F.t / fade);
        if (i === 0) { this._show(1, 1); this._show(0, 1 - k); } else { this._show(1, 1); this._show(0, k); }
        if (k >= 1) { v.pause(); this._show(o, 1); this._show(i, 0); this.cur = o; this.fading = null; }
      }
    }
    // 불빛: 동영상을 만들 때 함께 적어 둔 광량. 평균이 1이 되게 나눈다
    const cv = this.videos[this.cur], c = cv._clip, L = c.light;
    if (L.length > 1) { if (!c.mean) c.mean = L.reduce((a, x) => a + x, 0) / L.length || 1; const f = Math.min(L.length - 1, Math.max(0, cv.currentTime * this.info.fps)), a = Math.floor(f), b = Math.min(L.length - 1, a + 1); this.level = (L[a] + (L[b] - L[a]) * (f - a)) / c.mean; } else this.level = 1;
    if (!this.on) { this.on = true; this.box.style.opacity = 1; }
    return true;
  }
}

// ---- 사진과 함께 들어 있는 불꽃 동영상(tools/photoroom, 검은 바탕). F: { src, x, y, w, h, fps, dur, light, base }
// 끝과 처음이 이어지게 만든 파일이라 하나를 그대로 되풀이해 튼다. 읽거나 풀지 못하면 failed 가 켜지고, 방은 2D 로 그린 불꽃을 대신 얹는다.
class FlameFilm {
  constructor(stage, F, base) {
    this.F = F; this.on = false; this.failed = false; this.level = 1; this.mean = F.light.reduce((a, x) => a + x, 0) / F.light.length || 1;
    this.box = el('div', `position:absolute;left:${F.x}px;top:${F.y}px;width:${F.w}px;height:${F.h}px;transform-origin:${F.base[0]}px ${F.base[1]}px;mix-blend-mode:screen;background:#000;opacity:0;transition:opacity .45s;pointer-events:none`);
    const v = (this.v = el('video', 'position:absolute;inset:0;width:100%;height:100%;object-fit:fill')); v.muted = v.loop = v.playsInline = true; v.preload = 'auto'; v.disablePictureInPicture = true;
    this.box.append(v); stage.append(this.box);
    // 통째로(1MB 남짓) 읽어 메모리에서 튼다: 프로그램 안의 파일 창구가 중간부터 읽기를 못 하면 되감기가 막히기 때문이다
    this.ready = fetch(base + F.src).then((r) => { if (!r.ok) throw Error(String(r.status)); return r.blob(); })
      .then((b) => new Promise((res, rej) => { v.onloadeddata = res; v.onerror = () => rej(v.error || Error('video')); v.src = URL.createObjectURL(new Blob([b], { type: 'video/webm' })); }))
      .then(() => { this.ok = true; return true; }, (e) => { console.warn('불꽃 동영상을 틀 수 없어 2D 불꽃을 그립니다', e?.message || e); this.failed = true; this.box.remove(); return false; });
  }
  pause() { if (!this.on) return; this.on = false; this.box.style.opacity = 0; clearTimeout(this._t); this._t = setTimeout(() => { if (!this.on) this.v.pause(); }, 500); }
  // k: 불꽃 크기 0~1. 장작이 줄면 밑동(F.base)을 붙들고 낮아지고, 장작이 다 타면 사라져 숯불만 남는다
  update(k) {
    if (!this.ok) return false;
    if (k <= 0.02) { this.pause(); return false; }
    const h = Math.round(Math.pow(Math.min(1, k), 0.6) * 50) / 50, o = Math.min(1, Math.round(k * 250) / 50);
    if (h !== this._h) { this._h = h; this.box.style.transform = `scale(${0.75 + 0.25 * h}, ${0.5 + 0.5 * h})`; }
    if (!this.on || o !== this._o) { this.on = true; this._o = o; this.box.style.opacity = o; }
    if (this.v.paused) this.v.play().catch(() => {});
    // 불빛: 동영상을 만들 때 프레임마다 적어 둔 광량(평균 1). 끝과 처음 사이도 이어서 읽는다
    const L = this.F.light, n = L.length, f = this.v.currentTime * this.F.fps, a = Math.floor(f) % n; this.level = (L[a] + (L[(a + 1) % n] - L[a]) * (f % 1)) / this.mean;
    return true;
  }
}

export class Room2D {
  // P: room-<의자>.json, base: 사진 파일 이름 앞부분('/lite/room-reading')
  constructor(P, base) {
    this.P = P; this.t = 0; this.parts = { lets: [], sparks: [] }; this.soft = false; this.f = 0.86;
    const root = (this.root = el('div', 'position:fixed;inset:0;z-index:1;overflow:hidden;background:#050302', { id: 'lite' }));
    const stage = (this.stage = el('div', `position:absolute;left:0;top:0;width:${P.w}px;height:${P.h}px;transform-origin:0 0`));
    // 화실 속 2D 불(동영상이 없을 때). 구멍 둘레를 조금 넉넉히 덮는 캔버스
    const H = P.hole, xs = H.map((p) => p[0]), ys = H.map((p) => p[1]);
    this.fb = { x: Math.floor(Math.min(...xs)) - 12, y: Math.floor(Math.min(...ys)) - 12 }; this.fb.w = Math.ceil(Math.max(...xs)) + 12 - this.fb.x; this.fb.h = Math.ceil(Math.max(...ys)) + 12 - this.fb.y;
    this.fireCv = el('canvas', `position:absolute;left:${this.fb.x}px;top:${this.fb.y}px;width:${this.fb.w}px;height:${this.fb.h}px`);
    const img = (src) => el('img', `position:absolute;left:0;top:0;width:${P.w}px;height:${P.h}px;user-select:none;-webkit-user-drag:none`, { src: base + src, alt: '', draggable: false, decoding: 'async' });
    this.layers = P.layers ? P.layers.map((l) => ({ level: l.level, img: img(l.src), o: -1 })) : null;
    if (this.layers) for (const l of this.layers.slice(1)) l.img.style.willChange = 'opacity';   // 투명도만 바뀔 때 사진을 다시 그리지 않고 합치기만 하게
    this.photo = this.layers ? this.layers[this.layers.length - 1].img : img('.webp');
    // 불빛: 밝아질 때 더하는 따뜻한 빛, 어두워질 때 곱하는 그늘, 장작이 줄었을 때 방 전체를 낮추는 그늘
    const [gx, gy] = P.glow, R = 760 * P.w / 2560;
    const blob = (blend, bg) => el('div', `position:absolute;inset:0;pointer-events:none;mix-blend-mode:${blend};opacity:0;will-change:opacity;background:${bg}`);
    this.glowUp = blob('screen', `radial-gradient(${R}px ${R}px at ${gx}px ${gy}px, rgba(255,150,70,.30), rgba(255,120,50,0))`);
    this.glowDown = blob('multiply', `radial-gradient(${R * 1.5}px ${R * 1.5}px at ${gx}px ${gy}px, rgb(150,140,135), rgb(255,255,255))`);
    this.lowFire = blob('multiply', `radial-gradient(${R * 1.7}px ${R * 1.7}px at ${gx}px ${gy}px, rgb(110,105,100), rgb(205,200,198) 70%, rgb(235,235,235))`);
    if (this.layers) stage.append(...this.layers.map((l) => l.img)); else stage.append(this.fireCv, this.photo, this.lowFire, this.glowDown, this.glowUp);
    // 촛불: 사진에 찍힌 불꽃 둘레에 작은 빛이 일렁인다(사진 밖이거나 꺼져 있던 초는 뺀다)
    this.candles = (P.candles || []).filter((c) => c.lit && c.at[0] > 0 && c.at[0] < P.w && c.at[1] > 0 && c.at[1] < P.h).map((c, i) => {
      const d = el('div', `position:absolute;left:${c.at[0] - 60}px;top:${c.at[1] - 70}px;width:120px;height:120px;border-radius:50%;pointer-events:none;mix-blend-mode:screen;opacity:.5;background:radial-gradient(closest-side, rgba(255,190,90,.55), rgba(255,150,60,0))`);
      stage.append(d); return { d, ph: i * 1.7 + 0.4 };
    });
    // 읽는 동안 깔리는 흐린 사진(미리 흐리게 만든 작은 그림이라 흐림 계산이 없다)
    this.softImg = el('img', 'position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .5s;pointer-events:none', { src: base + '-soft.jpg', alt: '', draggable: false });
    this.softGlow = el('div', 'position:absolute;inset:0;pointer-events:none;mix-blend-mode:screen;opacity:0;background:radial-gradient(60% 70% at 70% 60%, rgba(255,140,60,.35), rgba(255,120,50,0))');
    root.append(stage, this.softImg, this.softGlow);
    document.body.prepend(root);
    this.baked = new BakedLite(stage, P);
    this.bricks = paintBricks(240, 260);
    this.FC = mk(320, 320);
    this.ready = Promise.all((this.layers ? this.layers.map((l) => l.img) : [this.photo]).map((i) => i.decode().catch(() => {})));
    this.film = P.flame ? new FlameFilm(stage, P.flame, base) : null;
    this.film?.ready.then((ok) => { if (!ok) { this.fireCv.style.mixBlendMode = 'screen'; stage.append(this.fireCv); } });   // 사진에 벽돌과 장작이 있으므로 불꽃만 그려 밝은 쪽을 더한다
    addEventListener('resize', () => this.fit()); this.fit();
  }
  loadBaked() { return this.film ? this.film.ready : this.baked.load(); }
  // 빛 층: 불 세기 e 에 가장 가까운 두 사진 사이를 투명도로 잇는다(맨 아래 사진은 늘 불투명)
  _light(e) {
    const L = this.layers;
    for (let i = 1; i < L.length; i++) { const o = Math.round(Math.min(1, Math.max(0, (e - L[i - 1].level) / (L[i].level - L[i - 1].level))) * 250) / 250; if (o !== L[i].o) { L[i].o = o; L[i].img.style.opacity = o; } }
  }
  // 화면을 덮도록 키우고 가운데에 둔다(16:9 화면이면 잘리는 곳이 없다)
  fit() {
    const W = innerWidth, H = innerHeight, s = Math.max(W / this.P.w, H / this.P.h);
    this.scale = s; this.stage.style.transform = `translate(${(W - this.P.w * s) / 2}px, ${(H - this.P.h * s) / 2}px) scale(${s})`;
    // 2D 불 캔버스는 화면에 보이는 크기만큼만 그린다
    const r = (this.fr = Math.min(1, s * devicePixelRatio)); this.fireCv.width = Math.round(this.fb.w * r); this.fireCv.height = Math.round(this.fb.h * r);
  }
  // 읽는 동안: 방을 흐린 사진으로 바꾼다. 그동안 화실 속 불은 보이지 않으므로 그리지 않고 동영상도 멈춘다
  setSoft(on) { this.soft = on; this.softImg.style.opacity = on ? 1 : 0; if (!on) this.softGlow.style.opacity = 0;   // 흐린 방용 불빛이 또렷한 방 위에 남지 않게
    this.stage.style.visibility = ''; clearTimeout(this._hide); if (on) this._hide = setTimeout(() => { if (this.soft) this.stage.style.visibility = 'hidden'; }, 600); }

  // 매 프레임(초당 30번쯤). o: { power(0~1, 장작에서 나온 불 세기), logs(타는 장작 수), flicker(켜짐), useBaked, dim(잠들기 0~1) }
  update(dt, o) {
    this.t += dt; const t = this.t, live = !this.soft;
    let f = 0.86;
    // 불꽃 크기: 장작이 없을 때의 숯불 몫(EMBER)을 뺀 나머지. 잠들기 모드에서는 함께 잦아든다
    const film = this.film, big = Math.max(0, (o.power - EMBER) / (1 - EMBER)) * (1 - 0.8 * (o.dim || 0)), src = film || this.baked;
    const vid = live && (film ? film.update(big) : o.useBaked && this.baked.update(dt, o.logs)); if (!live && src.on) src.pause(); if (!film && !o.useBaked && src.on) src.pause();
    if (vid !== this._vid) { this._vid = vid; this.fireCv.style.visibility = vid ? 'hidden' : ''; }   // 동영상이 나오는 동안 2D 불꽃 캔버스는 숨긴다(동영상보다 위에 있다)
    if (vid) f = 0.86 * Math.max(0.6, Math.min(1.25, src.level));
    else { f = flicker(t); if (live && (!film || film.failed)) this._drawFire(t, dt, film ? big : o.power, f, o.logs, !!film); }
    if (!o.flicker) f = 0.86;
    this.f = f;
    const P = o.power * (1 - 0.8 * (o.dim || 0)), k = (f - 0.86) / 0.2;
    if (live) {
      if (this.layers) this._light((film ? 0.12 * (1 - 0.8 * (o.dim || 0)) + 0.88 * big : P) * f / 0.86); else {
      this.glowUp.style.opacity = (Math.max(0, k) * P * 1.4).toFixed(3);
      this.glowDown.style.opacity = (Math.min(0.9, Math.max(0, -k) * 1.1)).toFixed(3);
      this.lowFire.style.opacity = (Math.max(0, 1 - P) * 0.85).toFixed(3); }
      for (const c of this.candles) c.d.style.opacity = (0.35 + 0.25 * Math.sin(t * 9 + c.ph) * Math.sin(t * 3.7 + c.ph * 2) * (o.flicker ? 1 : 0)).toFixed(3);
    } else this.softGlow.style.opacity = ((0.35 + 0.65 * Math.max(0, k + 0.5)) * P).toFixed(3);
    return f;
  }
  // 화실: 벽돌 안쪽, 그늘, 장작, 불꽃. 사진 좌표로 그린다(캔버스는 구멍 둘레만 덮는다)
  // only: 벽돌과 장작은 사진에 있으니 불꽃만 그린다
  _drawFire(t, dt, power, f, logs, only = false) {
    const g = this.fireCv.getContext('2d'), r = this.fr, B = this.P.hole, bed = this.P.bed;
    g.setTransform(r, 0, 0, r, -this.fb.x * r, -this.fb.y * r); g.globalCompositeOperation = 'source-over';
    if (only) g.clearRect(this.fb.x, this.fb.y, this.fb.w, this.fb.h);
    // 벽돌: 구멍 네모의 왼쪽 위·오른쪽 위·왼쪽 아래 귀퉁이에 맞춰 늘인다
    if (!only) { g.save(); g.transform((B[1][0] - B[0][0]) / 240, (B[1][1] - B[0][1]) / 240, (B[3][0] - B[0][0]) / 260, (B[3][1] - B[0][1]) / 260, B[0][0], B[0][1]); g.drawImage(this.bricks, 0, 0); g.restore(); }
    const mx = (bed[0][0] + bed[1][0]) / 2, my = (bed[0][1] + bed[1][1]) / 2, len = Math.hypot(bed[1][0] - bed[0][0], bed[1][1] - bed[0][1]), sc = len / 195, rot = Math.atan2(bed[1][1] - bed[0][1], bed[1][0] - bed[0][0]);
    if (!only) { const bg = g.createRadialGradient(mx, my - 50 * sc, 6, mx, my - 50 * sc, 200 * sc); bg.addColorStop(0, `rgba(255,206,140,${0.95 * f * power})`); bg.addColorStop(0.4, `rgba(170,78,34,${0.62 * f * power + 0.08})`); bg.addColorStop(1, 'rgba(22,9,6,1)');
    g.globalCompositeOperation = 'multiply'; g.fillStyle = bg; g.fillRect(this.fb.x, this.fb.y, this.fb.w, this.fb.h); g.globalCompositeOperation = 'source-over'; }
    radial(g, mx, my, 100 * sc, [[0, `rgba(255,150,50,${0.85 * f * power})`], [0.5, `rgba(230,70,20,${0.5 * f * power})`], [1, 'rgba(120,20,5,0)']], 1, 0.3);
    // 장작: 타는 장작 수만큼(다 타도 숯이 된 장작 하나는 남는다)
    const LOGS = [[-10, -4, 150, 24, 0], [6, -26, 132, 22, 0.05], [-4, -46, 112, 20, -0.04]].slice(0, Math.max(1, logs));
    if (!only) for (const [lx, ly, lw, lh, dr] of LOGS) {
      g.save(); g.translate(mx + lx * sc, my + ly * sc); g.rotate(rot + dr); g.scale(sc, sc);
      g.fillStyle = '#24130d'; rr(g, -lw / 2, -lh / 2, lw, lh, 8); g.fill();
      g.strokeStyle = `rgba(255,${120 + 50 * f | 0},40,${(logs ? 0.75 : 0.45) * f})`; g.lineWidth = 1.8; g.beginPath(); g.moveTo(-lw * 0.34, 3); g.lineTo(-lw * 0.1, -2); g.lineTo(lw * 0.08, 4); g.lineTo(lw * 0.3, 0); g.stroke();
      g.fillStyle = '#4a2c1a'; g.beginPath(); g.ellipse(-lw / 2 + 4, 0, 5, lh / 2, 0, 0, 7); g.fill(); g.restore();
    }
    if (power <= 0.02) return;
    // 불꽃은 따로 그린 뒤, 맨 위 장작의 기울기에 맞춰 밑동을 지우고 얹는다
    const top = LOGS[LOGS.length - 1], fx = mx + top[0] * sc, fy = my + top[1] * sc, fc = this.FC.getContext('2d');
    fc.setTransform(1, 0, 0, 1, 0, 0); fc.globalCompositeOperation = 'source-over'; fc.clearRect(0, 0, 320, 320);
    fc.save(); fc.translate(160, 262); fc.scale(0.9, 1); drawFire(fc, this.parts, 0, 0, 0.78, t, dt, power); fc.restore();
    fc.save(); fc.globalCompositeOperation = 'destination-out'; fc.translate(160, 252); fc.rotate(rot); const eg = fc.createLinearGradient(0, -12, 0, 4); eg.addColorStop(0, 'rgba(0,0,0,0)'); eg.addColorStop(1, 'rgba(0,0,0,1)'); fc.fillStyle = eg; fc.fillRect(-220, -12, 440, 16); fc.fillStyle = '#000'; fc.fillRect(-220, 4, 440, 220); fc.restore();
    g.save(); g.globalCompositeOperation = 'lighter'; g.translate(fx, fy); g.scale(sc, sc); g.drawImage(this.FC, -160, -250); g.restore();
    radial(g, fx, fy - 4 * sc, 70 * sc, [[0, `rgba(255,170,60,${0.45 * f * power})`], [1, 'rgba(255,90,20,0)']], 1, 0.4);
  }
}
