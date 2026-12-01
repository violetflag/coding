// 난로 — 진입점. 설정의 '방을 그리는 방식'에 따라 3D 방(app3d.js) 또는 2D 저사양 화면(lite/app2d.js) 가운데 하나만 불러온다.
// 고르지 않은 쪽의 코드는 읽지도 않는다(2D 로 켜면 three.js 와 WebGPU 가 메모리에 올라오지 않는다).
import { setupDesktop } from './desktop.js';
import { renderMode } from './mode.js';

const Q = new URLSearchParams(location.search);

async function main() {
  setupDesktop();
  // 초고화질 불 미리 만들기는 방을 띄우지 않는 따로 된 화면이다(src/fire/bake.js)
  if (Q.has('bake')) { const { runBake } = await import('./fire/bake.js'); for (const id of ['room', 'fire']) document.getElementById(id).style.display = 'none'; return runBake(Q); }
  if (renderMode(Q) === '2d') { const { main2d } = await import('./lite/app2d.js'); return main2d(); }
  const { main3d } = await import('./app3d.js'); return main3d();
}

main().catch((e) => {
  console.error(e);
  document.getElementById('startMsg').textContent = '시작하지 못했습니다: ' + (e.message || e);
});
