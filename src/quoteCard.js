// 인용구 카드: 지금 화면(shot)을 흐리게 깔고, 그 위에 종이 카드로 문장을 얹어 PNG로 저장한다. 3D(cozy.js)와 2D(lite/app2d.js)가 함께 쓴다.
import { saveFile } from './desktop.js';

export function makeQuoteCard(shot, text, meta, toast, onDone) {
  const W = 1600, H = 900, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d');
  c.fillStyle = '#120b07'; c.fillRect(0, 0, W, H);
  if (shot) { c.filter = 'blur(7px) brightness(.75) saturate(1.1)'; c.drawImage(shot, -30, -30, W + 60, H + 60); c.filter = 'none'; }
  const vg = c.createRadialGradient(W / 2, H / 2, H * 0.2, W / 2, H / 2, H * 0.9); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.6)'); c.fillStyle = vg; c.fillRect(0, 0, W, H);
  // 촛불빛 얼룩
  const cg = c.createRadialGradient(W * 0.82, H * 0.2, 0, W * 0.82, H * 0.2, 420); cg.addColorStop(0, 'rgba(255,170,80,.35)'); cg.addColorStop(1, 'rgba(255,170,80,0)'); c.fillStyle = cg; c.fillRect(0, 0, W, H);
  // 종이 카드
  const font = '"Noto Serif KR", "Nanum Myeongjo", "Batang", serif', cw = 1000; let size = text.length > 220 ? 30 : text.length > 110 ? 36 : 44, lines;
  const wrap = () => { c.font = `${size}px ${font}`; lines = []; let line = ''; for (const ch of text) { if (c.measureText(line + ch).width > cw - 150) { let cut = line.length; if (!/[\s가-힣]/.test(ch)) { const k = line.lastIndexOf(' '); if (k > line.length * 0.5) cut = k + 1; } lines.push(line.slice(0, cut).trimEnd()); line = line.slice(cut) + ch; } else line += ch; } lines.push(line); };
  wrap(); while (lines.length * size * 1.75 > 520 && size > 22) { size -= 2; wrap(); }
  const ch = lines.length * size * 1.75 + 190, x0 = (W - cw) / 2, y0 = (H - ch) / 2;
  c.save(); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 40; c.shadowOffsetY = 14; c.fillStyle = '#eadfc6'; c.fillRect(x0, y0, cw, ch); c.restore();
  const pg = c.createLinearGradient(x0, y0, x0 + cw, y0 + ch); pg.addColorStop(0, 'rgba(255,200,120,.16)'); pg.addColorStop(1, 'rgba(90,50,10,.12)'); c.fillStyle = pg; c.fillRect(x0, y0, cw, ch);
  c.fillStyle = '#b08a4a'; c.font = `90px ${font}`; c.fillText('“', x0 + 46, y0 + 104);
  c.fillStyle = '#2a1e14'; c.font = `${size}px ${font}`; lines.forEach((l, i) => c.fillText(l, x0 + 75, y0 + 112 + i * size * 1.75));
  c.fillStyle = '#6a5238'; c.font = `24px ${font}`; c.textAlign = 'right'; c.fillText(`${meta?.title || ''}${meta?.author ? ' · ' + meta.author : ''}`, x0 + cw - 60, y0 + ch - 44); c.textAlign = 'left';
  c.fillStyle = 'rgba(233,220,198,.5)'; c.font = `20px ${font}`; c.fillText('난로', 40, H - 34);
  cv.toBlob((b) => { saveFile(b, `인용구-${(meta?.title || '난로').slice(0, 20)}-${Date.now().toString(36)}.png`).then((path) => toast(path ? '인용구 카드를 저장했습니다: ' + path : '인용구 카드를 저장했습니다'), (e) => toast('저장하지 못했습니다: ' + (e?.message || e))); onDone?.(cv); }, 'image/png');
}
