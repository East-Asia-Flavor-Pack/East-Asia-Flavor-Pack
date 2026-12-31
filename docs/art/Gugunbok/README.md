# 조선 장교 구군복 착용 검사

게임은 `gfx/models/portraits/attachments/male_outfits/korean/gugunbok`의 기본 메시와 체형별 메시 6개, DDS 3장을 쓴다. 이 폴더의 `build.py`와 기존 Blender·GLB·PNG 파일은 콘셉트 자료다. Blender에서 편집해도 게임용 파일에는 반영되지 않는다.

## 게임에서 구군복을 입는 인물

대한제국 선포와 서구화 이전에 한국 문화의 성인 남성 장군·제독과 군부 소속 정치인이 대상이다. 자국 군주와 대원군은 제외한다. 정부에 참여한 이해집단의 지도자로 단령을 입는 인물은 지휘관을 겸해도 단령이 우선한다. 주민의 병사·장교 초상에는 이 조건을 쓰지 않는다.

1. [착용 조건](../../../common/scripted_triggers/eafp_korea_clothes_triggers.txt)의 `eafp_joseon_general_clothes_trigger`가 인물의 문화, 직책과 소속국의 상태를 검사한다.
2. [복장 후보](../../../gfx/portraits/portrait_modifiers/eafp_clothes.txt)의 `eafp_korean_general_clothes`가 [유전자 목록](../../../common/genes/eafp_genes_accessories_clothes.txt)의 `eafp_korean_general_outfits`(번호 102)에서 `male_outfit_korean_gugunbok`을 이름으로 지정한다. 목록에 옷이 늘어나도 이 후보에서 입는 옷은 바뀌지 않는다.
3. [액세서리](../../../gfx/portraits/accessories/eafp_clothes.txt)는 몸통 자세를 따르는 [구군복 엔티티](../../../gfx/models/portraits/attachments/male_outfits/korean/gugunbok/male_outfit_korean_gugunbok.asset)를 부른다. 이 엔티티가 몸의 여섯 체형 속성을 각각 같은 이름의 체형 메시와 연결한다.
4. [기본 복식 제거](../../../gfx/portraits/portrait_modifiers/eafp_portrait_override.txt)에서 바닐라 옷과 모자를 비운다. [전립](../../../gfx/portraits/portrait_modifiers/eafp_headgear.txt)과 [등채 동작](../../../gfx/portraits/portrait_animations/zz_eafp_deungchae.txt)은 기존 조건을 공유한다.

게임 화면에서는 모드를 켜고 1836년 조선으로 시작해 육군 부대에 배치된 장군과 해군 제독의 인물창을 연다. 전복과 붉은 소매, 허리 전대, 전립을 확인한다. 등채 동작에서는 왼손이 손잡이를 잡아야 한다. 군주와 김유근의 인물창에서는 구군복을 입지 않는지 확인한다.

## 바닐라 조선 남성복과 비례 맞추기

설치된 Victoria 3의 `game/gfx/models/portraits/attachments/male_outfits/korean`에서 평복과 왕복을 비교했다. [선비 옷 검사](../Seonbi/robes/check_fit.py)의 `compare`와 같은 방식으로 기본 골격의 정지 자세에서 수평 단면의 좌우 폭을 쟀다. 단위는 게임 좌표의 cm다. 허리는 중심에서 좌우 23cm 안쪽만 재서 팔을 제외했다.

| 의상 | 어깨 Y=141 | 허리 Y=111 | 무릎 부근 Y=52 |
| --- | ---: | ---: | ---: |
| 바닐라 `01_low`와 `common_01` | 42.22 | 33.02 | 51.51 |
| 바닐라 `imperial_01` | 42.49 | 36.28 | 54.74 |
| 수정 전 구군복 `22b75c54` | 45.79 | 32.67 | 44.89 |
| 수정 후 구군복 | 42.54 | 33.00 | 51.49 |

어깨는 바닐라 두 재단의 폭을 참고하되 팔을 움직일 때 어깨 앞쪽이 드러나지 않도록 여유를 뒀다. 허리와 무릎은 평복의 폭에 맞췄다. 등채를 쥔 손이 보이도록 구군복의 짧은 소매를 유지하고 팔꿈치에 사선 주름을 잡았다. 소매 안감과 둥근 끝단은 [sleeves.py](sleeves.py)에서 함께 만든다.

전대는 감은 부분을 넓히고 [panels.py](panels.py)에서 늘어진 끝의 겉감과 안감을 이었다. 옆선은 몸을 비틀 때 천이 뒤집히던 삼각형의 대각선을 바꿨다. 뒤쪽 옷자락이 행전 바깥으로 오도록 여유를 주고, [footwear.py](footwear.py)에서 기존 신발의 윤곽을 따라 밑창과 갑피, 버선과 행전의 경계를 맞췄다. 각 경계의 양쪽은 같은 위치와 골격 가중치를 쓴다.

[cloth.py](cloth.py)는 전복 앞뒤를 구분해 UV를 다시 펴고 허리의 잔주름과 옷자락의 세로 주름, 바느질을 표현한다. 짙은 남색 전복의 꽃과 마름모 무늬, 붉은 소매와 황갈색 전대는 기존 구군복과 [정면 도안](Gugunbok_Front.png)을 참고한 디자인이다. 유물 실측이나 품계 구분에 따른 색상은 아니다. 바닐라 메시와 텍스처는 결과물에 넣지 않았다.

## 게임용 파일 다시 만들기

저장소 루트에서 Python, NumPy, Pillow, `nvcompress`로 실행한다. 압축기 위치는 환경 변수 `NVCOMPRESS`나 PATH로 지정할 수 있다. 원본은 `888d95d8`의 구군복 메시 7개다. 이미 수정한 메시를 입력으로 쓰지 않는다.

```powershell
$dir = 'gfx/models/portraits/attachments/male_outfits/korean/gugunbok'
$work = Join-Path $env:TEMP ('gugunbok-' + (Get-Date -Format yyyyMMddHHmmss))
New-Item -ItemType Directory -Path $work | Out-Null
$src = Join-Path $work 'src'
$dst = Join-Path $work 'fitted'
$old = Join-Path $work 'previous'
git archive --format=zip --output="$work/src.zip" "888d95d8:$dir"
Expand-Archive -LiteralPath "$work/src.zip" -DestinationPath $src
python -B docs/art/Gugunbok/fit_io.py $src $dst
Copy-Item "$dir/*.asset" -Destination $dst
git archive --format=zip --output="$work/previous.zip" "22b75c54:$dir"
Expand-Archive -LiteralPath "$work/previous.zip" -DestinationPath $old
```

`--meshes-only`는 재단을 시험할 때 DDS 생성을 건너뛴다. UV가 바뀌었으므로 게임에는 메시 7개와 새 DDS 3장을 함께 반영한다. 기존 `.asset`과 골격, 착용 조건을 그대로 쓴다. 비교 렌더에는 각 버전의 `.asset`과 DDS를 사용한다.

전립과 등채를 다시 만들 때만 아래 명령을 쓴다. 이때는 `888d95d8`의 해당 메시 두 개도 `$src`에 모아 둔다. 전립 스크립트는 모드의 전립 파일을 직접 갱신한다.

```powershell
python -B docs/art/Gugunbok/baton.py fit "$src/eafp_prop_deungchae.mesh" "$dst/eafp_prop_deungchae.mesh"
python -B docs/art/Gugunbok/jeonrip/build.py "$src/male_headgear_korean_eafp_04.mesh"
```

## 바닐라 모델로 검사

아래 명령은 모드에 반영된 메시를 읽는다. `$game`은 Victoria 3 설치 경로의 `game` 폴더, `$out`은 게임과 모드 밖의 새 미리보기 폴더다. Blender 4.5에서 실행했다. `check_fit.py`와 `try_on.py`에 `--folder $dst`를 붙이면 반영 전에 시험할 수 있다.

```powershell
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/check_fit.py -- $game --all --strict
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/check_fit.py -- $game --officer --strict
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/jeonrip/check_fit.py -- $game
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/baton.py -- check $game
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/try_on.py -- $game $out --scene --original $old --views officer comparison detail heels poses reverse rest cuffs builds
```

- `--all`은 바닐라 대기 동작의 처음, 중간, 끝을 6체형으로 검사한다. `--officer`는 장교의 등채 동작 두 개를 15프레임 간격으로 검사하고 중간과 끝도 포함한다.
- `--strict`는 소매 입구 외에 옷이나 신발을 뚫고 보이는 피부가 있으면 실패한다. 손과 옷의 교차는 별도 집계한다. 팔짱 동작인 `idle8`에서는 손이 반대쪽 소매와 겹칠 수 있다. 장교의 등채 동작은 `idle2`를 사용한다.
- 전립 검사는 머리, 모자용 머리카락, 옷과의 교차를 확인한다. 등채 검사는 기본 체형에서 왼손이 등채를 놓치거나 다른 부위가 등채와 겹치는지 매 프레임 확인한다.
- `Officer.blend`는 바닐라 모델에 복장을 입힌 한 자세를 저장한다. 미리보기의 조명과 재질은 Blender용이며 게임 화면과 차이가 있을 수 있다.
- `comparison`과 `detail`은 정면과 측면, `heels`는 뒤쪽 옷자락과 발목을 확대해 비교한다. 각 쌍에서 왼쪽이 수정 전, 오른쪽이 수정 후다.

## 수정 후 검사 결과

- 7개 메시가 정점 20,860개와 삼각형 38,832개, UV를 공유한다. `check_meshes.py`와 `check_textures.py`를 통과했다. DDS 세 장은 2048×2048 BC3, 밉맵 12단계다. 원본에서 재생성한 메시 7개와 DDS 3개의 SHA-256 값이 반영한 파일과 모두 일치했다.
- 6체형의 대기 동작 17종 306개 표본과 등채 자세 258개 표본에서 소매 입구 밖으로 피부가 드러난 경우는 0건이다. 손과 다른 부위의 교차는 팔짱 자세인 `idle8_1`과 `idle8_2`에서 각 18개 표본에만 나타났다. 등채 동작 두 개의 591프레임에서 손잡이를 놓치거나 다른 부위와 겹친 경우는 없었다.
- `idle1_1:0`, `idle2_1:150`, `idle4_1:150`, `idle6_1:150`을 9방향에서 찍고, `idle8_1:150`과 `idle7_2:150`은 20°, 110°, 200°, 290°와 위에서 35° 내려다본 30° 방향에서 검사했다. 46장 모두 `check_masks.py`를 통과했다. 전립에만 안쪽 면 경고가 남았다. 전립과 머리·머리카락·옷의 교차는 3체형 153개 표본에서 0건이었다.
- 같은 카메라로 비교한 36장에서 신발부터 어깨까지 수정한 높이 범위(Y=-1~152cm) 밖의 윤곽 변화는 없었다. `common_01`과 옷만 겹친 정면·측면·후면의 윤곽 일치도(IoU)는 각각 0.802→0.833, 0.752→0.788, 0.815→0.848이다. 짧은 소매와 행전, 신발을 유지해 평복과 전체 윤곽이 일치하는지 보는 `compare_reference.py`의 기본 기준(최소 IoU 0.93)에는 미달한다. 게임 내 초상은 미확인이다.

## 게임에서 확인한 범위

Victoria 3 1.15.3(`95a042d0b25`)에서 수정 전(`a3444b5b`)과 수정 후의 게임 파일을 각각 격리된 사용자 폴더로 실행했다. 두 실행 모두 조선의 1836년 시작 인물을 대상으로 별도 시험 모드에서 `c:KOR`의 `any_scope_character`를 순회했다. 해당 인물을 `save_temporary_scope_as = character`로 지정하고 실제 복장 조건을 평가했다.

| 1836년 1월 2일의 검사 대상 | 기대한 구군복 조건 | 수정 전 | 수정 후 |
| --- | --- | --- | --- |
| 육군 장군 중 한 명 이상 | 참 | 통과 | 통과 |
| 해군 제독 중 한 명 이상 | 참 | 통과 | 통과 |
| 조선 군주 | 거짓 | 통과 | 통과 |
| 김유근 | 거짓 | 통과 | 통과 |

두 실행 모두 1836년 1월 6일에 도달하고 종료 코드 0으로 끝났다. 수정 후 `debug.log`에서 구군복·전립·등채 메시의 로딩을 확인했다. 전체 오류 로그 검사는 두 번 모두 실패했다. `error.log`의 시각을 제외한 550종의 메시지와 발생 횟수(총 1,371건)는 일치했다. `error.log`와 `game.log`에는 구군복 관련 오류가 없었다. 그래픽을 끈 실행이며 DLC가 연결되지 않아 실제 초상 표시와 DLC 조합은 검증하지 못했다.
