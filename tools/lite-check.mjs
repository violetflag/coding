// 2D 저사양 모드 흐름 시험과 스크린샷: 켜기 → 시작 화면 → 불 앞에 앉기 → 장작 넣기 → 견본 책 펼치기 → 넘기기(중간 장면) → 밑줄 → 설정 → 덮기.
//   npm run dev -- --port 5330   (다른 터미널)
//   node tools/lite-check.mjs [--url http://127.0.0.1:5330/] [--out shots] [--w 1600 --h 900]
// 견본 책(books/sample.epub, tools/sample-epub.mjs 로 만든다)만 쓴다. 2D 는 WebGPU 가 필요 없으므로 GPU 없는 브라우저로 돈다.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const url = opt('url', 'http://127.0.0.1:5330/'), out = opt('out', 'shots'), W = +opt('w', 1600), H = +opt('h', 900);
mkdirSync(out, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 300)); });
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
const ok = [], fail = [];
const check = (name, cond, info = '') => { (cond ? ok : fail).push(name + (info ? ` (${info})` : '')); console.log((cond ? '통과 ' : '실패 ') + name + (info ? ` · ${info}` : '')); };
const shot = (n) => page.screenshot({ path: `${out}/lite-${n}.png` });
const wait = (ms) => page.waitForTimeout(ms);

await page.goto(url + '?mode=2d&fresh&mute');
await page.waitForFunction(() => window.NANRO?.mode === '2d', null, { timeout: 30000 });
check('2D 로 켜짐', true, `${await page.evaluate(() => window.NANRO.marks.mainDone)}ms`);
// three.js 를 읽지 않았는지: 불러온 모듈 가운데 three 가 있으면 실패
const loaded = await page.evaluate(() => performance.getEntriesByType('resource').map((r) => r.name).filter((n) => /three|app3d|fireLayer|webgpu/i.test(n)));
check('three.js 와 3D 코드를 읽지 않음', loaded.length === 0, loaded.slice(0, 3).join(', '));
await page.waitForFunction(() => !document.getElementById('startActs').hidden, null, { timeout: 30000 });
await wait(600); await shot('1-start');
await page.click('#goWalk'); await wait(1200); await shot('2-seated');
check('앉아 있을 때 단추 줄이 보임', await page.evaluate(() => document.getElementById('liteBar').classList.contains('on')));
// 장작: 하나가 거의 다 탄 상태로 만들고 화실을 눌러 넣는다
await page.evaluate(() => { const h = window.NANRO.hearth; h.fuel = [0.05, 0.6, 0.6]; });
const box = await page.evaluate(() => { const N = window.NANRO, r = N.room.stage.getBoundingClientRect(), s = N.room.scale, Hh = N.room.P.hole; return { x: r.left + (Hh[0][0] + Hh[1][0]) / 2 * s, y: r.top + (Hh[0][1] + Hh[3][1]) / 2 * s, ox: r.left + (Hh[3][0] + 12) * s, oy: r.top + (Hh[2][1] - 12) * s }; });
// 비스듬한 화구의 네모 상자 안이지만 화구 밖인 곳(왼쪽 아래, 화덕 돌 위)은 눌러도 아무 일이 없다
const fuelBefore = await page.evaluate(() => window.NANRO.hearth.fuel.slice());
await page.mouse.click(box.ox, box.oy); await wait(300);
check('화실 옆 돌을 누르면 그대로임', await page.evaluate((b) => window.NANRO.hearth.fuel.every((f, i) => f <= b[i] + 0.001), fuelBefore));
await page.mouse.click(box.x, box.y); await wait(300);
check('화실을 누르면 장작이 들어감', await page.evaluate(() => window.NANRO.hearth.fuel.some((f) => f > 0.99)));
// 불이 약할 때(장작 하나)
await page.evaluate(() => { window.NANRO.hearth.fuel = [0.3, 0, 0]; }); await wait(800); await shot('3-lowfire');
await page.evaluate(() => { window.NANRO.hearth.fuel = [0.9, 0.8, 0.7]; }); await wait(800);
// 견본 책을 넣고 펼친다
await page.evaluate(async () => {
  const N = window.NANRO, R = N.reading, f = await (await fetch('/books/sample.epub')).blob();
  await R.reader.ready; const meta = await R.reader.addFile(new File([f], 'sample.epub')); R.setPicked(meta.id);
  await N.openBook();
});
await page.waitForFunction(() => window.NANRO.reader.cur && !window.NANRO.reading.opening, null, { timeout: 30000 });
await wait(900); await shot('4-reading');
check('책이 펼쳐짐', await page.evaluate(() => window.NANRO.player.state === 'reading' && window.NANRO.book.group.visible));
// 3쪽으로 가서 밑줄과 북마크
await page.evaluate(async () => { const r = window.NANRO.reader; await r.gotoPage(5); const pg = r.pages[r.cur.spread], g = pg.g0 + 60; r.addHighlight(g, g + 70, 'yellow'); r.addHighlight(g + 160, g + 215, 'pencil', '다시 읽어 볼 것'); r.toggleBookmark(); });
await wait(900); await shot('5-marks');
// 쪽 넘김 중간 장면: 넘기는 시간을 길게 하고 중간에서 사진을 찍는다
const before = await page.evaluate(() => window.NANRO.reader.cur.spread);
await page.evaluate(() => { const r = window.NANRO.reader; r.set.flip = 3; r.next(); });
await page.waitForFunction(() => window.NANRO.book.flip?.t > 0.38, null, { timeout: 10000 });
await shot('6-flip');
await page.waitForFunction(() => !window.NANRO.book.flipping, null, { timeout: 10000 });
check('넘김 뒤 다음 쪽', (await page.evaluate(() => window.NANRO.reader.cur.spread)) === before + 2);
await page.evaluate(() => { window.NANRO.reader.set.flip = 0.55; });
// 오른쪽 쪽을 눌러 넘기기
const rp = await page.evaluate(() => { const r = window.NANRO.book.pgR.getBoundingClientRect(); return { x: r.left + r.width * 0.7, y: r.top + r.height * 0.5 }; });
await page.mouse.click(rp.x, rp.y); await page.waitForFunction(() => !window.NANRO.book.flipping && !window.NANRO.reader.busy, null, { timeout: 10000 }); await wait(200);
check('쪽을 눌러 넘김', (await page.evaluate(() => window.NANRO.reader.cur.spread)) === before + 4);
// 끌어서 선택하면 밑줄 창이 뜬다
const sel = await page.evaluate(() => { const r = window.NANRO.book.pgL.getBoundingClientRect(); return { x0: r.left + r.width * 0.2, x1: r.left + r.width * 0.75, y: r.top + r.height * 0.3 }; });
await page.mouse.move(sel.x0, sel.y); await page.mouse.down(); await page.mouse.move(sel.x1, sel.y, { steps: 8 }); await page.mouse.up(); await wait(300);
check('끌어서 고르면 밑줄 창', await page.evaluate(() => window.NANRO.reading.ui.pop.classList.contains('open') && !!window.NANRO.reader.selection));
await shot('7-select');
await page.keyboard.press('Escape'); await wait(200);
// 읽기 메뉴(Tab): 책이 옆으로 비킨다
await page.keyboard.press('Tab'); await wait(700); await shot('8-menu');
check('읽기 메뉴가 열림', await page.evaluate(() => window.NANRO.reading.ui.isOpen));
await page.keyboard.press('Tab'); await wait(400);
// 한 쪽 보기
await page.evaluate(() => { const N = window.NANRO; N.reader.set.single = true; N.reading.ui.host.onView(); }); await wait(700); await shot('9-single');
await page.evaluate(() => { const N = window.NANRO; N.reader.set.single = false; N.reading.ui.host.onView(); }); await wait(300);
// 흐린 방을 끄고 읽기(또렷한 방과 움직이는 불)
await page.evaluate(() => { const N = window.NANRO; N.prefs.liteSoft = false; N.room.setSoft(false); }); await wait(900); await shot('10-reading-sharp');
await page.evaluate(() => { const N = window.NANRO; N.prefs.liteSoft = true; N.room.setSoft(true); });
// 설정창의 그래픽 탭
await page.keyboard.press('KeyX'); await wait(700);
check('책을 덮음', await page.evaluate(() => window.NANRO.player.state === 'seated'));
await page.keyboard.press('KeyO'); await wait(500); await shot('11-settings');
check('설정창에 방을 그리는 방식', await page.evaluate(() => [...document.querySelectorAll('#settings label')].some((l) => l.textContent === '방을 그리는 방식')));
await page.keyboard.press('Escape'); await wait(300);
// 조작법
await page.keyboard.press('KeyH'); await wait(400); await shot('12-help'); await page.keyboard.press('KeyH');
// 1분 동안의 CPU 시간(대략): 앉아 있을 때와 읽을 때 각각 5초 동안 메인 스레드가 일한 시간
const busy = async () => page.evaluate(() => new Promise((res) => { let n = 0, longT = 0; const ob = new PerformanceObserver((l) => { for (const e of l.getEntries()) longT += e.duration; }); try { ob.observe({ type: 'longtask', buffered: false }); } catch { /* 없음 */ } const t0 = performance.now(); let frames = 0; const f = () => { frames++; if (performance.now() - t0 < 5000) requestAnimationFrame(f); else { ob.disconnect(); res({ frames, longT: Math.round(longT) }); } }; requestAnimationFrame(f); }));
const seatedBusy = await busy();
await page.evaluate(() => window.NANRO.openBook()); await page.waitForFunction(() => window.NANRO.reader.cur && !window.NANRO.reading.opening); await wait(600);
const readBusy = await busy();
console.log('5초 동안: 앉아서', seatedBusy, '· 읽으면서', readBusy);
// 빛 층 사진과 불꽃 동영상: 다시 켜서 불꽃이 실제로 돌아가는지, 되풀이되는 자리에서 멈추거나 방 밝기가 튀지 않는지, 장작이 줄면 함께 낮아지는지 본다
const sit = async () => { await page.goto(url + '?mode=2d&fresh&mute'); await page.waitForFunction(() => window.NANRO?.mode === '2d'); const ok = await page.evaluate(() => window.NANRO.bakedReady); await page.waitForFunction(() => !document.getElementById('startActs').hidden); await page.click('#goWalk'); await wait(1500); return ok; };
check('불꽃 동영상을 읽음', await sit());
check('불꽃이 화구 속에 나옴', await page.evaluate(() => { const f = window.NANRO.room.film; return f?.on && f.v.videoWidth > 0 && f.v.readyState >= 2 && !f.v.paused; }));
await shot('13-flame');
await page.evaluate(() => { window.NANRO.hearth.fuel = [0.9, 0.9, 0.9]; const v = window.NANRO.room.film.v; v.currentTime = v.duration - 1.2; }); await page.waitForFunction(() => { const v = window.NANRO.room.film.v; return !v.seeking && v.readyState >= 3; });
const seam = await page.evaluate(async () => { const R = window.NANRO.room, v = R.film.v; let blank = 0, wraps = 0, still = 0, back = 0, last = v.currentTime, t0 = performance.now(), tl = t0; const fs = [];
  while (performance.now() - t0 < 3000) { await new Promise(requestAnimationFrame); const now = performance.now(); if (v.readyState < 2) blank++; if (v.currentTime < last - 1) { wraps++; back = now; } if (v.currentTime === last) still = Math.max(still, now - tl); else { last = v.currentTime; tl = now; } if (fs.at(-1)?.[1] !== R.f) fs.push([now, R.f]); }
  // 불꽃은 도중에도 빠르게 일렁이므로, 되감기는 앞뒤 0.12초만 본다
  let jump = back ? 0 : 1; for (let i = 1; i < fs.length; i++) if (Math.abs(fs[i][0] - back) < 120) jump = Math.max(jump, Math.abs(fs[i][1] - fs[i - 1][1]) / 0.86);
  return { blank, wraps, still: Math.round(still), jump }; });
check('불꽃이 끊기지 않고 되풀이됨', seam.wraps === 1 && seam.blank === 0 && seam.still < 250, `되감김 ${seam.wraps}번, 빈 장면 ${seam.blank}, 가장 오래 멈춘 시간 ${seam.still}ms`);
check('되풀이되는 자리에서 방 밝기가 튀지 않음', seam.jump < 0.16, `한 번에 가장 크게 바뀐 폭 ${seam.jump.toFixed(3)}`);
const bright = async (fuel) => { await page.evaluate((f) => { window.NANRO.hearth.fuel = f; }, fuel); await wait(900); return page.evaluate(() => { const R = window.NANRO.room; let e = R.layers[0].level; for (const l of R.layers.slice(1)) e += (l.level - e) * l.o; return { e, y: +(/, ([\d.]+)\)/.exec(R.film.box.style.transform)?.[1] ?? 1), on: R.film.on }; }); };
const hi = await bright([0.95, 0.95, 0.95]), lo = await bright([0.25, 0, 0]); await shot('14-onelog'); const no = await bright([0, 0, 0]); await shot('15-embers');
check('장작이 줄면 방이 어두워지고 불꽃이 낮아짐', hi.e > lo.e + 0.15 && hi.y > lo.y + 0.1, `방 ${hi.e.toFixed(2)} → ${lo.e.toFixed(2)}, 불꽃 높이 ${hi.y} → ${lo.y}`);
check('장작이 다 타면 숯불만 남음', !no.on && no.e < lo.e);
await page.evaluate(() => { window.NANRO.hearth.fuel = [0.9, 0.8, 0.7]; });
// 불꽃 동영상을 못 읽을 때: 2D 로 그린 불꽃이 대신 나와야 한다
const film = '**/lite/room-reading-fire.webm'; await page.route(film, (r) => r.abort()); const seen = errors.length;
check('불꽃 동영상이 없으면 2D 불꽃을 그림', !(await sit()) && await page.evaluate(() => { const R = window.NANRO.room, c = R.fireCv; if (!R.film.failed || !c.isConnected || c.style.visibility === 'hidden') return false; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 40) if (d[i] > 180 && d[i + 3] > 120) n++; return n > 50; }));
await shot('16-nofilm'); errors.splice(seen); await page.unroute(film);
// 3D 방을 그대로 찍은 예전 방식의 사진(빛 층과 불꽃 동영상 없음, tools/lite-photo.mjs): 저장해 둔 불 동영상이 화구 속에 제자리로 붙는지 본다
await page.route('**/lite/room-reading.json', async (r) => { const j = await (await r.fetch()).json(); delete j.layers; delete j.flame; await r.fulfill({ json: j }); });
await page.route('**/lite/room-reading.webp', async (r) => r.fulfill({ response: await r.fetch({ url: url + 'lite/room-reading-1.webp' }) }));
await page.evaluate(async () => {
  const P = window.NANRO.room.P, { FIREPLACE: FP } = await import('/src/scene/layout.js');
  const c = Object.assign(document.createElement('canvas'), { width: 320, height: 240 }), g = c.getContext('2d'), rec = new MediaRecorder(c.captureStream(30), { mimeType: 'video/webm' }), parts = [];
  rec.ondataavailable = (e) => parts.push(e.data);
  const t0 = performance.now(); rec.start();
  await new Promise((res) => { const f = () => { const t = (performance.now() - t0) / 1000; g.fillStyle = '#100604'; g.fillRect(0, 0, 320, 240); for (let i = 0; i < 6; i++) { const x = 90 + i * 28, h = 90 + 40 * Math.sin(t * 6 + i * 1.7); const gr = g.createLinearGradient(0, 230, 0, 230 - h); gr.addColorStop(0, '#ffd27a'); gr.addColorStop(1, 'rgba(255,90,20,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(x, 230 - h / 2, 18, h / 2, 0, 0, 7); g.fill(); } g.fillStyle = '#3a1d10'; g.fillRect(60, 214, 200, 18); if (t < 2.1) requestAnimationFrame(f); else res(); }; f(); });
  rec.stop(); await new Promise((r) => (rec.onstop = r));
  const blob = new Blob(parts, { type: 'video/webm' }), dir = await (await navigator.storage.getDirectory()).getDirectoryHandle('fire-bake', { create: true });
  const put = async (name, data) => { const w = await (await dir.getFileHandle(name, { create: true })).createWritable(); await w.write(data); await w.close(); };
  const x0 = FP.fire.x, y0 = FP.hearthH, y1 = FP.hearthH + FP.openH, za = FP.zc - FP.openW / 2, zb = FP.zc + FP.openW / 2;
  const clips = {}; for (let n = 0; n <= 3; n++) { await put(`reading-loop${n}.mp4`, blob); clips['loop' + n] = { dur: 2, power: 0.2 + 0.16 * n, light: { reading: Array.from({ length: 60 }, (_, i) => 1 + 0.2 * Math.sin(i / 3)) } }; }
  await put('manifest.json', JSON.stringify({ w: 320, h: 240, fps: 30, res: [1, 1, 1], seats: { reading: { label: '읽기 의자', eye: P.eye, quad: [[x0, y1, zb], [x0, y1, za], [x0, y0, za], [x0, y0, zb]] } }, clips }));
});
check('예전 방식 사진: 미리 만든 불을 읽음', await sit());
check('예전 방식 사진: 동영상이 화구 속에 나옴', await page.evaluate(() => window.NANRO.room.baked.on));
check('오류 없음', errors.length === 0, errors.slice(0, 3).join(' | '));
console.log(`\n통과 ${ok.length} · 실패 ${fail.length}`); if (fail.length) console.log('실패:', fail.join(' / '));
await browser.close();
process.exit(fail.length ? 1 : 0);
