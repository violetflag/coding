// 방을 그리는 방식: '3d'(지금까지의 3D 방) 또는 '2d'(저사양: 찍어 둔 방 사진 위에 움직이는 그림만 얹는다).
// 설정에서 고르면 저장하고 화면을 다시 불러온다. 켤 때 한쪽만 불러오므로, 2D 로 켜면 three.js 와 WebGPU 를 아예 읽지 않는다.
// 주소 옵션 ?mode=2d / ?mode=3d 는 저장된 값보다 앞선다(시험용, 저장하지 않음).
export const MODE_KEY = 'nanro.render';
export const MODES = { '3d': '3D 방 (기본)', '2d': '2D 저사양 (사진 위 움직임)' };

export function renderMode(Q = new URLSearchParams(location.search)) {
  const q = Q.get('mode'); if (q === '2d' || q === '3d') return q;
  try { const v = localStorage.getItem(MODE_KEY); if (v === '2d' || v === '3d') return v; } catch { /* 저장소를 못 쓰면 기본 */ }
  return '3d';
}
// 저장하고 다시 불러온다. 주소에 ?mode= 가 있으면 그것을 지워야 고른 값이 먹는다.
export function switchMode(m) {
  try { localStorage.setItem(MODE_KEY, m); } catch { /* 무시 */ }
  const u = new URL(location.href); u.searchParams.delete('mode'); location.replace(u.href);
}
