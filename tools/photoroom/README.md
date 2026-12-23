# 2D 모드의 방 사진 만들기 (Blender)

앱의 방을 Blender(Cycles)로 옮겨 빛을 실제처럼 계산한 사진과, 연소를 계산한 불꽃 동영상을 만듭니다. 결과는 `public/lite/room-reading-*`. 앱을 쓰는 데는 이 폴더가 필요 없고, 방의 모양을 바꿨을 때만 다시 돌립니다.

준비: Python 3.13 에 `bpy==5.3.1 numpy scipy numba pillow OpenEXR`, 그리고 `ffmpeg` 와 책등 글씨에 쓰는 글꼴(DejaVu, FreeFont, Liberation). 그래픽카드 없이 돕니다(4코어에서 방 한 시간 남짓, 불꽃 30분 안팎). 큰 중간 파일은 `work/`(저장소에 넣지 않음, 환경 변수 `PHOTOROOM` 으로 옮길 수 있고, 그때는 아래 명령의 `work/` 도 그 폴더로 바꿔 씀).

```
npm run dev -- --port 5330                                   # 다른 터미널
node tools/photoroom/export.mjs                              # 앱의 방 → work/room.json, room.bin, tex/
cd tools/photoroom && mkdir -p work/out/fire
python loop.py --h .006 --warm 1.4 --sec 20 --seed 3 --pow .82 --fields work/out/fire --out work/out/loop    # 불 20초(1.2배로 빨리 틀어 15초 동영상이 된다)
python field.py work/out/fire work/out/mean.npz 0 600 20     # 평균 불: 방을 비추는 등불 자리
python build.py --w 960 --h 540 --spp 40 --flame work/out/mean.npz --depth 2 --out work/out/test             # 작은 시험
python build.py --w 2560 --h 1440 --spp 120 --rug 400000 --flame work/out/mean.npz --depth 2 --out work/out/G
python remarch.py work/out/fire work/out/loop.json work/out/G 2560 1440 work/out/movie                       # 앞에 놓인 것에 가려진 불꽃 동영상
python layers.py work/out/G work/out/movie work/out/layers key=.045 adapt=.38 sky=.22 fire=.55 lamp=.55 skysat=.6 flame=.08 veil=.08 hue=.42 grain=.010
python pack.py work/out/layers ../..                         # → public/lite
node ../lite-check.mjs
```

| 파일 | 하는 일 |
| --- | --- |
| `build.py`, `lib.py` | 방 다시 짓기: 돌·판자·장작·양탄자 털·창밖 숲을 하나씩 만들고 재질을 입혀 계산. 불·등불·촛불·하늘빛을 따로 남긴다 |
| `masonry.py` | 굴뚝·화덕의 돌과 줄눈, 내화벽돌, 숯불의 모양. `build.py`가 불러 쓴다 |
| `outside.py` | 창밖: 눈 덮인 가문비나무(가지·잔가지·바늘잎·눈을 따로)와 유리창 성에 |
| `timber.py` | 벽·바닥·천장·책장 나무판: 판자마다 나이테·옹이·갈라짐을 계산해 한 장(가로 3.07m, 픽셀당 0.75mm)에 모은다. 처음 한 번만 만들고 `work/tex/` 에 둔다 |
| `paint.py` | 벽난로 위 유화(붓질과 물감 두께까지)와 책등 48가지를 한 번 만들어 `work/tex/` 에 둔다 |
| `boards.py` | 나무판 사진에서 이음매 없는 구간만 이어 4m 판자 24장을 만든다(벽난로 선반에 쓴다) |
| `view.py` | 카메라: 의자 자리의 눈에서 수평으로 보고 렌즈만 옮겨, 벽난로와 창틀이 기울지 않게 한다. 사진 위의 자리 계산도 여기서 |
| `loop.py`, `march.py`, `field.py`, `remarch.py` | 불꽃: 공기 흐름과 연소를 3차원 격자로 계산하고 의자 자리에서 찍는다 |
| `den.py` | bpy 에 들어 있는 잡음 제거기(Open Image Denoise)를 빛마다 따로 부른다 |
| `develop.py` | 계산한 빛을 눈에 보이는 밝기와 색으로 바꾼다(노출, 눈의 적응, 번짐, 필름 곡선) |
| `crop.py`, `look.py` | 시험용: 큰 그림의 한 조각만 또렷하게 보기, 불꽃 한 장면을 사진에 얹어 보기 |
| `layers.py`, `pack.py` | 불 세기별 사진 석 장, 검은 바탕의 불꽃 동영상, 읽을 때 까는 흐린 사진, 설명 파일 |
| `art/` | 앱의 작은 액자 그림 둘을 옛 사진처럼 다시 그린 것(벽난로 위 큰 그림은 `paint.py`) |

재질 사진은 앱과 같은 `public/textures`(ambientCG, CC0)를 씁니다.
