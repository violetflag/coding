# 2D 저사양 모드 (0.6.0, 1단계)

설정 > 그래픽 > **방을 그리는 방식**에서 "2D 저사양"을 고르면 화면을 다시 불러와 2D 로 켭니다. 고른 값은 `localStorage['nanro.render']`에 저장되고, 주소 옵션 `?mode=2d` / `?mode=3d` 가 그보다 앞섭니다(시험용).

## 어떻게 가벼운가

- `src/main.js` 는 고른 쪽 하나만 불러옵니다. 2D 로 켜면 three.js, WebGPU, 불 시뮬레이션 코드(`app3d.js`, `fireLayer.js`)를 아예 읽지 않습니다.
- 방은 3D 방을 읽기 의자에 앉은 눈 자리에서 찍어 둔 사진입니다(`public/lite/room-reading.webp`). 화구 구멍은 투명하게 뚫려 있고, 그 아래에 불을 둡니다. 앞에 놓인 장작 더미와 화로 턱은 사진 그대로 불을 가립니다.
- 불은 미리 만든 초고화질 불 동영상(3D 모드에서 만든 것, 눈 자리가 3cm 안으로 같을 때)을 그대로 틀고, 없으면 2D 캔버스에 그린 불꽃을 씁니다. 동영상의 네 귀퉁이는 사진을 찍을 때 저장한 카메라 행렬로 사진 위에 놓습니다.
- 불빛 일렁임은 사진 위에 겹친 층의 투명도만 바꿉니다(초당 15/30/60번 중 고름, 기본 30).
- 책을 펼치면 방을 미리 흐리게 만든 작은 사진(`room-reading-soft.jpg`)으로 바꾸고 화실 속 불은 그리지 않습니다(설정에서 끌 수 있음).
- 책은 리더가 그린 쪽 캔버스를 그대로 화면에 올립니다. 넘김은 종이 한 장을 CSS 로 접습니다.

## 2D 에 없는 것

걷기와 둘러보기, 문밖 마당, 가구 옮기기, 시간과 날씨에 따라 바뀌는 창밖(사진은 맑은 겨울밤 9시), 스탠드와 촛불 켜고 끄기, 손과 무릎. 3D 모드에는 그대로 있습니다.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `src/main.js` | 진입점. 3D / 2D 가운데 하나만 불러온다 |
| `src/mode.js` | 고른 방식 읽기와 바꾸기 |
| `src/app3d.js` | 지금까지의 3D 방(예전 `main.js`) |
| `src/lite/app2d.js` | 2D 화면: 시작 화면, 서재·리더·메모장·설정·소리 잇기, 키와 마우스 |
| `src/lite/room2d.js` | 사진, 불 동영상, 2D 불꽃, 불빛 층 |
| `src/lite/book2d.js` | 평평한 2D 책(3D 책과 같은 꼴로 리더에 끼운다) |
| `src/lite/hearth2d.js` | 장작과 잠들기(3D 와 같은 저장 값) |
| `src/fire/bakedFiles.js` | 미리 만든 불 파일 읽기(three 없이) |
| `tools/lite-photo.mjs` | 방 사진 다시 찍기 |
| `tools/lite-check.mjs` | 2D 흐름 시험과 스크린샷 |

## 사진 다시 찍기

방의 모양(가구, 벽, 텍스처)이 바뀌면 사진을 다시 찍어야 2D 에도 반영됩니다.

```
npm run dev -- --port 5330          # 다른 터미널
node tools/lite-photo.mjs           # 서버(GPU 없음)에서는 1분쯤. PC 에서 찍으면 더 곱다
```

`public/lite/room-reading.png`(원본, 저장소에 넣지 않음), `room-reading.webp`, `room-reading-soft.jpg`, `room-reading.json` 이 생깁니다.

## 시험

```
node tools/sample-epub.mjs          # 견본 책
node tools/lite-check.mjs           # 2D 흐름 14가지와 스크린샷(shots/lite-*.png)
node tools/flow.mjs                 # 3D 흐름(바뀌지 않았는지)
```
