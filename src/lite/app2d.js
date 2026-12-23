// 난로 — 2D 저사양 모드(설정의 '방을 그리는 방식'이 2D 일 때 main.js 가 불러온다).
// 3D 방 대신 의자에 앉은 눈 자리에서 찍어 둔 방 사진(room2d.js) 위에 불과 불빛만 움직이고, 책은 화면에 평평하게 펼친다(book2d.js).
// three.js 와 WebGPU 는 읽지 않는다. 서재·리더·메모장·설정·소리·장작·잠들기는 3D 와 같은 코드와 같은 저장 값을 쓴다.
// 2D 에는 걷기, 둘러보기, 문밖 마당, 가구 옮기기가 없다(늘 읽기 의자에 앉아 있다).
import { Room2D } from './room2d.js';
import { Book2D } from './book2d.js';
import { setupHearth2D, POWER_MAX } from './hearth2d.js';
import { Reader } from '../reader/reader.js';
import { ReaderUI, bringBackup } from '../reader/ui.js';
import * as store from '../reader/store.js';
import { Mixer } from '../audio/mixer.js';
import { FireSound } from '../audio/fireSound.js';
import { Sfx, Ambient } from '../audio/sfx.js';
import { Music } from '../audio/music.js';
import { loadFireConfig } from '../ui/fireConfig.js';
import { Settings } from '../ui/settings.js';
import { buildSections, loadPrefs, savePrefs, rows, modeRow } from '../ui/sections.js';
import { setupNotes } from '../notes/notes.js';
import { notesSection } from '../notes/section.js';
import { makeQuoteCard } from '../quoteCard.js';
import { quitButton, watchOpened, syncLibraryFolder, libraryFolderPanel, setupMoveIn } from '../desktop.js';

const Q = new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);
const HEADLESS = Q.has('headless');
const PICK = 'nanro.picked', SESSION = 'nanro.session', CHAIR = 'reading';
const typing = (e) => e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement || e.target instanceof HTMLSelectElement || e.target?.isContentEditable;

export async function main2d() {
  const t0 = performance.now();
  for (const id of ['room', 'fire', 'dot', 'prompt', 'pause']) $(id).style.display = 'none';
  document.body.classList.add('lite');
  helpText();
  const prefs = loadPrefs();

  // ---- 방 사진과 그 좌표
  const base = `/lite/room-${CHAIR}`;
  const P = await fetch(base + '.json').then((r) => { if (!r.ok) throw new Error('2D 방 사진을 찾지 못했습니다'); return r.json(); });
  const room = new Room2D(P, base);
  const bakedReady = room.film || (prefs.fireBaked && !Q.has('nobaked')) ? room.loadBaked() : Promise.resolve(false);

  // ---- 소리 (첫 클릭에서 켠다)
  const mixer = new Mixer(), music = new Music(mixer);
  let fireSound = null, sfxEngine = null, ambient = null;
  const sfx = (name, opt) => sfxEngine?.play(name, opt);
  mixer.onChange = () => music.applyVolume();
  const startSound = async () => {
    if (mixer.ctx || Q.has('mute')) return mixer.ctx?.resume().catch(() => {});
    try {
      mixer.start(); sfxEngine = new Sfx(mixer); ambient = new Ambient(mixer, sfxEngine.noise); ambient.clock = prefs.clockTick;
      if (music.state.auto && music.state.url) music.play();
      fireSound = await FireSound.create(mixer, null);
    } catch (e) { console.warn('소리를 켤 수 없습니다', e); }
  };
  const toast = (msg) => { const t = $('toast'); if (!msg) { clearTimeout(toast.h); t.style.opacity = 0; return; } t.textContent = msg; t.style.opacity = 1; clearTimeout(toast.h); toast.h = setTimeout(() => (t.style.opacity = 0), 2600); };

  // ---- 앉아 있는 사람: 2D 에서는 늘 읽기 의자에 앉아 있고, 책을 펼쳤는지만 바뀐다
  const player = {
    state: 'seated', chair: { id: CHAIR }, locked: false, keys: new Set(), tween: null,
    lock() {}, openBook: () => openBook(), closeBook: () => closeBook(),
  };
  const book = new Book2D();
  let picked = null; try { picked = localStorage.getItem(PICK); } catch { /* 무시 */ }
  const reading = { single: 'R', opening: false, picked: () => picked };
  const reader = (reading.reader = new Reader({
    toast, view: book, onPageTurn: () => sfx('page'),
    onTts: (on) => { if (!hearth?.sleepT) mixer.setScale(on ? 0.45 : 1); music.duck = on ? 0.35 : 1; music.applyVolume(); },
    onChange: (what) => { ui?.update(); if (what === 'library') { labelStart(); moveIn?.(); } },
  }));
  const setPicked = (id) => { picked = id; try { id ? localStorage.setItem(PICK, id) : localStorage.removeItem(PICK); } catch { /* 무시 */ } };
  reading.setPicked = setPicked;
  let ui = null, notes = null, settings = null, hearth = null, moveIn = null;
  const host = {
    reader, toast, picked: () => picked, lite: true,
    quoteCard: (text) => { if (text) makeQuoteCard(room.photo, text, reader.cur?.meta, toast, (cv) => { reading.lastQuote = cv; }); },
    onPanel: (open) => uiChange(open), onView: () => applyView(),
    closeBook: () => { if (player.state === 'reading') closeBook(); },
    async pickBook(id) { setPicked(id); if (player.state === 'reading') { await openPicked(); ui.close(); } else { ui.close(); openBook(); } },
    onAdded: (meta) => { setPicked(meta.id); if (player.state === 'reading') openPicked(); },
    onRemoved: (id) => { if (picked === id) setPicked(null); if (player.state === 'reading' && !reader.cur) closeBook(); },
  };
  ui = reading.ui = new ReaderUI(host);

  // 책을 놓는 자리: 한 쪽 보기, 확대, 옆 메뉴가 열렸을 때 비키기
  let panelW = 0;
  function applyView() { const S = reader.set; book.setView({ single: S.single ? reading.single : null, zoom: S.zoom || 1, shift: panelW }); }
  function uiChange(open, w = Math.min(420, innerWidth * 0.4)) { panelW = open && player.state === 'reading' && innerWidth > 900 ? w : 0; applyView(); syncOverlay(); }
  async function openPicked() {
    await reader.ready;
    const id = (picked && reader.library.find((b) => b.id === picked)?.id) || reader.library[0]?.id;
    if (!id) { toast('서재에 책이 없습니다. 책 파일을 추가해 주세요'); ui.open('lib'); return false; }
    reading.opening = true;
    try { toast('책을 펼치는 중…'); await reader.open(id, (p) => toast(`책을 펼치는 중… ${Math.round(p * 100)}%`)); setPicked(id); }
    catch (e) { console.warn(e); toast(e.message || '책을 열 수 없습니다'); reading.opening = false; return false; }
    reading.opening = false; reading.single = 'R'; applyView(); ui.update(); reading.onOpen?.(reader.cur.meta);
    toast('');
    return true;
  }
  async function openBook() {
    if (player.state !== 'seated') return;
    player.state = 'reading'; entered = true; syncOverlay();
    const had = !!reader.cur && (!picked || reader.cur.meta.id === picked);
    book.group.visible = true; ui.setReading(true); applyView();
    if (prefs.liteSoft) room.setSoft(true);
    const ok = had || (await openPicked());
    if (player.state !== 'reading') return;
    if (!ok) { closeBook(true); if (!reader.library.length) ui.open('lib'); return; }   // 서재가 비었으면 책을 추가할 수 있게 서재 창을 열어 둔다
    requestAnimationFrame(() => book.setShown(true)); reader.spreadAt = performance.now(); sfx('open');
    saveSession(); showHint('reading');
  }
  function closeBook(quiet = false) {
    if (player.state !== 'reading') return;
    player.state = 'seated'; ui.setReading(false); ui.close(); reader.stopTts(); reader.flush();
    book.setShown(false); room.setSoft(false); panelW = 0;
    setTimeout(() => { if (player.state !== 'reading') book.group.visible = false; }, 400);
    if (!quiet) sfx('close');
    saveSession(); syncOverlay(); showHint('seated');
  }
  reading.advance = (d) => {
    if (reader.set.single) { const want = d > 0 ? 'R' : 'L'; if (reading.single !== want) { reading.single = want; applyView(); return; } reading.single = d > 0 ? 'L' : 'R'; applyView(); }
    reader.turn(d);
  };

  // ---- 메모장, 장작
  notes = setupNotes({ reading, player, toast, onUiMode: uiChange });
  hearth = setupHearth2D({ prefs, toast, sfx, mixer, music, onLog: () => fireSound?.trigger('log-shift', 0.6), onSleepDone: () => { reader.stopTts(); } });

  // ---- 화면 위의 안내: 시작 화면, 앉아 있을 때의 작은 단추 줄, 상황마다 한 줄 안내
  const start = $('start'), hint = $('hint'), help = $('help'), stats = $('stats'), goRead = $('goRead'), goWalk = $('goWalk');
  let entered = false;
  goWalk.textContent = '불 앞에 앉기';
  const bar = document.createElement('div'); bar.id = 'liteBar';
  bar.innerHTML = '<button data-a="read" class="primary">책 펼치기 <kbd>E</kbd></button><button data-a="log">장작 넣기 <kbd>G</kbd></button><button data-a="lib">서재 <kbd>L</kbd></button><button data-a="notes">메모 <kbd>M</kbd></button><button data-a="set">설정 <kbd>O</kbd></button>';
  document.body.append(bar);
  bar.addEventListener('click', (e) => {
    const a = e.target.closest('button')?.dataset.a; if (!a) return; e.stopPropagation(); startSound();
    if (a === 'read') openBook(); else if (a === 'log') hearth.startLog(); else if (a === 'lib') ui.toggle('lib'); else if (a === 'notes') notes.toggle(); else if (a === 'set') settings.open();
  });
  const uiMode = () => ui.isOpen || !!settings?.isOpen || !!notes?.isOpen;
  function syncOverlay() {
    start.classList.toggle('off', entered || uiMode());
    bar.classList.toggle('on', entered && player.state === 'seated' && !uiMode() && !help.classList.contains('on'));
  }
  const HINTS = { seated: '<kbd>E</kbd> 책 펼치기 · 화실을 누르거나 <kbd>G</kbd> 장작 넣기 · <kbd>H</kbd> 조작법', reading: '쪽을 누르거나 <kbd>←</kbd> <kbd>→</kbd> 넘기기 · 끌어서 밑줄 · <kbd>Tab</kbd> 메뉴 · <kbd>X</kbd> 책 덮기' };
  const hintSeen = (() => { try { return JSON.parse(localStorage.getItem('nanro.hints2d') || '{}'); } catch { return {}; } })();
  function showHint(k) {
    if (!HINTS[k] || (hintSeen[k] | 0) >= 3 || HEADLESS) return;
    hintSeen[k] = (hintSeen[k] | 0) + 1; try { localStorage.setItem('nanro.hints2d', JSON.stringify(hintSeen)); } catch { /* 무시 */ }
    hint.innerHTML = HINTS[k]; hint.style.opacity = 0.9; clearTimeout(showHint.h); showHint.h = setTimeout(() => (hint.style.opacity = 0), 7000);
  }
  const toggleHelp = (on = !help.classList.contains('on')) => { help.classList.toggle('on', on); syncOverlay(); };
  help.addEventListener('click', () => toggleHelp(false));

  // 시작 화면: 곧바로 읽기, 또는 불 앞에 앉아만 있기
  const startFile = Object.assign(document.createElement('input'), { type: 'file', accept: '.epub,.pdf,.txt', multiple: true, style: 'display:none' });
  document.body.append(startFile);
  const enter = () => { entered = true; syncOverlay(); showHint('seated'); };
  const sitAndRead = () => { entered = true; if (player.state === 'seated') openBook(); syncOverlay(); };
  const addFiles0 = ui.addFiles.bind(ui);
  ui.addFiles = async (files) => { const added = await addFiles0(files); if (added && !entered) sitAndRead(); return added; };
  startFile.addEventListener('change', () => { const files = [...startFile.files]; startFile.value = ''; if (files.length) ui.addFiles(files); });
  function labelStart() {
    const lib = reader.library, b = lib.find((x) => x.id === picked) || lib[0];
    goRead.innerHTML = b ? `${b.percent > 0.005 ? '이어서 읽기' : '책 읽기'}<small></small>` : '책 넣고 읽기<small>EPUB · PDF · TXT 파일을 고르거나 창에 끌어다 놓으세요</small>';
    if (b) goRead.querySelector('small').textContent = `${b.title} · ${Math.round((b.percent || 0) * 100)}%`;
  }
  reader.ready.then(() => { labelStart(); $('startMsg').textContent = '불을 지피는 중…'; });
  moveIn = setupMoveIn({ isEmpty: () => !reader.library.length, bring: (f) => bringBackup(f, ui, () => true) });
  const syncFolder = () => syncLibraryFolder({ addFile: (f) => reader.addFile(f), store, toast });
  ui.host.libExtra = (body, u) => libraryFolderPanel(body, { sync: syncFolder, rerender: () => u.renderPanel() });
  const openFiles = async (files) => { const added = await addFiles0(files); if (added && player.state !== 'reading') sitAndRead(); };
  Promise.all([reader.ready, room.ready]).then(() => {
    $('startMsg').hidden = true; $('startActs').hidden = false;
    watchOpened(openFiles);
    const look = () => syncFolder().catch((e) => console.warn('서재 폴더를 읽지 못했습니다', e));
    let looked = performance.now(); look();
    addEventListener('focus', () => { if (performance.now() - looked > 5000) { looked = performance.now(); look(); } });
  });
  goRead.addEventListener('click', (e) => { e.stopPropagation(); startSound(); if (reader.library.length) sitAndRead(); else startFile.click(); });
  goWalk.addEventListener('click', (e) => { e.stopPropagation(); startSound(); enter(); });
  $('openHelp').addEventListener('click', (e) => { e.stopPropagation(); toggleHelp(true); });
  start.addEventListener('click', () => { startSound(); enter(); });
  addEventListener('keydown', () => startSound(), { once: true });
  addEventListener('pointerdown', () => startSound(), { once: true });

  // ---- 설정창: 2D 에 맞는 그래픽 탭 + 소리·난롯가·AI·메모
  const { E, H, note, select, check } = rows;
  const sp = () => { savePrefs(prefs); applyPrefs(); };
  const applyPrefs = () => { if (ambient) ambient.clock = prefs.clockTick; if (player.state === 'reading') room.setSoft(prefs.liteSoft); };
  const bakedNote = note('');
  bakedReady.then((ok) => { bakedNote.textContent = P.flame ? (ok ? '불꽃은 실제 연소처럼 미리 계산해 둔 동영상입니다.' : '불꽃 동영상을 틀 수 없어 2D로 그린 불꽃을 씁니다.') : ok ? '미리 만든 불 동영상을 쓰고 있습니다.' : prefs.fireBaked ? '이 자리에서 쓸 수 있는 미리 만든 불이 없어 2D로 그린 불꽃을 씁니다. 3D 모드의 설정 > 조작·접근성 > 초고화질 불에서 만들 수 있습니다.' : '2D로 그린 불꽃을 씁니다.'; });
  const gfx2d = { key: 'gfx', label: '그래픽', build(el) {
    el.append(H('방을 그리는 방식'), modeRow(),
      H('2D 화면'),
      select('움직임을 그리는 횟수', () => String(prefs.liteFps), (v) => { prefs.liteFps = +v; sp(); }, { 15: '초당 15번 (가장 가벼움)', 30: '초당 30번 (기본)', 60: '초당 60번' }, P.flame ? '불빛 일렁임을 바꾸는 횟수입니다. 불꽃 동영상과 책장 넘김은 이 값과 상관없이 부드럽게 움직입니다.' : '불빛 일렁임과 2D 불꽃을 다시 그리는 횟수입니다. 책장 넘김은 이 값과 상관없이 부드럽게 움직입니다.'),
      check('읽는 동안 방을 흐리게', () => prefs.liteSoft, (v) => { prefs.liteSoft = v; sp(); }, '책을 펼치면 방을 미리 흐리게 만든 사진으로 바꾸고 화실 속 불은 그리지 않습니다. 가장 가볍습니다. 끄면 또렷한 방과 움직이는 불 앞에서 읽습니다.'),
      ...(P.flame ? [] : [check('미리 만든 불 동영상 사용', () => prefs.fireBaked, (v) => { prefs.fireBaked = v; sp(); }, '바꾸면 다음에 켤 때 적용됩니다.')]), bakedNote,
      check('불빛 흔들림', () => prefs.flicker, (v) => { prefs.flicker = v; sp(); }, '끄면 방과 책 위의 불빛이 일정하게 유지됩니다.'),
      H('2D 에서 빠진 것'), note('걷기와 둘러보기, 문밖 마당, 가구 옮기기, 시간과 날씨에 따라 바뀌는 창밖(사진은 맑은 겨울밤입니다), 스탠드와 촛불 켜고 끄기는 3D 모드에만 있습니다.'));
  } };
  settings = new Settings({
    quitButton: quitButton(), cfg: loadFireConfig(), fire: null, mixer,
    sections: [gfx2d, ...buildSections({ music, mixer, prefs, applyPrefs, hearth, player }).filter((s) => ['sound', 'hearth', 'ai'].includes(s.key))].concat(notesSection(notes)),
    onOpen: () => syncOverlay(), onClose: () => syncOverlay(),
    getStats: () => `2D · 초당 ${fps.toFixed(0)}프레임`,
  });
  settings.$('setTabs').querySelector('[data-k=fire]')?.remove(); settings.sectionEls.fire.style.display = 'none'; delete settings.sectionEls.fire; settings.tab = 'gfx';
  $('openSettings').addEventListener('click', (e) => { e.stopPropagation(); settings.open(); });
  addEventListener('keydown', (e) => { if (e.code === 'KeyO' && !e.repeat && !typing(e)) settings.toggle(); });
  // 열고 닫는 창들이 바뀌면 앉아 있을 때의 단추 줄을 맞춘다
  for (const o of [settings, ui]) for (const k of ['open', 'close']) { const f = o[k].bind(o); o[k] = (...a) => { const r = f(...a); syncOverlay(); return r; }; }
  setInterval(syncOverlay, 500);

  // ---- 마우스: 책 위에서 끌어 밑줄, 눌러 넘기기. 앉아 있을 때 화실을 누르면 장작 넣기
  const active = () => player.state === 'reading' && book.group.visible && !ui.isOpen && reader.cur;
  let drag = null, lastWheel = 0;
  const bk = book.bk;
  bk.addEventListener('mousedown', (e) => {
    if (!active() || e.button !== 0) return; e.preventDefault();
    if (ui.pop.classList.contains('open')) { ui.hidePop(); return; }
    ui.dict.classList.remove('open');
    const pk = book.pickClient(e.clientX, e.clientY); drag = { pk, g: pk ? reader.charAtPick(pk, false) : -1, moved: false, x: e.clientX, y: e.clientY };
  });
  addEventListener('mousemove', (e) => {
    if (!drag || drag.g < 0 || !active()) return;
    if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 5 && !drag.moved) return;
    const pk = book.pickClient(e.clientX, e.clientY); if (!pk) return; const g2 = reader.charAtPick(pk, true);
    if (g2 >= 0 && g2 !== drag.g2) { drag.g2 = g2; drag.moved = true; reader.setSelection(drag.g, g2); }
  });
  addEventListener('mouseup', (e) => {
    const d = drag; drag = null; if (!d || !active()) return;
    if (d.moved && reader.selection) return ui.showPop(e.clientX, e.clientY, { range: reader.selection });
    if (!d.pk) return;
    const hl = d.g >= 0 ? reader.highlightAt(d.g) : null;
    if (hl) return ui.showPop(e.clientX, e.clientY, { hl });
    reading.advance(d.pk.side === 'R' ? 1 : -1);
  });
  bk.addEventListener('dblclick', (e) => { if (!active()) return; const pk = book.pickClient(e.clientX, e.clientY), g = pk ? reader.charAtPick(pk, false) : -1, w = g >= 0 && reader.wordAt(g); if (w) { reader.setSelection(w[0], w[1]); ui.showPop(e.clientX, e.clientY, { range: reader.selection }); } });
  addEventListener('wheel', (e) => {
    if (!active() || e.target.closest?.('#reader, #notes, #settings, .rd-panel')) return;
    if (e.ctrlKey) { e.preventDefault(); reader.set.zoom = Math.max(0.7, Math.min(1.8, (reader.set.zoom || 1) * (e.deltaY < 0 ? 1.06 : 0.94))); reader.saveSettings(); applyView(); return; }
    if (performance.now() - lastWheel < 260) return; lastWheel = performance.now(); reading.advance(e.deltaY > 0 ? 1 : -1);
  }, { passive: false });
  // 앉아 있을 때 화실(사진 속 화구)을 누르면 장작을 넣는다
  room.root.addEventListener('click', (e) => {
    if (player.state !== 'seated' || !entered || uiMode()) return;
    const s = room.scale, r = room.stage.getBoundingClientRect(), x = (e.clientX - r.left) / s, y = (e.clientY - r.top) / s, Hh = P.hole;
    // 화구는 비스듬히 보여 네모반듯하지 않다: 네 귀퉁이(왼쪽 위부터 시계 방향)가 이루는 모양의 안쪽만
    if (Hh.every((p, i) => { const q = Hh[(i + 1) % 4]; return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) > 0; })) hearth.startLog();
  });

  // ---- 키
  addEventListener('keydown', (e) => {
    if (typing(e)) return;
    const k = e.code;
    if (k === 'KeyH' && !e.repeat) { toggleHelp(); return; }
    if (k === 'Escape' && help.classList.contains('on')) { toggleHelp(false); return; }
    if (k === 'BracketLeft' || k === 'BracketRight') { mixer.setVolume('master', mixer.volume('master') + (k === 'BracketRight' ? 0.1 : -0.1)); toast('전체 볼륨 ' + Math.round(mixer.volume('master') * 100) + '%'); return; }
    if (k === 'F3') { e.preventDefault(); showStats = !showStats; stats.textContent = ''; return; }
    if (player.state !== 'reading') {
      if (k === 'KeyL' && !e.repeat) ui.toggle('lib');
      else if (k === 'Tab') { e.preventDefault(); ui.toggle(); }
      else if ((k === 'KeyE' || k === 'Enter') && !e.repeat && !uiMode()) { startSound(); if (!entered) sitAndRead(); else openBook(); }
      else if (k === 'KeyG' && !e.repeat && !uiMode()) hearth.startLog();
      else if (k === 'Escape' && ui.isOpen) ui.closeAll();
      return;
    }
    if (k === 'Tab') { e.preventDefault(); ui.toggle(reader.cur ? undefined : 'lib'); return; }
    if (k === 'Escape') { if (ui.isOpen || ui.pop.classList.contains('open') || ui.dict.classList.contains('open')) ui.closeAll(); else closeBook(); return; }
    if (ui.isOpen || !reader.cur) return;
    if (k === 'ArrowRight' || k === 'PageDown' || k === 'Space' || k === 'KeyD') { e.preventDefault(); reading.advance(1); }
    else if (k === 'ArrowLeft' || k === 'PageUp' || k === 'KeyA') { e.preventDefault(); reading.advance(-1); }
    else if (e.repeat) return;
    else if (k === 'KeyX' || k === 'KeyE') closeBook();
    else if (k === 'KeyB') reader.toggleBookmark();
    else if (k === 'KeyF') { e.preventDefault(); ui.open('search'); }
    else if (k === 'KeyT') (reader.tts ? reader.stopTts() : reader.startTts());
    else if (k === 'KeyL') ui.toggle('lib');
    else if (k === 'KeyG') hearth.startLog();
    else if (k === 'Backspace') reader.back();
    else if (k === 'Home') reader.goto(0);
    else if (k === 'End') reader.goto(reader.cur.book.length - 1);
    else if (k === 'Equal' || k === 'Minus') { const T = reader.set.type; T.size = Math.max(22, Math.min(68, T.size + (k === 'Equal' ? 2 : -2))); reader.saveSettings(); reader.relayout().then(() => ui.update()); }
  });

  // ---- 앉아 있던 자리 기억(3D 와 같은 값): 2D 에서는 늘 읽기 의자
  let lastSession = '';
  function saveSession() { const s = JSON.stringify({ chair: CHAIR, state: player.state === 'reading' ? 'reading' : 'seated', x: 3.05, z: 3.75, yaw: 0 }); if (s !== lastSession) { lastSession = s; try { localStorage.setItem(SESSION, s); } catch { /* 무시 */ } } }
  addEventListener('beforeunload', () => { saveSession(); reader.flush(); notes.flush(); hearth.flush(); });

  // ---- 루프: 책장 넘김은 매 프레임, 방(불빛·불꽃)은 고른 횟수만큼. 창이 가려지면 멈춘다
  let last = performance.now(), roomAcc = 0, fps = 60, fpsN = 0, fpsT = 0, showStats = Q.has('stats'), drawMs = 0;
  const C_FIRE = [255, 226, 186], C_LOW = [196, 186, 176];
  const frame = (now) => {
    requestAnimationFrame(frame);
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    fpsN++; fpsT += dt; if (fpsT >= 1) { fps = fpsN / fpsT; fpsN = 0; fpsT = 0; }
    if (document.hidden) return;
    hearth.update(dt);
    // 환경음(시계 초침 등): 방 사진은 맑은 겨울밤이라 날씨는 고정, 시계는 읽기 의자에서 2.5m쯤
    ambient?.update({ dt, outside: 0, weather: 'clear', wind: 1, rain: 0, thunderN: 0, day: 0, season: 'winter', clockDist: 2.5, kettle: 0 });
    reader.tick(dt, player.state === 'reading' && book.group.visible);
    roomAcc += dt; const step = 1 / (prefs.liteFps || 30);
    if (roomAcc < step - 0.004) return;
    const rdt = Math.min(0.1, roomAcc); roomAcc = 0;
    const a = performance.now(), power = hearth.power / POWER_MAX;
    const f = room.update(rdt, { power, logs: hearth.logs(), flicker: prefs.flicker, useBaked: prefs.fireBaked, dim: hearth.dim });
    // 종이 위의 빛: 불이 셀수록 밝고 따뜻하게, 일렁이면 조금 더 밝게
    if (book.group.visible) {
      const S = reader.set, b = Math.min(1.1, (S.bright ?? 1)) * (0.86 + 0.14 * power) * (1 - 0.55 * hearth.dim), mix = (i) => Math.round((C_LOW[i] + (C_FIRE[i] - C_LOW[i]) * power) * b);
      book.setLight(`rgb(${mix(0)},${mix(1)},${mix(2)})`, prefs.flicker ? Math.max(0, (f - 0.86) / 0.2) * 0.55 * power : 0, !!S.contrast);
    }
    if (fireSound) fireSound.update(hearth.power * (1 - 0.85 * hearth.dim), f / 0.86, [0.6, 1.1, 2.8]);
    drawMs = drawMs * 0.9 + (performance.now() - a) * 0.1;
    if (showStats) stats.textContent = `2D · 초당 ${fps.toFixed(0)}프레임 · 방을 다시 그리는 횟수 초당 ${prefs.liteFps} · 그리기 ${drawMs.toFixed(2)}ms\n불: ${room.film?.on || room.baked.on ? '미리 만든 동영상' : room.soft ? '쉼(흐린 방)' : room.film && !room.film.failed ? '숯불' : '2D 불꽃'} · 장작 ${hearth.logs()}개 · 세기 ${(power * 100).toFixed(0)}%`;
  };
  requestAnimationFrame(frame);
  syncOverlay();
  if (prefs.startSeated && !HEADLESS) enter();

  window.NANRO = {
    mode: '2d', ready: true, marks: { mainDone: Math.round(performance.now() - t0) }, room, book, reader, reading, notes, hearth, player, prefs, mixer, music, sfx,
    get settings() { return settings; }, get fireSound() { return fireSound; }, get fps() { return fps; }, bakedReady, sitAndRead, enter, openBook, closeBook,
  };
}

// 조작법 상자를 2D 에 맞게 바꾼다
function helpText() {
  const box = $('help').querySelector('.box');
  box.innerHTML = `<h3>2D 저사양 모드</h3>읽기 의자에 앉은 채로 불을 보며 책을 읽습니다. 걷기와 둘러보기는 3D 모드에만 있습니다(설정 &gt; 그래픽 &gt; 방을 그리는 방식).
    <h3>앉아서</h3><kbd>E</kbd> 책 펼치기 · 화실을 누르거나 <kbd>G</kbd> 장작 넣기
    <h3>책을 읽을 때</h3>쪽을 누르거나 <kbd>←</kbd><kbd>→</kbd>, 휠로 넘기기 · 끌어서 밑줄 · <kbd>Ctrl</kbd>+휠 확대 · <kbd>B</kbd> 북마크 · <kbd>F</kbd> 찾기 · <kbd>T</kbd> 소리 내어 읽기 · <kbd>Tab</kbd> 메뉴 · <kbd>X</kbd> 또는 <kbd>Esc</kbd> 책 덮기
    <h3>언제나</h3><kbd>L</kbd> 서재 · <kbd>M</kbd> 메모장 · <kbd>O</kbd> 설정 · <kbd>[</kbd><kbd>]</kbd> 볼륨 · <kbd>F3</kbd> 성능 표시 · <kbd>F11</kbd> 전체 화면 · <kbd>H</kbd> 이 조작법
    <div class="close">아무 곳이나 누르거나 H, Esc로 닫습니다</div>`;
  const st = document.createElement('style');
  st.textContent = `#hint, #toast { background: rgba(18, 11, 7, .62); border-radius: 16px; padding: 4px 16px; }
    #liteBar { position: fixed; left: 50%; bottom: 26px; transform: translateX(-50%); z-index: 4; display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; opacity: 0; pointer-events: none; transition: opacity .4s; max-width: calc(100vw - 32px); }
    #liteBar.on { opacity: 1; pointer-events: auto; }
    #liteBar button { background: rgba(20, 13, 8, .78); color: #e9dcc6; border: 1px solid rgba(120, 92, 60, .8); border-radius: 18px; padding: 7px 14px; font: inherit; font-size: 13px; cursor: pointer; }
    #liteBar button.primary { background: rgba(168, 98, 31, .9); border-color: #d98a3a; color: #fff; }
    #liteBar button:hover, #liteBar button:focus-visible { filter: brightness(1.2); outline: none; }
    #liteBar kbd { font: inherit; font-size: 11px; opacity: .75; border: 1px solid rgba(233,220,198,.4); border-radius: 3px; padding: 0 4px; margin-left: 4px; }`;
  document.head.append(st);
}
