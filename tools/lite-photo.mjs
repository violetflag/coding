// 저사양 2D 모드용 방 사진을 찍는다: 의자에 앉은 눈 자리에서 불꽃만 뺀 방(불빛은 그대로)과, 사진 위에 2D로 얹을 자리의 좌표.
//   npm run dev -- --port 5330   (다른 터미널)
//   node tools/lite-photo.mjs [--url http://127.0.0.1:5330/] [--w 2560 --h 1440] [--chair reading] [--time 21]
//   node tools/lite-photo.mjs --cut-only      (이미 찍은 png 로 아래 두 그림만 다시 만든다)
// → public/lite/room-<의자>.png(원본), room-<의자>.webp(화구 구멍을 투명하게 뚫은 사진), room-<의자>-soft.jpg(읽는 동안 깔리는 흐린 사진), room-<의자>.json
// json: 사진 크기, 찍은 시점의 투영 행렬(방 좌표 → 사진 픽셀), 화구 입구 네 귀퉁이, 불 중심, 장작 받침 줄, 촛불 자리.
// 미리 만든 불 동영상(src/fire/bake.js)의 네모도 같은 행렬로 사진 위에 놓을 수 있다(같은 눈 자리에서 만든 동영상일 때).
// 서버(GPU 없음)에서는 소프트웨어 렌더러라 몇 분 걸린다. 주인님 PC에서 찍으면 더 고운 사진이 나온다.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const url = opt('url', 'http://127.0.0.1:5330/'), W = +opt('w', 2560), H = +opt('h', 1440), chair = opt('chair', 'reading'), time = opt('time', '21');
const frames = +opt('frames', 120), cutOnly = args.includes('--cut-only');

// 찍은 사진을 2D 모드에서 쓸 모양으로: 화구 구멍(새까만 곳)을 투명하게 뚫어 그 아래 불(동영상이나 2D 불꽃)이 보이게 하고,
// 앞에 놓인 장작 더미와 화로 턱은 사진에 그대로 남겨 불을 가리게 한다. 그리고 읽는 동안 책 뒤에 깔 흐린 사진을 따로 만든다.
async function cut(page, pngB64, json) {
  const r = await page.evaluate(async ({ src, hole }) => {
    const img = new Image(); img.src = src; await img.decode();
    const W = img.width, H = img.height, c = Object.assign(document.createElement('canvas'), { width: W, height: H }), g = c.getContext('2d');
    g.drawImage(img, 0, 0);
    // 구멍 네모를 무게중심에서 6px 넓힌 다각형 안의, 거의 검은 픽셀만 뚫는다(그늘진 벽은 다각형 밖이라 남는다)
    const cx = hole.reduce((a, p) => a + p[0], 0) / 4, cy = hole.reduce((a, p) => a + p[1], 0) / 4;
    const P = hole.map(([x, y]) => { const d = Math.hypot(x - cx, y - cy) || 1; return [x + (x - cx) / d * 6, y + (y - cy) / d * 6]; });
    const inside = (x, y) => { let o = false; for (let i = 0, j = 3; i < 4; j = i++) { const [xi, yi] = P[i], [xj, yj] = P[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) o = !o; } return o; };
    const x0 = Math.floor(Math.min(...P.map((p) => p[0]))), x1 = Math.ceil(Math.max(...P.map((p) => p[0]))), y0 = Math.floor(Math.min(...P.map((p) => p[1]))), y1 = Math.ceil(Math.max(...P.map((p) => p[1])));
    const id = g.getImageData(x0, y0, x1 - x0, y1 - y0), d = id.data; let n = 0;
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
      const i = ((y - y0) * (x1 - x0) + (x - x0)) * 4, m = Math.max(d[i], d[i + 1], d[i + 2]);
      if (m <= 6 && inside(x + 0.5, y + 0.5)) { d[i + 3] = m <= 2 ? 0 : 96; n++; }
    }
    g.putImageData(id, x0, y0);
    const webp = c.toDataURL('image/webp', 0.9);
    // 흐린 사진: 4분의 1 크기로 줄여 흐리게(크게 늘려 보여도 흐린 그림이라 티가 나지 않는다). 구멍 자리는 불빛 색으로 채운다
    const s = Object.assign(document.createElement('canvas'), { width: W / 4, height: H / 4 }), sg = s.getContext('2d');
    sg.fillStyle = '#7a3412'; sg.fillRect(0, 0, s.width, s.height);
    sg.filter = 'blur(5px) brightness(.62) saturate(.9)'; sg.drawImage(c, -8, -8, s.width + 16, s.height + 16);
    return { webp, soft: s.toDataURL('image/jpeg', 0.82), n };
  }, { src: 'data:image/png;base64,' + pngB64, hole: json.hole });
  writeFileSync(`public/lite/room-${chair}.webp`, Buffer.from(r.webp.split(',')[1], 'base64'));
  writeFileSync(`public/lite/room-${chair}-soft.jpg`, Buffer.from(r.soft.split(',')[1], 'base64'));
  console.log(`구멍 픽셀 ${r.n}개를 뚫음 → public/lite/room-${chair}.webp, room-${chair}-soft.jpg`);
}

const browser = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--enable-features=Vulkan', '--use-angle=swiftshader', '--use-webgpu-adapter=swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
if (cutOnly) {
  await page.goto(url + 'favicon.ico').catch(() => {});
  await cut(page, readFileSync(`public/lite/room-${chair}.png`).toString('base64'), JSON.parse(readFileSync(`public/lite/room-${chair}.json`, 'utf8')));
  await browser.close(); process.exit(0);
}
page.on('console', (m) => { if (m.type() === 'error') console.log('[error]', m.text().slice(0, 300)); });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`${url}?headless&fixed&nofire&fresh&mode=3d&time=${time}&weather=clear`);
await page.waitForFunction(() => window.NANRO?.ready, null, { timeout: 180000 });
await page.evaluate(() => { document.getElementById('start').style.display = 'none'; return window.NANRO.texturesReady; });
await page.evaluate((chair) => {
  const N = window.NANRO, p = N.player; p.sway = false;
  // ?nofire 에서는 화구에 대신 넣는 '불 없는 상자'가 보이므로, 화구 구멍을 비워 사진에 불 자리를 남긴다
  N.ctx.fireHole.visible = true; N.ctx.fireboxFallback.visible = false;
  p.seatNow(N.ctx.interact.find((i) => i.id === 'chair:' + chair).chair);
}, chair);
await page.waitForFunction((n) => (window.__nanroFrames | 0) >= n, frames, { timeout: 900000, polling: 500 });
// 촬영과 같은 화면비로 카메라를 맞춘 뒤 찍고, 같은 카메라로 좌표를 계산한다
const out = await page.evaluate(async ({ W, H }) => {
  const N = window.NANRO, cam = N.camera; cam.aspect = W / H; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
  const img = await N.capture(W, H);
  const T = await import('/src/scene/layout.js'), FP = T.FIREPLACE;
  const m = cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse);
  const px = (x, y, z) => { const v = { x, y, z }, e = m.elements, w = e[3] * x + e[7] * y + e[11] * z + e[15]; return [+(((e[0] * x + e[4] * y + e[8] * z + e[12]) / w + 1) / 2 * W).toFixed(1), +((1 - (e[1] * x + e[5] * y + e[9] * z + e[13]) / w) / 2 * H).toFixed(1)]; };
  // 화구 입구: 굴뚝 벽 앞면(faceX)에서 너비 openW, 높이 openH 의 네모. 귀퉁이 순서는 왼쪽 위, 오른쪽 위, 오른쪽 아래, 왼쪽 아래(사진에서 본 방향)
  const x0 = FP.faceX, y0 = FP.hearthH, y1 = FP.hearthH + FP.openH, za = FP.zc - FP.openW / 2, zb = FP.zc + FP.openW / 2;
  let hole = [px(x0, y1, za), px(x0, y1, zb), px(x0, y0, zb), px(x0, y0, za)];
  if (hole[0][0] > hole[1][0]) hole = [hole[1], hole[0], hole[3], hole[2]];
  // 장작 받침 줄(화로 바닥 한가운데를 가로지르는 선): 2D 불꽃의 밑동을 이 기울기에 맞춘다
  let bed = [px(FP.fire.x, FP.fire.y + 0.04, FP.zc - 0.3), px(FP.fire.x, FP.fire.y + 0.04, FP.zc + 0.3)]; if (bed[0][0] > bed[1][0]) bed = [bed[1], bed[0]];
  // 촛불 불꽃 자리(켜져 있었는지와 함께): 2D 모드에서 사진 속 촛불 위에 작은 일렁임을 얹는다
  const candles = (N.ctx.candles || []).map((c) => { let f = null; c.traverse((o) => { if (!f && o.isMesh && o.material?.isMeshBasicMaterial) f = o; }); const p = (f || c).getWorldPosition(new c.position.constructor()); return { at: px(p.x, p.y, p.z), lit: !!c.userData.state?.lit }; });
  return {
    img, json: {
      v: 1, chair: N.player.chair.id, w: W, h: H, made: new Date().toISOString(), hour: N.env.opts.hour, lamp: true,
      eye: [cam.position.x, cam.position.y, cam.position.z].map((n) => +n.toFixed(4)), fov: cam.fov,
      matrix: Array.from(m.elements).map((n) => +n.toPrecision(9)),
      hole, bed, fire: px(FP.fire.x, FP.fire.y + 0.25, FP.fire.z), glow: px(FP.fire.x - 0.3, FP.fire.y + 0.35, FP.fire.z), candles,
    },
  };
}, { W, H });
mkdirSync('public/lite', { recursive: true });
const png = Buffer.from(out.img.split(',')[1], 'base64');
writeFileSync(`public/lite/room-${chair}.png`, png);
writeFileSync(`public/lite/room-${chair}.json`, JSON.stringify(out.json, null, 1));
console.log('public/lite/room-' + chair + '.png', out.json.hole, out.json.fire);
await cut(page, png.toString('base64'), out.json);
await browser.close();
