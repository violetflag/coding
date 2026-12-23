// 켜져 있는 3D 방을 Blender 로 옮길 재료로 내보낸다: 모양(room.bin), 자리·재질 이름·앉은 눈(room.json), 앱이 그린 그림(tex/). node tools/photoroom/export.mjs [work/room] [reading]
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const OUT = process.argv[2] || (process.env.PHOTOROOM ? join(process.env.PHOTOROOM, 'room') : new URL('./work/room', import.meta.url).pathname), chair = process.argv[3] || 'reading';
mkdirSync(join(dirname(OUT), 'tex'), { recursive: true });
const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--enable-features=Vulkan', '--use-angle=swiftshader', '--use-webgpu-adapter=swiftshader', '--ignore-gpu-blocklist'] });
const page = await b.newPage({ viewport: { width: 640, height: 360 } });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
page.on('console', (m) => { if (m.type() === 'error') console.log('[err]', m.text().slice(0, 300)); });
await page.goto('http://127.0.0.1:5330/?headless&fixed&nofire&fresh&mode=3d&time=21&weather=clear&shelfdemo=150');
await page.waitForFunction(() => window.NANRO?.ready, null, { timeout: 180000 });
await page.evaluate(() => { document.getElementById('start').style.display = 'none'; return window.NANRO.texturesReady; });
await page.evaluate((chair) => { const N = window.NANRO; N.player.sway = false; N.player.seatNow(N.ctx.interact.find((i) => i.id === 'chair:' + chair).chair); }, chair);
await page.waitForFunction(() => (window.__nanroFrames | 0) >= 12, null, { timeout: 300000, polling: 300 });
const r = await page.evaluate(async () => {
  const N = window.NANRO, { ctx, scene, camera } = N, M = ctx.materials, keyOf = new Map();
  for (const k in M) if (M[k]?.isMaterial) { keyOf.set(M[k], k); for (const c of M[k].userData?.clones || []) keyOf.set(c, k); }
  scene.updateMatrixWorld(true); camera.updateMatrixWorld(true);
  const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const path = (o) => { const a = []; for (let p = o; p && p !== scene; p = p.parent) if (p.name) a.unshift(p.name); return a.join('/'); };
  const chunks = [], mats = [], matId = new Map(), geos = [], geoId = new Map(), objs = [], skipped = []; let off = 0;
  const push = (arr, C) => { const t = new C(arr); const u = new Uint8Array(t.buffer, t.byteOffset, t.byteLength); const o = off; chunks.push(u); off += u.length; const pad = (4 - off % 4) % 4; if (pad) { chunks.push(new Uint8Array(pad)); off += pad; } return [o, t.length]; };
  const img = async (t) => { const im = t.image; const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; c.getContext('2d').drawImage(im, 0, 0); return c.toDataURL('image/png'); };
  const mat = async (m) => { if (matId.has(m)) return matId.get(m); const k = keyOf.get(m) || null, e = { key: k, name: m.name || m.type, book: !!m.userData?.bookCover, color: m.color ? m.color.toArray() : null, rough: m.roughness, metal: m.metalness, em: m.emissive ? m.emissive.toArray() : null, emI: m.emissiveIntensity, opacity: m.opacity, transparent: m.transparent, vcol: !!m.vertexColors, tint: k && m.color ? m.color.toArray() : null };
    if ((!k || k === 'rug') && m.map?.image && (m.map.image.width | 0) <= 4096) try { e.png = await img(m.map); e.rep = m.map.repeat.toArray(); e.off = m.map.offset.toArray(); } catch (err) { e.pngErr = String(err); }
    mats.push(e); matId.set(m, mats.length - 1); return mats.length - 1; };
  const list = []; scene.traverse((o) => { if (o.isMesh && vis(o) && o.geometry?.attributes?.position) list.push(o); });
  for (const o of list) {
    const g = o.geometry; g.computeBoundingBox(); const bs = g.boundingBox.clone().applyMatrix4(o.matrixWorld), ext = [bs.min.toArray(), bs.max.toArray()];
    const far = ext[1][0] - ext[0][0] > 40 || ext[0][0] > 9 || ext[1][0] < -2 || ext[1][2] < -3 || ext[0][2] > 8;
    if (far || (o.isInstancedMesh && o.count > 600)) { skipped.push({ path: path(o), type: g.type, inst: o.count, ext, mat: [].concat(o.material).map((m) => keyOf.get(m) || m.type) }); continue; }
    if (!geoId.has(g)) { const A = g.attributes, flat = (a) => { const out = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) out[i * a.itemSize + k] = a.getComponent(i, k); return out; };
      const e = { type: g.type, params: g.parameters && JSON.stringify(g.parameters).length < 400 ? g.parameters : null, pos: push(flat(A.position), Float32Array), uv: A.uv ? push(flat(A.uv), Float32Array) : null, nor: A.normal ? push(flat(A.normal), Float32Array) : null, col: A.color ? [push(flat(A.color), Float32Array), A.color.itemSize] : null, idx: g.index ? push(g.index.array, Uint32Array) : null, groups: g.groups, draw: [g.drawRange.start, Number.isFinite(g.drawRange.count) ? g.drawRange.count : -1] }; geos.push(e); geoId.set(g, geos.length - 1); }
    const mi = []; for (const m of [].concat(o.material)) mi.push(await mat(m));
    const rec = { path: path(o), geo: geoId.get(g), mats: mi, m: o.matrixWorld.toArray(), ext };
    if (o.isInstancedMesh) { rec.inst = Array.from(o.instanceMatrix.array.slice(0, o.count * 16)); if (o.instanceColor) rec.icol = Array.from(o.instanceColor.array.slice(0, o.count * 3)); }
    objs.push(rec);
  }
  const all = new Uint8Array(off); { let p = 0; for (const c of chunks) { all.set(c, p); p += c.length; } }
  let s = ''; for (let i = 0; i < all.length; i += 32768) s += String.fromCharCode(...all.subarray(i, i + 32768));
  const lights = []; scene.traverse((o) => { if (o.isLight) lights.push({ type: o.type, color: o.color.toArray(), I: o.intensity, p: [o.matrixWorld.elements[12], o.matrixWorld.elements[13], o.matrixWorld.elements[14]], d: o.distance }); });
  // 2D 화면이 쓰는 자리(방 좌표): 화구 입구의 네 귀퉁이, 장작 받침 줄, 불과 불빛의 한가운데, 촛불. pack.py 가 사진 위 픽셀로 옮긴다
  const { FIREPLACE: FP } = await import('/src/scene/layout.js'), za = FP.zc - FP.openW / 2, zb = FP.zc + FP.openW / 2, y0 = FP.hearthH, y1 = y0 + FP.openH, x0 = FP.faceX;
  const candles = (ctx.candles || []).map((c) => { let f = null; c.traverse((o) => { if (!f && o.isMesh && o.material?.isMeshBasicMaterial) f = o; }); const p = (f || c).getWorldPosition(new c.position.constructor()); return { p: p.toArray(), lit: !!c.userData.state?.lit }; });
  const marks = { chair: N.player.chair.id, hour: N.env.opts.hour, hole: [[x0, y1, za], [x0, y1, zb], [x0, y0, zb], [x0, y0, za]], bed: [[FP.fire.x, FP.fire.y + 0.04, FP.zc - 0.3], [FP.fire.x, FP.fire.y + 0.04, FP.zc + 0.3]], fire: [FP.fire.x, FP.fire.y + 0.25, FP.fire.z], glow: [FP.fire.x - 0.3, FP.fire.y + 0.35, FP.fire.z], candles };
  return { marks, bin: btoa(s), geos, mats, objs, skipped, lights, cam: { m: camera.matrixWorld.toArray(), fov: camera.fov, aspect: camera.aspect } };
});
r.mats.forEach((m, i) => { if (m.png) { m.tex = `tex/m${i}.png`; writeFileSync(join(dirname(OUT), m.tex), Buffer.from(m.png.split(',')[1], 'base64')); delete m.png; } });
writeFileSync(OUT + '.bin', Buffer.from(r.bin, 'base64')); delete r.bin; writeFileSync(OUT + '.json', JSON.stringify(r));
console.log('objs', r.objs.length, 'geos', r.geos.length, 'mats', r.mats.length, 'skipped', r.skipped.length); console.log(JSON.stringify(r.skipped.slice(0, 20))); console.log(JSON.stringify(r.lights)); console.log(JSON.stringify(r.cam));
await b.close();
