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
const box = await page.evaluate(() => { const N = window.NANRO, r = N.room.stage.getBoundingClientRect(), s = N.room.scale, Hh = N.room.P.hole; return { x: r.left + (Hh[0][0] + Hh[1][0]) / 2 * s, y: r.top + (Hh[0][1] + Hh[3][1]) / 2 * s }; });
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
// 미리 만든 불 동영상: 견본 동영상(주황 덩어리가 일렁이는 2초짜리)을 사진과 같은 눈 자리용으로 저장해 두고 다시 켜서, 화구 속에 제자리로 붙는지 본다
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
await page.goto(url + '?mode=2d&fresh&mute'); await page.waitForFunction(() => window.NANRO?.mode === '2d');
check('미리 만든 불을 읽음', await page.evaluate(() => window.NANRO.bakedReady));
await page.waitForFunction(() => !document.getElementById('startActs').hidden); await page.click('#goWalk');
await page.waitForFunction(() => window.NANRO.room.baked.on, null, { timeout: 15000 }).catch(() => {});
await wait(1500); await shot('13-baked');
check('동영상이 화구 속에 나옴', await page.evaluate(() => window.NANRO.room.baked.on));
check('오류 없음', errors.length === 0, errors.slice(0, 3).join(' | '));
console.log(`\n통과 ${ok.length} · 실패 ${fail.length}`); if (fail.length) console.log('실패:', fail.join(' / '));
await browser.close();
process.exit(fail.length ? 1 : 0);
