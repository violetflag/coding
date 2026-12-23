// 2D 저사양 모드의 난롯가: 장작(타는 만큼 줄어드는 세 개와 옆 더미), 장작 알림, 잠들기 모드.
// 3D 의 cozy.js 와 같은 저장 값(nanro.hearth)과 같은 계산을 써서, 3D 와 2D 를 오가도 화실 상태가 이어진다.
import * as store from '../reader/store.js';
import { fuelPower } from '../fire/bakedFiles.js';

const HEARTH = 'nanro.hearth', PILE_MAX = 15;   // 더미의 장작 수는 3D 방(furniture.js)과 같다
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* 무시 */ } };
export const POWER_MAX = fuelPower([1, 1, 1]);

export function setupHearth2D({ prefs, toast, sfx, mixer, music, onLog, onSleepDone }) {
  const hs = load(HEARTH, {});
  const hearth = { log: null, sleepT: null, dim: 0, fuel: Array.isArray(hs.fuel) && hs.fuel.length === 3 ? hs.fuel : [0.85, 0.65, 0.45], pile: hs.pile ?? PILE_MAX, power: 0.62, out: false };
  const syncWood = () => save(HEARTH, { fuel: hearth.fuel.map((f) => +f.toFixed(4)), pile: hearth.pile });
  hearth.logs = () => hearth.fuel.filter((f) => f > 0).length;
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
    sfx('log'); onLog?.(); hearth.log = { total: prefs.logMinutes * 60, left: prefs.logMinutes * 60 };
    store.addStat({ logs: 1 }).then((d) => toast(`장작을 넣었습니다 · 더미에 ${hearth.pile}개 남음 · 오늘 장작 ${d.logs}개`)).catch(() => toast('장작을 넣었습니다'));
    return true;
  };
  hearth.stopLog = () => { hearth.log = null; toast('장작 알림을 껐습니다'); };
  const mmss = (s) => `${Math.floor(s / 60)}분 ${String(Math.floor(s % 60)).padStart(2, '0')}초`;
  hearth.status = () => {
    const left = Math.max(...hearth.fuel) * prefs.logMinutes * 60;
    return (left > 0 ? `장작이 타는 중: 마지막 장작이 ${mmss(left)} 뒤에 다 탑니다` : '장작이 다 탔습니다') + ` · 더미 ${hearth.pile}개` + (hearth.sleepT != null ? ` · 잠들기까지 ${mmss(hearth.sleepT.left)}` : '');
  };
  // 잠들기: 정한 시간 동안 불과 화면과 소리가 서서히 잦아든다
  const veil = document.createElement('div'); veil.style.cssText = 'position:fixed;inset:0;z-index:3;background:#000;opacity:0;pointer-events:none;transition:opacity 1s'; document.body.appendChild(veil);
  hearth.sleep = (minutes) => {
    if (!minutes) { if (hearth.sleepT == null) return; hearth.sleepT = null; hearth.dim = 0; veil.style.opacity = 0; mixer.setScale(1, 1.5); music.fade = 1; music.applyVolume(); toast('잠들기 모드를 껐습니다'); return; }
    hearth.sleepT = { total: minutes * 60, left: minutes * 60 }; toast(`잠들기 모드: ${minutes}분에 걸쳐 불과 소리가 잦아듭니다`);
  };
  let woodT = 0;
  hearth.update = (dt) => {
    const rate = dt / (prefs.logMinutes * 60); let any = false;
    for (let i = 0; i < 3; i++) if (hearth.fuel[i] > 0) { hearth.fuel[i] = Math.max(0, hearth.fuel[i] - rate); any = true; }
    hearth.power = fuelPower(hearth.fuel);
    if ((woodT -= dt) <= 0) { woodT = 30; syncWood(); }
    if (!any && !hearth.out) { hearth.out = true; sfx('chime'); toast('장작이 다 타고 숯불만 남았습니다. 장작을 넣어 주세요'); syncWood(); }
    const L = hearth.log;
    if (L) { L.left -= dt; if (L.left <= 0) { hearth.log = null; if (any) { sfx('chime'); store.getStats().then((s) => toast(`장작 하나가 다 탔습니다. 잠시 쉬어 가세요 · 오늘 장작 ${s[store.today()]?.logs || 0}개`)); } } }
    const S = hearth.sleepT;
    if (S) {
      S.left -= dt; const k = 1 - Math.max(0, S.left) / S.total, e = k * k * (3 - 2 * k);
      hearth.dim = e; veil.style.opacity = (e * 0.88).toFixed(3);
      mixer.setScale(1 - 0.9 * e, 2); music.fade = 1 - e; music.applyVolume();
      if (S.left <= 0 && !S.done) { S.done = true; onSleepDone?.(); }
    }
  };
  hearth.flush = syncWood;
  return hearth;
}
