// 미리 만든 불 동영상(src/fire/bake.js 가 OPFS 에 저장한 것)을 읽는 부분과 CSS 투영 변환. three 를 쓰지 않아 2D 모드에서도 쓴다.
export const BAKE_DIR = 'fire-bake', BAKE_JOB = 'nanro.bakeJob';
// 타고 있는 장작 수(0~3)마다의 대표 장작 상태. 불 세기는 cozy.js 와 같은 식으로 남은 장작에서 나온다.
export const FUELS = [[0, 0, 0], [0.6, 0, 0], [0.6, 0.6, 0], [0.6, 0.6, 0.6]];
export const fuelPower = (fuel) => fuel.reduce((p, f) => p + 0.16 * Math.min(1, Math.max(0, f) / 0.3), 0.2);

// 저장해 둔 동영상 목록. 없으면 null. seats: [{ id, label, eye: [x,y,z], quad: [[x,y,z] ×4], clips: { loopN: { name, url, dur, power, light, size } } }]
export async function readBake() {
  let dir;
  try { dir = await (await navigator.storage.getDirectory()).getDirectoryHandle(BAKE_DIR); } catch (e) { if (e?.name === 'NotFoundError') return null; throw e; }
  let m;
  try { m = JSON.parse(await (await (await dir.getFileHandle('manifest.json')).getFile()).text()); } catch (e) { if (e?.name === 'NotFoundError') return null; throw e; }
  const seats = [];
  for (const [id, s] of Object.entries(m.seats)) {
    const clips = {};
    for (const [name, c] of Object.entries(m.clips)) {
      const file = await (await dir.getFileHandle(`${id}-${name}.mp4`)).getFile();
      clips[name] = { name, url: URL.createObjectURL(file), dur: c.dur, power: c.power, light: c.light[id] || [], size: file.size };
    }
    seats.push({ id, label: s.label, eye: s.eye, quad: s.quad, clips });
  }
  return { info: m, seats };
}

// (0,0)-(w,h) 네모를 네 점 p(왼쪽 위부터 시계 방향)로 보내는 투영 변환을 CSS matrix3d 로
export function matrix3d(w, h, p) {
  const adj = (m) => [m[4] * m[8] - m[5] * m[7], m[2] * m[7] - m[1] * m[8], m[1] * m[5] - m[2] * m[4], m[5] * m[6] - m[3] * m[8], m[0] * m[8] - m[2] * m[6], m[2] * m[3] - m[0] * m[5], m[3] * m[7] - m[4] * m[6], m[1] * m[6] - m[0] * m[7], m[0] * m[4] - m[1] * m[3]];
  const mul = (a, b) => { const c = Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { let s = 0; for (let k = 0; k < 3; k++) s += a[3 * i + k] * b[3 * k + j]; c[3 * i + j] = s; } return c; };
  const basis = (q) => { const m = [q[0][0], q[1][0], q[2][0], q[0][1], q[1][1], q[2][1], 1, 1, 1], a = adj(m), x = q[3][0], y = q[3][1], v = [a[0] * x + a[1] * y + a[2], a[3] * x + a[4] * y + a[5], a[6] * x + a[7] * y + a[8]]; return mul(m, [v[0], 0, 0, 0, v[1], 0, 0, 0, v[2]]); };
  const t = mul(basis(p), adj(basis([[0, 0], [w, 0], [w, h], [0, h]]))).map((x, _, a) => x / a[8]);
  return `matrix3d(${[t[0], t[3], 0, t[6], t[1], t[4], 0, t[7], 0, 0, 1, 0, t[2], t[5], 0, t[8]].join(',')})`;
}

