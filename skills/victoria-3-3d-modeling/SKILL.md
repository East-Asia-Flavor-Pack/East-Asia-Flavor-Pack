---
name: victoria-3-3d-modeling
description: Victoria 3 동아시아 플레이버 팩의 옷·모자·훈장·소품 3D 모델을 새로 만들거나 형태를 고치고, 렌더 결과를 OpenCV로 검사할 때 쓴다. 참고 자료 치수, 골격 가중치와 체형별 메시, 텍스처 세 장, 게임용 .mesh 내보내기, 착용 시험 렌더, 살·머리카락 관통, 구멍, 떠 있는 부품, 수정 전후 윤곽 비교를 다룬다. 이미 있는 모델의 .asset·유전자·착용 조건·동작 연결만 고칠 때는 victoria-3-character-outfit을 쓴다. 3d modeling, blender, mesh, blend shape, skinning, texture, DDS, normal map, OpenCV, silhouette, render check, clipping
---

# 빅토리아 3 인물 3D 모델 제작과 검사

모드의 인물 모델은 파이썬으로 형상을 만들어 게임용 `.mesh`로 바로 내보낸다. Blender는 렌더와 검사, 편집용 파일에 쓴다. 이 스킬은 형상을 정하는 데서 시작해 게임에 넣을 파일이 검사를 통과할 때까지를 맡는다.

- `.asset` 등록, 유전자, 액세서리, 착용 조건, 동작 연결은 [인물 복장과 액세서리](../victoria-3-character-outfit/SKILL.md)로 넘긴다.
- 게임을 띄워 보는 확인은 [런타임 QA](../victoria-3-runtime-qa/SKILL.md)로 넘긴다. Blender 렌더는 게임의 셰이더와 조명, 인물마다 다른 DNA를 재현하지 않으므로 게임 화면 확인을 대신하지 못한다.
- 좌표, 가중치, 텍스처 채널, 내보내기는 [제작 자료](references/modeling.md), 검사 스크립트의 판정 방식과 기준값의 근거는 [렌더 검사](references/render-checks.md)에 있다.

지금 있는 도구는 모두 성인 남성 골격용이다. 여성복은 `Daewonsu/fitting.py`가 남성 몸만 읽어 착용 렌더와 관통 검사를 할 수 없다.

## 가져다 쓸 코드

경로는 `docs/art/` 기준이다. 복사하지 말고 불러온다. `build.py`류는 실행하면 게임용 메시와 텍스처를 덮어쓰므로, 그 옷을 다시 만들 때만 실행한다.

| 할 일 | 가져다 쓸 것 | 쓰는 방법과 주의 |
| --- | --- | --- |
| 가중치와 체형 여섯 가지 | `Daewonsu/coat/rig.py`의 `rig`, `attribute`, `SHAPES` | 정지 자세의 점을 넣으면 1900년 대례복에서 가중치와 체형별 이동량을 보간한다. 긴 옷자락과 소매 끝은 따로 다듬는다. |
| 옷 메시·에셋·DDS 저장 | `Daewonsu/coat/outfit_io.py`의 `save_mesh`, `save_parts`, `save_dds`, `basis` | 기본 메시와 체형 메시 여섯 개를 같은 면·UV로 쓴다. 훈장처럼 여러 부품이 텍스처를 나눠 쓰면 `save_parts`를 쓴다. |
| 모자 메시 저장 | `Seonbi/headgear/build.py`의 `export` | 머리 골격과 `bn_h_skull` 고정의 예다. 체형 메시는 없다. |
| 옷 형상과 원단 | `Seonbi/robes/build.py`의 `Robe`, `Seonbi/robes/fabric.py` | 단면표, 격자, 관, 주름, 소매를 이어 붙이는 예다. |
| 기존 메시를 줄이거나 봉합 | `Gugunbok/fit_io.py`, `sleeves.py`, `shoulders.py` | 메시 일곱 개를 함께 고쳐 순서를 유지한다. 정점 번호와 UV가 구군복 전용이다. |
| 바닐라 인물에 입히기 | `Daewonsu/fitting.py`의 `PARTS`, `fitted`, `Surface` | `PARTS`를 새 메시로 바꾸면 자세와 체형, 몸 축소를 적용한 좌표를 돌려준다. |
| 대기 동작 읽기 | `Daewonsu/poses.py` | `.anim`과 골격을 읽어 뼈마다 변환을 돌려준다. |
| 사진 같은 착용 렌더 | `Seonbi/studio.py`의 `studio`, `fabric`, `geometry`, `frame`과 `Seonbi/try_on.py`의 `character_material` | 게임 텍스처 채널을 Blender 재질로 푼다. `Gugunbok/try_on.py`가 가져다 쓴 예다. |
| 살 관통의 기하 검사 | `Seonbi/robes/check_fit.py`의 `leaks`, `Gugunbok/check_fit.py` | 앞의 것은 옷에 매이지 않는다. 뒤의 것은 소매 입구를 구군복 UV로 찾는다. |
| 모자 교차 검사 | `Seonbi/headgear/check_fit.py` | 두상 여섯 가지와 머리카락, 대기 동작을 검사하는 예다. 모자 번호가 본문에 적혀 있다. |

## 작업 순서와 합격 기준

1. **치수를 먼저 적는다.** 유물 설명과 사진에서 높이 대비 폭, 깃·소매·밑단의 위치 같은 비례를 숫자로 적는다. 근거가 부족한 비례나 형태는 ‘추정’이라고 적는다. 바닐라에서 가장 비슷한 옷을 골라 같은 높이의 단면 폭을 잰다. 조선 남성복의 측정값은 [선비 자료](../../docs/art/Seonbi/README.md)에 있다. 외부 모델은 재배포 조건을 확인하지 못하면 형태 참고로만 쓰고 메시에 넣지 않는다.
   - 합격: 만들 옷의 목표 치수표와 출처가 있고, 바닐라와 다르게 할 곳의 이유가 적혀 있다.
2. **단색 형상부터 끝낸다.** 정지 자세에서 형상을 만들고 장식과 재질은 미룬다. 카메라와 배율을 고정한 여러 시점의 마스크를 찍어 참고 윤곽과 수치로 견준다. 차이가 난 원인을 찾아 생성 코드를 고치고 같은 카메라로 다시 찍는다.
   - 합격: `compare_reference.py`가 통과하거나, 남은 차이가 1단계에서 정한 의도와 같다.
3. **골격과 체형을 붙인다.** `rig`로 옮긴 가중치를 겨드랑이, 팔꿈치, 손목, 허벅지에서 다듬는다. 정점을 더하거나 지우면 일곱 메시를 함께 다시 쓴다.
   - 합격: `check_meshes.py`가 통과한다.
4. **관통과 교차를 검사한다.** 기하 검사로 기본형, `gaunt` 1.0, `fat` 0.45의 대기 동작 17개를 처음·중간·끝 프레임에서 본다. 이어서 이미지 검사로 화면에 드러난 살과 구멍, 떠 있는 부품을 본다.
   - 합격: `leaks`가 0건이고 모자와 두상·머리카락이 교차하지 않으며 `check_masks.py`가 통과한다. 옷 속에 가려진 교차와 손목·안감의 접촉은 허용한다.
5. **텍스처를 입힌다.** 색상, 노멀, 재질 DDS를 게임 채널 배치로 쓴다.
   - 합격: `check_textures.py`가 통과한다.
6. **사람이 본다.** 착용 렌더를 정면, 옆, 뒤, 손 모은 자세, 팔 든 자세로 찍어 직접 연다. 검사가 남긴 표시 이미지도 통과 여부와 관계없이 연다. 천의 당김, 주름 방향, 무늬의 늘어짐, 재질감은 스크립트가 판정하지 못한다.
   - 합격: 이상한 곳이 없거나, 남긴 곳과 이유를 그 옷의 README에 적었다.
7. **쓰지 않은 시점으로 다시 확인한다.** 2~6단계에서 보며 고친 각도와 다른 시점을 하나 이상 찍는다.
   - 합격: 새 시점에서도 4단계의 이미지 검사가 통과한다.
8. **편집용 파일과 기록을 남긴다.** `docs/art/<이름>`에 생성 스크립트, README, 필요하면 `.blend`나 GLB를 둔다. Blender에서 고친 내용은 게임용 메시로 돌아가지 않는다고 README에 밝힌다. 바닐라 메시나 텍스처가 들어간 결과물은 넣지 않는다.

형상을 고칠 때마다 3~4단계를 다시 돌리고 `compare_renders.py`로 의도하지 않은 곳이 바뀌지 않았는지 본다.

## 명령

저장소 뿌리의 PowerShell에서 실행한다. `.py` 검사는 시스템 Python에 cv2, NumPy, Pillow가 있으면 된다. 마스크 렌더만 Blender에서 돈다. 출력은 저장소와 게임 폴더 밖에 둔다.

```powershell
$blender = 'E:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
$tools = 'skills/victoria-3-3d-modeling/scripts'
$coat = 'gfx/models/portraits/attachments/male_outfits/korean/seonbi/male_outfit_korean_dopo'
$hat = 'gfx/models/portraits/attachments/male_headgear/korean_lia/09/male_headgear_korean_eafp_09'
$out = Join-Path $env:TEMP ('v3-model-' + (Get-Date -Format yyyyMMddHHmmss))

# 메시와 텍스처 파일
python -B $tools/check_meshes.py "$coat.mesh" "$hat.mesh" --game $game --out "$out/meshes"
python -B $tools/check_textures.py (Split-Path $coat) (Split-Path $hat) --out "$out/textures"

# 수정 전 마스크. 메시를 고치기 전에 찍어 둔다.
& $blender -b --factory-startup --python-exit-code 2 -P $tools/render_masks.py -- "$out/before" --game $game --wear "coat=$coat" "helmet=$hat" --samples idle1_1:0 idle4_1:150
python -B $tools/check_masks.py "$out/before" "$out/before-check"

# 수정 후 마스크. --camera가 시점과 배율을 그대로 쓴다.
& $blender -b --factory-startup --python-exit-code 2 -P $tools/render_masks.py -- "$out/after" --camera "$out/before" --game $game --wear "coat=$coat" "helmet=$hat" --samples idle1_1:0 idle4_1:150
python -B $tools/compare_renders.py "$out/before" "$out/after" "$out/diff" --allow-part helmet --allow-height 90 115

# 고칠 때 보지 않은 시점
& $blender -b --factory-startup --python-exit-code 2 -P $tools/render_masks.py -- "$out/unseen" --game $game --wear "coat=$coat" "helmet=$hat" --samples idle8_1:150 --views 20 110 200 290 30:35
python -B $tools/check_masks.py "$out/unseen" "$out/unseen-check"

# 참고 이미지. 이 예는 도포와 구군복 도안이라 실패(종료 코드 1)가 맞다.
python -B $tools/compare_reference.py "$out/before" "$out/reference" --pair idle1_1_000_a000_e03=docs/art/Gugunbok/Gugunbok_Front.png --segment rect --rect 230 110 860 1860
```

종료 코드는 0이 통과, 1이 실패, 2가 실행 오류다. `render_masks.py`는 0과 2만 낸다. 검사마다 출력 폴더에 표시 이미지와 `<스크립트 이름>.json`을 남긴다. 2가 나오면 옷을 판정한 것이 아니므로 인수와 파일부터 고친다.

기하 검사는 각 옷의 README에 있는 명령을 쓴다. 선비 옷은 아래와 같다.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/robes/check_fit.py -- $game
```

`--all`을 붙이면 대기 동작 17개를 모두 돈다. 전립과 등채 검사 결과는 [손 소품 자료](../victoria-3-character-outfit/references/hand-props.md)의 ‘전립과 등채를 고친 뒤’ 표로 읽는다.

## 무엇이 무엇을 잡는가

| 검사 | 잡는 것 | 놓치는 것 |
| --- | --- | --- |
| 기하 `leaks`, 교차 검사 | 많은 동작과 체형에서 몸 정점과 교차 삼각형이 밖에서 보이는지, 모자와 머리가 닿는지 | 정점 사이로 벌어진 좁은 틈, 뒷면이 잘려 비는 곳, 떨어진 부품, 윤곽의 아름다움 |
| 이미지 `check_masks.py` | 찍은 시점에 실제로 드러난 살과 머리카락, 구멍, 뒷면만 있는 곳, 떨어진 부품 | 찍지 않은 시점과 프레임, 손과 옷의 교차, 옷끼리의 교차, 몸 앞에 겹쳐 떠 있는 부품 |
| 이미지 `compare_renders.py` | 전후 윤곽 거리, 높이별 폭, 앞뒤로 움직인 면, 바뀐 부품 경계 | 색과 재질의 변화, 가려진 안쪽 면 |
| 이미지 `compare_reference.py` | 같은 방향에서 본 바깥 윤곽과 비례의 차이 | 실제 크기, 원근과 자세 차이, 윤곽 안쪽의 재단선과 장식 |
| `check_textures.py` | 크기, 형식, 밉맵, 알파와 셰이더의 짝, 노멀 채널 배치 | 색의 고증, UV 늘어짐, 노멀 Y가 뒤집혔는지 |

1900년 대례복은 `idle1_1` 첫 프레임에서 앞섶과 셔츠 사이의 약 5mm 틈으로 몸통이 보인다. 마스크 검사는 정면 한가운데의 이 틈을 5.0cm²로 짚는다. `leaks`는 9cm쯤 옆의 여섯 점을 내고 정면의 틈은 짚지 못한다. 반대로 `leaks`가 도는 많은 동작을 모두 마스크로 찍기는 어렵다. 그래서 두 검사를 함께 돌린다.
