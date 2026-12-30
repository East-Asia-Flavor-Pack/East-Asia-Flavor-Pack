# 인물 모델 제작 자료

경로는 따로 적지 않으면 `docs/art/` 기준이다. `game/`은 빅토리아 3 1.15.3의 `game` 폴더다.

## 좌표와 단위

| 자리 | 단위 | 위 | 정면 | 비고 |
| --- | --- | --- | --- | --- |
| 게임용 `.mesh` | cm | +Y | -Z | +X가 착용자의 왼쪽이다. `Daewonsu/coat/form.py`와 같다. |
| Blender | m | +Z | -Y | 게임 좌표의 `[x, z, y] * 0.01`이다. 축을 맞바꾸므로 삼각형 순서를 뒤집는다. |
| GLB | m | +Y | +Z | `[x, y, -z] * 0.01`이고 역시 삼각형 순서를 뒤집는다. `Daewonsu/assemble.py`가 쓰는 변환이다. |

- 몸통 부착물은 발바닥이 Y=0인 정지 자세 좌표를 쓴다. 모자는 머리 골격의 좌표를 쓴다. `assemble.py`는 모자를 몸 위에 놓을 때 `[0, 114.77, -5.89]`를 더한다. 이 값은 정지 자세에서만 맞으며, 자세를 준 위치는 `fitting.transform`으로 구한다.
- UV의 원점은 왼쪽 위다. Blender와 GLB 사이에서 V를 뒤집을지 확인한다.
- 면은 정점 순서의 외적이 바깥을 향해야 한다. `portrait.shader`는 머리카락 효과에만 뒷면 자르기를 끄는 `rasterizer_no_culling`을 지정한다. 옷은 뒷면이 잘리므로 소매 입구, 깃, 옷자락, 깃털처럼 양쪽이 보이는 곳에 안감이나 뒤집은 면을 넣는다. 사모에는 양옆 각의 반대쪽 면 156개를 더했다.

## 참고 자료와 바닐라 단면

1. 유물 설명, 사진, 도안마다 주소와 받은 날짜, 재배포 조건을 README에 적는다. 조건을 확인하지 못한 외부 GLB는 비례를 보는 데만 쓴다.
2. 사진에서 옷 높이를 100으로 놓고 어깨, 허리, 밑단의 폭과 소매 길이를 적는다. 원근이 큰 사진의 가장자리 값은 추정으로 표시한다.
3. 바닐라의 비슷한 옷을 같은 높이에서 자른다. `Seonbi/robes/check_fit.py`의 `compare`는 정지 자세의 Y=141(어깨), 111(허리), 52(무릎 부근) 폭과 `idle1_1` 첫 프레임의 Y=110 뒤끝을 잰다. 허리는 좌우 23cm 안쪽만 재 팔을 뺀다.
4. 바닐라 하·중류층과 학자 복식 두 벌은 어깨 42.22, 허리 33.02, 무릎 부근 51.51cm다. 선비 옷 세 벌은 어깨를 42.58cm로 맞췄다. 게임 모델의 단면 폭이라 실제 옷의 치수와는 다르다.
5. 모자는 Y=50(머리 좌표)에서 모자용 머리카락 `male_hair_european_04_cap1`의 폭 17.59cm를 기준으로 여유를 정한다. 기존 관의 치수는 `Seonbi/headgear/README.md`에 있다.

## 메시와 체형

- 기본 메시 하나와 `fat`, `gaunt`, `old`, `thick`, `thin`, `infant` 여섯 개를 쓴다. 파일 이름은 `<이름>.mesh`, `<이름>_bs_<체형>.mesh`다. 모자에는 체형 메시가 없다.
- 일곱 메시는 정점 수와 순서, 삼각형, UV가 같아야 한다. 게임이 정점 번호로 차이를 섞는다. 정점을 용접하거나 Blender에서 다시 내보내면 순서가 깨질 수 있으므로 생성 코드에서 함께 쓴다.
- `save_mesh`는 체형 메시에 위치, 법선, 접선을 새로 계산해 넣고 골격은 기본 메시에만 쓴다.
- 이 기준은 새 모델의 합격 기준이다. 바닐라 남성복 48벌을 같은 검사로 돌리면 6벌은 체형 메시의 면이나 UV가 기본과 다르고, 29벌은 가중치 합이 1에서 0.0001 넘게 벗어난다. 모드의 `01_low`도 면과 UV가 다르다. 기존 파일이 실패했다고 곧바로 고치지 않는다.
- 규모는 기존 옷을 참고한다. 대원수복은 삼각형 28,276개, 단령은 17,412개, 도포는 42,298개다.

## 골격 가중치

- 정점마다 뼈 네 개까지 쓴다. 가중치 합은 1이고 빈 칸은 번호 -1, 가중치 0이다.
- 옷은 `rig`가 돌려준 값을 바탕으로 삼는다. 원본 대례복과 재단이 다른 곳은 따로 준다. 선비 옷은 밑자락을 양쪽 다리뼈에 부드럽게 나누고, 소맷부리에 손목 쪽 가중치를 더했다.
- 단단한 장식은 한 덩어리로 움직여야 한다. 훈장과 예도는 `Daewonsu/decorations/build.py`와 `belt.py`처럼 체형 이동량에서 회전과 이동만 뽑아 쓴다.
- 모자는 `bn_h_skull`에 고정한다. 복건처럼 등에 늘어지는 천은 아래로 갈수록 `head_root`의 비중을 올린다.
- 입히기 전에 액세서리의 `set_tags`와 같은 몸 축소를 적용한다. 모드 옷은 `shrink_arms`, `shrink_legs`, `shrink_chest`, `shrink_belly`를 모두 쓴다. 일부만 쓰는 옷은 `render_masks.py --shrink arms chest`처럼 맞춘다.

## 텍스처 세 장

`game/../jomini/gfx/FX/jomini/portrait.shader`의 `PS_attachment`와 `game/../clausewitz/gfx/FX/cw/utility.fxh`의 `UnpackRRxGNormal`에서 확인한 배치다.

| 파일 | R | G | B | A |
| --- | --- | --- | --- | --- |
| `_diffuse.dds` | 색 | 색 | 색 | 불투명도. `alpha_to_coverage`가 붙은 셰이더에서 쓴다. |
| `_normal.dds` | 셰이더가 읽지 않는다. 바닐라는 G와 같은 값을 넣는다. | X | 읽지 않는다 | 뒤집은 Y (255 - Y) |
| `_properties.dds` | 부착물 셰이더가 1로 덮는다 | 스페큘러 | 금속성 | 거칠기 |

- 노멀의 Z는 셰이더가 X와 Y로 되살린다. 흔히 쓰는 RGB 노멀맵을 그대로 저장하면 A가 255가 되어 음영이 한쪽으로 쏠린다.
- `save_dds`는 `nvcompress -bc3`으로 밉맵까지 만든다. 색상에는 `-alpha`, 나머지에는 `-no-mip-gamma-correct`를 준다. 실행 파일은 환경 변수 `NVCOMPRESS`나 PATH에서 찾고, 없으면 이 PC의 Photoshop 2025 플러그인 경로를 쓴다.
- 새 옷은 2048×2048, 모자와 훈장은 1024×1024 BC3를 써 왔다. 밉맵은 1×1까지 각각 12단계와 11단계다.
- 말총처럼 비치는 재질이나 깃털, 자수 외곽에는 `portrait_attachment_alpha_to_coverage`를 쓴다. 나머지는 `portrait_attachment`를 쓴다. 무늬와 팔레트를 섞는 `_pattern` 셰이더는 [무늬와 팔레트](../../victoria-3-character-outfit/references/patterns.md)에서 다룬다.

## 내보내기

1. 새 폴더 `docs/art/<이름>/build.py`에서 `Daewonsu/coat`를 `sys.path`에 넣고 `rig`, `save_mesh`, `save_dds`를 불러온다. `Seonbi/robes/build.py`의 머리 부분과 끝의 실행 구간을 본으로 삼는다.
2. 처음에는 저장소 밖 폴더로 내보내 검사한다. 통과한 뒤 `gfx/models/portraits/attachments/` 아래의 새 폴더로 옮긴다.
3. `save_mesh`가 `.asset`도 함께 쓴다. 등록과 연결은 [새 의상 틀](../../victoria-3-character-outfit/references/new-outfit.md)을 따른다. 메시 안의 이름은 `<이름>Shape`, `.asset`의 `meshsettings` 이름도 같아야 한다.
4. 사람이 다듬을 파일이 필요하면 `Seonbi/studio.py`처럼 골격, 가중치, Shape Keys, DDS를 넣은 `.blend`를 만든다. 형태만 볼 때는 `Daewonsu/assemble.py`의 GLB로 충분하다. 두 스크립트의 출력에는 바닐라 자료가 없어 저장소에 둘 수 있다.

## 새 옷의 착용 렌더

`Seonbi/try_on.py`는 선비 옷 세 벌만 고를 수 있다. 새 옷은 부품 경로를 바꿔 불러온다. 아래 내용을 저장소 밖 `look.py`로 저장한다.

```python
"""blender -b --factory-startup --python-exit-code 2 -P look.py -- 저장소 GAME 옷 모자 그림.png [방위 [동작 [프레임]]]"""
import argparse
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
repo, game, coat, hat, out, *rest = sys.argv[sys.argv.index('--')+1:]
azimuth, pose, frame = (rest + ['0', 'idle1_1', '0'][len(rest):])[:3]
sys.path.insert(0, str(Path(repo).resolve()/'docs/art/Seonbi'))
import try_on

try_on.PARTS.update({'simui': Path(repo, coat).resolve(), '10': Path(repo, hat).resolve()})
scene = try_on.studio()
try_on.fit(argparse.Namespace(game=Path(game), pose=pose, frame=int(frame), shape=None, weight=1.,
                              shaved=True, hair='european_04_cap1'), 'simui', '10')
try_on.VIEWS['new'] = (float(azimuth), .958, 2.085, 1040, 1600, 16)
try_on.frame(scene, 'new')
scene.render.filepath = str(Path(out).resolve())
bpy.ops.render.render(write_still=True)
```

`VIEWS`의 값은 방위, 볼 높이(m), 화면에 담는 세로 길이(m), 가로·세로 픽셀, 샘플 수다. 상반신은 높이 1.406, 길이 1.135를 쓴다.
