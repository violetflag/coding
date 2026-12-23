// 2D 저사양 모드의 책: 펼친 두 쪽을 화면에 평평하게 놓고, 넘길 때는 종이 한 장을 책등을 축으로 접는다(CSS 회전).
// 리더(reader.js)가 쓰는 책 화면과 같은 꼴(cv, refresh, startFlip, flipping, update, setThickness, setBulk, setCover, setOpen)을 갖춰
// 3D 책(book3d.js) 대신 끼워 쓴다. 쪽 그림은 리더가 그린 캔버스를 그대로 화면에 올린다(따로 옮겨 그리지 않는다).
import { PAGE } from '../reader/typeset.js';

const SS = 1.5;   // 3D 책과 같은 배율로 그린다(글자를 또렷하게)
const CSS = `
#book2d { position: fixed; inset: 0; z-index: 2; pointer-events: none; display: none; }
#book2d.on { display: block; }
#book2d .bk { position: absolute; left: 50%; top: 50%; pointer-events: auto; transition: transform .45s cubic-bezier(.3,.7,.3,1), opacity .35s; will-change: transform; }
#book2d .bk.hide { opacity: 0; transform: translate(-50%, -38%) scale(.9) !important; }
#book2d .cover { position: absolute; border-radius: 10px; background: var(--cover, #5b2a22); box-shadow: 0 22px 50px rgba(0,0,0,.65), inset 0 0 0 2px rgba(255,210,150,.12); }
#book2d .stack { position: absolute; top: 3px; bottom: 3px; background: repeating-linear-gradient(90deg, #d9ccb1 0 1px, #b9aa8c 1px 2px); }
#book2d .stack.l { border-radius: 3px 0 0 3px; } #book2d .stack.r { border-radius: 0 3px 3px 0; }
#book2d .pg { position: absolute; top: 0; overflow: hidden; background: #efe6d2; }
#book2d .pg canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
#book2d .pg.l { box-shadow: inset -18px 0 22px -14px rgba(60,30,10,.35); } #book2d .pg.r { box-shadow: inset 18px 0 22px -14px rgba(60,30,10,.35); }
#book2d .gut { position: absolute; top: 0; bottom: 0; width: 40px; margin-left: -20px; pointer-events: none; background: linear-gradient(90deg, rgba(0,0,0,0), rgba(40,20,8,.22) 45%, rgba(40,20,8,.3) 50%, rgba(40,20,8,.22) 55%, rgba(0,0,0,0)); }
#book2d .light { position: absolute; pointer-events: none; mix-blend-mode: multiply; }
#book2d .warm { position: absolute; pointer-events: none; mix-blend-mode: screen; opacity: 0; will-change: opacity; }
#book2d .leaf { position: absolute; top: 0; transform-origin: 0 50%; transform-style: preserve-3d; display: none; }
#book2d .leaf.on { display: block; }
#book2d .leaf .face { position: absolute; inset: 0; backface-visibility: hidden; -webkit-backface-visibility: hidden; overflow: hidden; background: #efe6d2; }
#book2d .leaf .face canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
#book2d .leaf .back { transform: rotateY(180deg); }
#book2d .leaf .tint { position: absolute; inset: 0; pointer-events: none; mix-blend-mode: multiply; }
#book2d .leaf .shade { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(90deg, rgba(40,20,8,.35), rgba(40,20,8,0) 40%); opacity: 0; }
`;

export class Book2D {
  constructor() {
    const st = document.createElement('style'); st.textContent = CSS; document.head.append(st);
    this.cv = {}; this.flip = null; this.progress = 0; this.pages = 400; this.single = null; this.shift = 0; this.zoom = 1; this.light = { mul: 'rgb(255,255,255)', warm: 0 };
    for (const k of ['L', 'R', 'F', 'B']) { const c = (this.cv[k] = document.createElement('canvas')); c.width = PAGE.w * SS; c.height = PAGE.h * SS; }
    const E = (cls, ...kids) => { const d = document.createElement('div'); d.className = cls; d.append(...kids); return d; };
    this.pgL = E('pg l', this.cv.L); this.pgR = E('pg r', this.cv.R);
    this.tintF = E('tint'); this.tintB = E('tint');
    this.front = E('face front', this.cv.F, this.tintF); this.back = E('face back', this.cv.B, this.tintB); this.leafShade = E('shade');
    this.leaf = E('leaf', this.front, this.back); this.front.append(this.leafShade);
    this.cover = E('cover'); this.stL = E('stack l'); this.stR = E('stack r'); this.gut = E('gut');
    this.lightEl = E('light'); this.warmEl = E('warm');
    this.bk = E('bk hide', this.cover, this.stL, this.stR, this.pgL, this.pgR, this.gut, this.leaf, this.lightEl, this.warmEl);
    this.root = E('', this.bk); this.root.id = 'book2d';
    document.body.append(this.root);
    this.group = { root: this.root, bk: this.bk, get visible() { return this.root.classList.contains('on'); }, set visible(v) { this.root.classList.toggle('on', !!v); } };
    addEventListener('resize', () => this.layout());
    this.layout();
  }
  // ---- 리더가 부르는 것
  refresh() { /* 캔버스를 그대로 화면에 올려 두었으므로 할 일이 없다 */ }
  get flipping() { return !!this.flip; }
  // dir +1: 오른쪽 장이 왼쪽으로 넘어간다(앞면 F = 넘기기 전 오른쪽 쪽, 뒷면 B = 넘긴 뒤 왼쪽 쪽). -1: 반대
  startFlip(dir, dur, onDone) {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.flip = { dir, t: 0, dur: reduce ? 0.01 : Math.max(0.18, dur * 1.25), onDone };
    this.leaf.classList.add('on'); this._bend(0);
  }
  update(dt) {
    const f = this.flip; if (!f) return;
    f.t = Math.min(1, f.t + dt / f.dur); this._bend(f.t);
    if (f.t >= 1) { this.flip = null; this.leaf.classList.remove('on'); f.onDone?.(); }
  }
  _bend(t) {
    const e = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2, a = this.flip.dir > 0 ? -180 * e : -180 * (1 - e);
    this.leaf.style.transform = `perspective(${this.ph * 4}px) rotateY(${a}deg)`;
    this.leafShade.style.opacity = (Math.sin(Math.PI * e) * 0.9).toFixed(3);
  }
  setThickness(p) { this.progress = Math.max(0, Math.min(1, p || 0)); this.layout(); }
  setBulk(pages) { this.pages = pages > 0 ? pages : 400; this.layout(); }
  setCover(color) { this.bk.style.setProperty('--cover', coverColor(color)); }
  setOpen() { /* 2D 책은 늘 평평하게 펼쳐져 있다 */ }
  // 화면의 점(client px)이 어느 쪽의 어디인지 → { side, x, y } (쪽 그림 px). 쪽 밖이면 null
  pickClient(cx, cy) {
    for (const [side, el] of [['L', this.pgL], ['R', this.pgR]]) {
      if (el.style.display === 'none') continue;
      const r = el.getBoundingClientRect(); if (cx < r.left || cx > r.right || cy < r.top || cy > r.bottom) continue;
      return { side, x: (cx - r.left) / r.width * PAGE.w, y: (cy - r.top) / r.height * PAGE.h };
    }
    return null;
  }
  // ---- 화면 배치. single: null(두 쪽) | 'L' | 'R'(한 쪽 보기), zoom: 확대, shift: 옆 메뉴가 열렸을 때 왼쪽으로 비키는 px
  setView({ single = this.single, zoom = this.zoom, shift = this.shift } = {}) { this.single = single; this.zoom = zoom; this.shift = shift; this.layout(); }
  setShown(on) { this.bk.classList.toggle('hide', !on); }
  layout() {
    const W = innerWidth - this.shift, H = innerHeight, one = !!this.single;
    // 쪽 높이: 화면 높이의 86%, 두 쪽이 화면 너비의 76%를 넘지 않게. 한 쪽 보기는 조금 더 크게
    let ph = Math.min(H * 0.86, (W * (one ? 0.5 : 0.76)) / (one ? 1 : 2) * (PAGE.h / PAGE.w)) * this.zoom; ph = Math.min(ph, H * 0.97);
    const pw = ph * PAGE.w / PAGE.h; this.ph = ph;
    const thick = Math.min(18, Math.max(4, this.pages * 0.012)) * (ph / 900), sl = 2 + thick * this.progress, sr = 2 + thick * (1 - this.progress);
    const bw = one ? pw : pw * 2, padX = 14 * ph / 900;
    this.bk.style.width = bw + 'px'; this.bk.style.height = ph + 'px';
    // 한 쪽 보기: 보이는 쪽만 가운데에 오게 책 전체를 옆으로 민다
    const dx = 0;   // 상자 너비가 보이는 쪽들만큼이므로 가운데 맞춤은 translate(-50%)로 충분하다
    this.bk.style.transform = `translate(calc(-50% + ${dx - this.shift / 2}px), calc(-50% + ${H * 0.01}px))`;
    const L = one && this.single === 'R' ? -pw : 0;   // 오른쪽 한 쪽 보기면 왼쪽 쪽은 상자 밖(숨김)
    Object.assign(this.pgL.style, { left: L + 'px', width: pw + 'px', height: ph + 'px', display: one && this.single === 'R' ? 'none' : '' });
    Object.assign(this.pgR.style, { left: (one ? (this.single === 'R' ? 0 : pw) : pw) + 'px', width: pw + 'px', height: ph + 'px', display: one && this.single === 'L' ? 'none' : '' });
    const spine = one ? (this.single === 'R' ? 0 : pw) : pw;
    Object.assign(this.leaf.style, { left: spine + 'px', width: pw + 'px', height: ph + 'px' });
    this.gut.style.left = spine + 'px'; this.gut.style.display = one ? 'none' : '';
    const x0 = one ? (this.single === 'R' ? 0 : 0) : 0;
    Object.assign(this.stL.style, { left: x0 - sl + 'px', width: sl + 'px', display: one && this.single === 'R' ? 'none' : '' });
    Object.assign(this.stR.style, { left: (one ? pw : bw) + 'px', width: sr + 'px', display: one && this.single === 'L' ? 'none' : '' });
    if (one && this.single === 'L') this.stR.style.display = 'none';
    Object.assign(this.cover.style, { left: -sl - padX + 'px', top: -padX * 0.8 + 'px', width: bw + sl + sr + padX * 2 + 'px', height: ph + padX * 1.8 + 'px' });
    for (const e of [this.lightEl, this.warmEl]) Object.assign(e.style, { left: (one && this.single === 'R' ? 0 : 0) + 'px', top: 0, width: bw + 'px', height: ph + 'px' });
    this.lightEl.style.background = `radial-gradient(130% 100% at 100% 80%, ${this.light.mul}, rgb(205,175,150))`;
  }
  // 종이 위의 빛: mul = 종이에 곱할 빛의 색(불빛이 셀수록 밝고 따뜻하게), warm = 불빛이 일렁일 때 더하는 밝음(0~1). steady 면 고르게
  setLight(mul, warm, steady) {
    if (steady) { this.lightEl.style.display = 'none'; this.warmEl.style.opacity = 0; this.tintF.style.display = this.tintB.style.display = 'none'; return; }
    this.lightEl.style.display = ''; this.tintF.style.display = this.tintB.style.display = '';
    if (mul !== this.light.mul) {
      this.light.mul = mul; this.lightEl.style.background = `radial-gradient(130% 100% at 100% 80%, ${mul}, rgb(205,175,150))`;
      // 넘어가는 장: 바깥 빛 층이 먹지 않으므로 면마다 같은 빛을 고르게 입힌다
      for (const t of [this.tintF, this.tintB]) t.style.background = `linear-gradient(90deg, rgb(220,195,170), ${mul})`;
    }
    this.warmEl.style.background = 'radial-gradient(70% 80% at 104% 86%, rgba(255,150,60,.45), rgba(255,150,60,0) 70%)';
    this.warmEl.style.opacity = warm.toFixed(3);
  }
}

// 표지 색: 서재가 정한 색(16진수나 hsl 글자)을 조금 차분하게
function coverColor(c) {
  if (typeof c === 'number') return '#' + c.toString(16).padStart(6, '0');
  if (typeof c === 'string' && /^(#|hsl|rgb)/i.test(c)) return c;
  return '#5b2a22';
}
