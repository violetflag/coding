// 난롯가의 컨셉 기능 (기획서 9.6): 책장에 꽂히는 내 책, 장작 타이머, 줄어드는 촛불, 식어 가는 차,
// 잠들기 모드, 인용구 카드, 앉아 있던 자리 기억. (책의 나이는 reader, 날씨 선택은 environment, 낭독은 reader가 맡는다)
import * as THREE from 'three/webgpu';
import * as store from './reader/store.js';
import { makeQuoteCard } from './quoteCard.js';
import { drawCover } from './reader/page.js';
import { FIREPLACE as FP } from './scene/layout.js';
import { LibraryShelf, demoLibrary } from './scene/bookshelf.js';
import { bookDims, bookMaterials, newBuf, writeBook, toGeometry, bookColor } from './scene/books.js';

const CANDLE_HOURS = 4, TEA_MINUTES = 18, SESSION = 'nanro.session', CANDLES = 'nanro.candles';
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* 무시 */ } };

export function setupCozy({ scene, camera, ctx, player, fire, reading, prefs, toast, sfx, mixer, music, setLamp, env }) {
  const api = {}, reader = reading.reader;

  // ================= 1. 서재 책장 = 내 라이브러리 =================
  const shelf = new LibraryShelf(ctx, scene);
  // 개발용(주소에 shelfdemo=권수): 가짜 책으로 책장을 채워 본다. 저장하지 않고 화면에만 꽂는다
  const DEMO = new URLSearchParams(location.search).has('shelfdemo') ? demoLibrary(+new URLSearchParams(location.search).get('shelfdemo') || 120) : null;
  function rebuildShelf(library) {
    shelf.rebuild(DEMO ? [...library, ...DEMO] : library);
    markPicked(reading.picked());
  }
  // 고른 책은 살짝 튀어나와 있다
  function markPicked(id) { shelf.setPicked(id); updateHeld(); }
  // 들고 다니는 책: 꺼낸 책이 화면 오른쪽 아래에 보인다 (책장 책과 같은 모양, 앞표지에 표지 그림)
  scene.add(camera);
  const heldCv = document.createElement('canvas'); heldCv.width = 256; heldCv.height = 384; const heldTex = new THREE.CanvasTexture(heldCv); heldTex.colorSpace = THREE.SRGBColorSpace;
  const heldCover = new THREE.MeshStandardMaterial({ map: heldTex, roughness: 0.7 }), bm0 = bookMaterials();
  const held = new THREE.Mesh(new THREE.BufferGeometry(), [bm0.cloth, bm0.paper, heldCover]);
  held.position.set(0.2, -0.2, -0.42); held.rotation.set(-0.5, -0.45, 0.12); held.visible = false; camera.add(held);
  const heldLight = new THREE.PointLight(0xffc890, 0.12, 0.8, 2); heldLight.position.set(0.1, -0.05, -0.2); camera.add(heldLight);
  let heldId = null;
  async function updateHeld() {
    const id = reading.picked(), b = reader.library.find((x) => x.id === id);
    if (!b) { heldId = null; return; }
    if (heldId === id) return; heldId = id;
    // 손에 든 크기(키 21cm)에 맞추되 두께는 그 책의 두께 그대로
    const d = bookDims(b), k = 0.21 / d.H; d.H *= k; d.Dp *= k;
    const B = { cloth: newBuf(), paper: newBuf(), cover: newBuf() }, R = new THREE.Matrix4();
    writeBook(B, d, new THREE.Matrix4().makeRotationY(Math.PI).multiply(R.makeTranslation((d.Dp - d.bulge) / 2, -d.H / 2, 0)), bookColor(b.color));
    held.geometry.dispose(); held.geometry = toGeometry([B.cloth, B.paper, B.cover]);
    let bm = null; if (b.cover) { try { bm = await createImageBitmap(await (await fetch(b.cover)).blob()); } catch { /* 표지 없음 */ } }
    drawCover(heldCv, b, b.color, bm); heldTex.needsUpdate = true;
  }
  reading.onLibrary = rebuildShelf; reading.onPicked = (id) => { markPicked(id); if (id) sfx('book'); };
  reader.ready.then(() => rebuildShelf(reader.library));

  // ================= 2. 장작 타이머 =================
  // 화실의 장작 세 개는 타는 만큼 줄어들고(fuel 1 → 0), 불 세기는 남은 장작에서 나온다. 더미에서 하나씩 꺼내 넣고, 더미가 비면 밖에서 해 와 채운다.
  const HEARTH = 'nanro.hearth', PILE_MAX = ctx.woodPile.userData.max;
  const hs = load(HEARTH, {});
  const hearth = (api.hearth = { log: null, sleepT: null, dim: 0, fuel: Array.isArray(hs.fuel) && hs.fuel.length === 3 ? hs.fuel : [0.85, 0.65, 0.45], pile: hs.pile ?? PILE_MAX, power: 0.62, out: false });
  const setFire = (v) => { if (fire) fire.target = v; api.firePower = v; };
  api.firePower = 0.62;
  const fuelPower = () => hearth.fuel.reduce((p, f) => p + 0.16 * Math.min(1, Math.max(0, f) / 0.3), 0.2);
  const syncWood = () => { ctx.woodPile.userData.setCount(hearth.pile); fire?.setFuel(hearth.fuel); save(HEARTH, { fuel: hearth.fuel.map((f) => +f.toFixed(4)), pile: hearth.pile }); };
  syncWood();
  hearth.refill = () => {
    if (hearth.pile >= PILE_MAX) toast('벽난로 옆 장작 더미가 가득합니다');
    else { hearth.pile = PILE_MAX; sfx('log'); toast('밖에서 장작을 해 와 더미를 채웠습니다'); }
    syncWood();
  };
  hearth.reset = () => { hearth.fuel = [0.85, 0.65, 0.45]; hearth.pile = PILE_MAX; hearth.out = false; syncWood(); };
  hearth.startLog = () => {
    if (hearth.pile <= 0) { hearth.refill(); return false; }
    let i = 0; for (let j = 1; j < 3; j++) if (hearth.fuel[j] < hearth.fuel[i]) i = j;
    if (hearth.fuel[i] > 0.55) { toast('화실이 가득 찼습니다. 장작이 좀 더 탄 뒤에 넣어 주세요'); return false; }
    hearth.fuel[i] = 1; hearth.pile--; hearth.out = false; syncWood();
    fire?.addLog(); sfx('log'); hearth.log = { total: prefs.logMinutes * 60, left: prefs.logMinutes * 60, warned: false };
    store.addStat({ logs: 1 }).then((d) => toast(`장작을 넣었습니다 · 더미에 ${hearth.pile}개 남음 · 오늘 장작 ${d.logs}개`)).catch(() => toast('장작을 넣었습니다'));
    return true;
  };
  hearth.stopLog = () => { hearth.log = null; toast('장작 알림을 껐습니다'); };
  hearth.status = () => {
    const f = (s) => `${Math.floor(s / 60)}분 ${String(Math.floor(s % 60)).padStart(2, '0')}초`;
    const left = Math.max(...hearth.fuel) * prefs.logMinutes * 60;
    return (left > 0 ? `장작이 타는 중: 마지막 장작이 ${f(left)} 뒤에 다 탑니다` : '장작이 다 탔습니다') + ` · 더미 ${hearth.pile}개` + (hearth.sleepT != null ? ` · 잠들기까지 ${f(hearth.sleepT.left)}` : '');
  };
  // ================= 5. 잠들기 모드 =================
  const veil = document.createElement('div'); veil.style.cssText = 'position:fixed;inset:0;z-index:2;background:#000;opacity:0;pointer-events:none;transition:opacity 1s'; document.body.appendChild(veil);
  hearth.sleep = (minutes) => {
    if (!minutes) { if (hearth.sleepT == null) return; hearth.sleepT = null; hearth.dim = 0; veil.style.opacity = 0; mixer.setScale(1, 1.5); music.fade = 1; music.applyVolume(); toast('잠들기 모드를 껐습니다'); return; }
    hearth.sleepT = { total: minutes * 60, left: minutes * 60 }; toast(`잠들기 모드: ${minutes}분에 걸쳐 불과 소리가 잦아듭니다`);
  };

  // ================= 3. 촛불의 흐름 =================
  const cs = load(CANDLES, {});
  ctx.candles.forEach((c, i) => { const s = cs[i]; if (s) c.userData.set(s.frac, false); });
  let candleSave = 0;
  api.toggleCandle = (c) => {
    const st = c.userData.state;
    if (st.frac <= 0.07) { c.userData.set(1, false); toast('새 초로 바꿨습니다'); sfx('click'); }
    else { c.userData.set(st.frac, !st.lit); sfx(st.lit ? 'match' : 'blow'); }
    saveCandles();
  };
  const saveCandles = () => save(CANDLES, Object.fromEntries(ctx.candles.map((c, i) => [i, { frac: +c.userData.state.frac.toFixed(4) }])));
  const candleLabel = (c) => { const st = c.userData.state; return st.frac <= 0.07 ? '새 초로 바꾸기' : st.lit ? `촛불 끄기 (남은 초 ${Math.round(st.frac * 100)}%)` : '촛불 켜기'; };

  // ================= 4. 식어 가는 차 한 잔 =================
  const tea = (api.tea = { temp: 1, level: 1 }); Object.assign(tea, load('nanro.tea', {}));
  const steamTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.5)'); g.addColorStop(0.5, 'rgba(255,255,255,.18)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const mkSteam = (n, base, spread) => { const arr = []; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: steamTex, transparent: true, depthWrite: false, opacity: 0, color: 0xfff0dc })); m.userData = { ph: i / n, sx: (i * 0.618) % 1 }; scene.add(m); arr.push(m); } return { arr, base, spread }; };
  const steam = mkSteam(6, new THREE.Vector3(), 0.02); const mugBase = () => { ctx.mug.getWorldPosition(steam.base); steam.base.y += 0.085; }; mugBase();
  const kp = ctx.kettle.position, sp = ctx.kettle.userData.spout.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), ctx.kettle.rotation.y), kSteam = mkSteam(5, new THREE.Vector3(kp.x + sp.x, kp.y + sp.y, kp.z + sp.z), 0.03);
  const animSteam = (S, t, amount, rise) => { for (const m of S.arr) { const u = (t * 0.22 + m.userData.ph) % 1; m.position.set(S.base.x + Math.sin(t * 0.9 + m.userData.sx * 9) * S.spread * (0.4 + u), S.base.y + u * rise, S.base.z + Math.cos(t * 0.7 + m.userData.sx * 7) * S.spread * (0.4 + u)); const s = 0.03 + u * 0.07; m.scale.set(s, s * 1.4, 1); m.quaternion.copy(camera.quaternion); m.material.opacity = amount * Math.sin(Math.PI * u) * 0.55; m.visible = amount > 0.01; } };
  api.sip = () => {
    if (tea.level <= 0.05) return toast('잔이 비었습니다. 벽난로 옆 주전자에서 채우세요');
    tea.level = Math.max(0, tea.level - 0.2); sfx('sip'); ctx.mug.userData.tea.position.y = 0.02 + 0.058 * tea.level; ctx.mug.userData.tea.visible = tea.level > 0.05;
    toast(tea.temp > 0.55 ? '따뜻한 차를 한 모금 마셨습니다' : tea.temp > 0.2 ? '미지근한 차를 마셨습니다' : '식은 차를 마셨습니다'); save('nanro.tea', tea);
  };
  api.refill = () => { tea.temp = 1; tea.level = 1; ctx.mug.userData.tea.position.y = 0.078; ctx.mug.userData.tea.visible = true; sfx('pour'); setTimeout(() => sfx('clink'), 1500); toast('뜨거운 차를 잔에 채웠습니다'); save('nanro.tea', tea); };
  ctx.mug.userData.tea.position.y = 0.02 + 0.058 * tea.level; ctx.mug.userData.tea.visible = tea.level > 0.05;

  // 상호작용 이름을 상태에 맞게 바꾼다
  const refreshLabels = () => {
    for (const it of ctx.interact) {
      if (it.candle) it.label = candleLabel(it.candle);
      else if (it.id === 'mug') it.label = tea.level <= 0.05 ? '빈 잔' : `차 마시기 (${tea.temp > 0.55 ? '따뜻함' : tea.temp > 0.2 ? '미지근함' : '식음'})`;
      else if (it.id === 'kettle') it.label = '차 채우기';
      else if (it.id === 'woodpile') it.label = hearth.pile > 0 ? `장작 넣기 (${hearth.pile}개 남음)` : '장작 채우기 (더미가 비었음)';
    }
  };

  // ================= 7. 인용구 카드 =================
  // 지금 화면을 찍어 흐리게 깔고, 그 위에 종이 카드로 문장을 얹어 PNG로 저장한다.
  api.quoteCard = (text, meta) => { if (!text) return; ctx.captureNext = (shot) => makeQuoteCard(shot, text, meta, toast, (cv) => { api.lastQuote = cv; }); };

  // ================= 9. 서재가 기억하는 자리 =================
  let lastSession = '';
  api.saveSession = () => { const s = JSON.stringify({ chair: player.chair?.id || null, state: player.state === 'reading' ? 'reading' : player.chair ? 'seated' : 'walk', x: +player.pos.x.toFixed(2), z: +player.pos.z.toFixed(2), yaw: +player.yaw.toFixed(2) }); if (s !== lastSession) { lastSession = s; save(SESSION, JSON.parse(s)); } };
  api.session = load(SESSION, null);

  // ================= 매 프레임 =================
  let labelT = 0, t = 0, woodT = 0, saveN = 0;
  api.update = (dt) => {
    t += dt;
    // 장작: 타는 만큼 줄어든다. 불 세기는 남은 장작에서 나온다.
    const rate = dt / (prefs.logMinutes * 60); let any = false;
    for (let i = 0; i < 3; i++) if (hearth.fuel[i] > 0) { hearth.fuel[i] = Math.max(0, hearth.fuel[i] - rate); any = true; }
    hearth.power = fuelPower(); if (hearth.sleepT == null) setFire(hearth.power);
    if ((woodT -= dt) <= 0) { woodT = 2; fire?.setFuel(hearth.fuel); if ((saveN = (saveN + 1) % 15) === 0) syncWood(); }
    if (!any && !hearth.out) { hearth.out = true; sfx('chime'); toast('장작이 다 타고 숯불만 남았습니다. 장작을 넣어 주세요'); syncWood(); }
    const L = hearth.log;
    if (L) { L.left -= dt; if (L.left <= 0) { hearth.log = null; if (any) { sfx('chime'); store.getStats().then((s) => toast(`장작 하나가 다 탔습니다. 잠시 쉬어 가세요 · 오늘 장작 ${s[store.today()]?.logs || 0}개`)); } } }
    // 잠들기
    const S = hearth.sleepT;
    if (S) {
      S.left -= dt; const k = 1 - Math.max(0, S.left) / S.total, e = k * k * (3 - 2 * k);
      hearth.dim = e; setFire(Math.max(0.1, hearth.power * (1 - e) + 0.1 * e)); veil.style.opacity = (e * 0.88).toFixed(3);
      mixer.setScale(1 - 0.9 * e, 2); music.fade = 1 - e; music.applyVolume();
      if (k > 0.5 && !S.lampOff) { S.lampOff = true; setLamp(false); }
      if (S.left <= 0) { hearth.sleepT = { total: 1, left: 0, lampOff: true, done: true }; if (!S.done) { reader.stopTts(); for (const c of ctx.candles) c.userData.set(c.userData.state.frac, false); } }
    }
    // 촛불: 켜져 있는 동안 실제 시간만큼 짧아진다
    for (const c of ctx.candles) { const st = c.userData.state; if (st.lit) { const f = st.frac - dt / (CANDLE_HOURS * 3600); c.userData.set(f, f > 0.07); if (f <= 0.07) toast('초가 다 탔습니다'); } c.userData.flicker(t, prefs.flicker ? 1 : 0); }
    candleSave += dt; if (candleSave > 20) { candleSave = 0; saveCandles(); save('nanro.tea', tea); api.saveSession(); }
    // 차: 식어 가며 김이 줄어든다
    tea.temp = Math.max(0, tea.temp - dt / (TEA_MINUTES * 60));
    animSteam(steam, t, tea.level > 0.05 ? Math.max(0, tea.temp - 0.15) / 0.85 : 0, 0.16);
    const boil = Math.max(0, Math.min(1, ((fire ? fire.power : api.firePower) - 0.3) / 0.3)); api.kettleBoil = boil; animSteam(kSteam, t * 1.3, boil * 0.8, 0.22);
    // 들고 있는 책
    held.visible = !!heldId && player.state !== 'reading' && !!reader.library.find((b) => b.id === heldId);
    heldLight.visible = held.visible;   // 든 책을 비추는 작은 빛은 책을 들고 있을 때만: 읽는 동안에도 켜져 있어 펼친 책의 오른쪽 아래(두꺼운 쪽)를 따로 밝혔다
    held.position.y = -0.2 + (player.state === 'walk' ? Math.sin(player.bob) * 0.004 : 0);
    labelT -= dt; if (labelT <= 0) { labelT = 0.5; refreshLabels(); mugBase(); }
  };
  refreshLabels();
  return api;
}
