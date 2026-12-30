# 대한제국 황제의 대원수 예복

[Blender 편집 파일](Daewonsu.blend) · [전신 미리보기](Daewonsu_Full.png) · [기본 자세](Daewonsu_Portrait.png) · [통합 3D 모델](Daewonsu.glb) · [예모 확대 보기](headgear/Daewonsu_Yemo.png)

![대원수 예복의 상반신](Daewonsu_Fitted.png)

## 착용감과 색상

기본 자세에서 설치된 게임의 남성 몸통과 메이지 대례복을 수평으로 잘라 예복 단면과 비교했다. 게임 좌표 높이 108cm에서 대원수복의 허리 폭을 약 35.2cm에서 31.4cm로 줄이고 등판을 2.7cm 안쪽으로 옮겼다. 같은 높이에서 메이지 대례복의 폭은 약 31.0cm다. 이 수치는 모델의 단면 폭으로 실제 복식의 치수와는 다르다. 예모는 차양과 옆 장식을 포함한 폭을 21.86cm에서 20.02cm로 줄였다.

게임의 `gfx/portraits/portrait_modifiers/01_clothes.txt`에서 메이지 황제의 `male_coat_japanese_meiji_court_01`과 다이쇼 황제의 `male_coat_japanese_08_general`을 확인했다. 두 복식의 색상표를 기준으로 남흑색과 금색을 조정했다. 일본 황제의 색상표는 게임 안에서 원단 무늬, 명암과 합성된다. 대원수복은 원단과 자수의 음영을 직접 그려 넣고 아래 값을 바탕색으로 사용했다.

| 재질 | 메이지 황제 색상표 RGB | 다이쇼 황제 색상표 RGB | 대원수 예복 RGB |
| --- | --- | --- | --- |
| 상의 융 | 20, 20, 30 | 47, 42, 64 | 23, 23, 35 |
| 금사 | 192, 152, 84 | 208, 173, 87 | 192, 152, 84 |

대한제국의 붉은 깃과 소맷부리, 금척대훈장의 황색 대수와 홍색 가장자리는 유지했다. 융의 반사를 줄이고 견장·예모의 금속과 식대의 금실에는 서로 다른 거칠기를 적용했다. 일본 복식의 메시와 텍스처는 모드에 포함하지 않는다.

## Blender에서 다듬기

[Daewonsu.blend](Daewonsu.blend)는 Blender 4.5 LTS에서 만들었다. 게임용 메시와 같은 정점 순서를 유지하며 색상, 노멀, 거칠기와 금속성 맵을 파일 안에 담았다. GLB와 별도로 열 수 있다.

- `01  Tunic and trousers`를 선택하고 메시 데이터의 **Shape Keys**에서 체형을 바꾼다. 본체의 슬라이더를 움직이면 대수와 훈장, 식대와 예도도 따라간다. 각 체형은 다른 슬라이더를 0으로 두고 하나씩 확인했다.
- 자세를 바꿀 때는 `02  |  Pose`에서 `Portrait rig`를 보이게 하고 오버레이를 켠다. Blender용 골격은 게임의 몸통 관절 위치와 가중치를 읽어 구성했으며, 예모와 마네킹에는 머리뼈 하나만 사용한다. **Rest Position**으로 기본 자세를 볼 수 있다.
- F12로 상반신을 렌더링한다. 장면에 저장한 자세에서 기본형과 체형 6종의 양쪽 아래팔 소매를 식대·예도·술과 대조했을 때 교차하는 삼각형이 없었다. 팔을 더 안쪽으로 모으면 체형에 따라 허리 장식과 겹칠 수 있다.
- Blender에서 고친 내용은 게임에 자동으로 반영되지 않는다. 게임용 메시와 텍스처를 다시 만들 때는 아래의 부품별 제작 스크립트를 사용한다.

## 게임 적용

[착용 조건](../../../common/scripted_triggers/eafp_korea_clothes_triggers.txt)의 `eafp_korean_empire_daewonsu_trigger`는 대한제국 선포로 `KOR_korean_empire_declared`가 설정된 군주국의 현직 남성 군주를 판별한다. 황제가 바뀌어도 같은 조건을 사용한다. 황태자는 [원수 예복](../Wonsu/README.md)을 입는다. 섭정 직책만으로는 두 예복 모두 지급하지 않는다.

[예복 본체](../../../gfx/portraits/portrait_modifiers/eafp_clothes.txt), [액세서리](../../../gfx/portraits/portrait_modifiers/eafp_accessories.txt), [예모](../../../gfx/portraits/portrait_modifiers/eafp_headgear.txt), [기본 복식 해제](../../../gfx/portraits/portrait_modifiers/eafp_portrait_override.txt)에 같은 조건을 사용한다. 선포 전 조선 국왕의 복식과 선포 후 문관의 대례복은 각각 기존 조건을 따른다.

예모 착용 중에는 동아시아 머리 모양 목록의 `male_hair_european_04`를 지정한다. 예모의 `cap1`에 대응하는 메시가 투구 밖으로 튀어나오지 않도록 한 선택이다. 인물의 수염은 그대로 둔다.

## 액세서리 선택

[착용 설정](../../../gfx/portraits/portrait_modifiers/eafp_accessories.txt)의 `eafp_korean_daewonsu_accessories`가 황제에게 아래 열 가지를 함께 지급한다. 각 `accessory` 한 줄을 빼거나 다른 인물의 `dna_modifiers`에서 재사용할 수 있다. [착용 항목](../../../common/genes/eafp_genes_korean_flavor.txt)과 [엔티티 연결](../../../gfx/portraits/accessories/eafp_korean_acc.txt)은 부품마다 독립적이다. 모든 부품은 대원수 예복의 남성 체형에 맞춰 제작했다. 다른 옷과 조합할 때는 어깨, 가슴과 허리의 위치를 확인한다.

| 액세서리 | Blender에서 선택할 번호 | 착용 항목 | 착용 검사 옵션 이름 |
| --- | ---: | --- | --- |
| 대례견장 | 02 | `eafp_uniform_epaulettes` | `epaulettes` |
| 식서 | 03 | `eafp_uniform_aiguillette` | `aiguillette` |
| 금척대훈장 대수 | 04 | `eafp_uniform_sash` | `sash` |
| 금척대훈장 정장 | 05 | `eafp_uniform_badge` | `badge` |
| 금척대훈장 부장 | 06 | `eafp_uniform_star` | `star` |
| 고종 성수 50주년 기념장 | 07 | `eafp_uniform_jubilee_50` | `jubilee_50` |
| 고종 망육순·등극 40주년 기념장 | 08 | `eafp_uniform_jubilee_40` | `jubilee_40` |
| 식대 | 09 | `eafp_uniform_belts` | `belt` |
| 식대 술 장식 | 10 | `eafp_uniform_tassels` | `tassels` |
| 예도와 칼집, 도서 | 11 | `eafp_uniform_sword` | `sword` |

정장은 대수의 원형 매듭 아래에, 예도와 술 장식은 식대에 매단다. 대수를 뺄 때 정장을, 식대를 뺄 때 예도와 술 장식을 함께 빼면 지지하는 끈이 사라지는 문제를 피할 수 있다. 패용한 예도는 몸통의 자세를 따라가므로 손에 드는 소품과 별도로 사용한다.

Blender의 `01  |  Regalia`에서 각 부품을 선택하거나 눈 아이콘으로 숨긴다. 렌더에서 제외하려면 카메라 아이콘을 끈다. 착용 장면을 생성할 때는 `--without sword badge star jubilee_50 jubilee_40`을 붙이면 예도, 정장, 부장과 기념장 두 점을 제외할 수 있다.

## 게임 인물에 입혀 보기

[착용 장면 생성](try_on.py)은 설치된 Victoria 3에서 남성의 몸, 머리, 눈, 치아, 머리카락과 수염을 불러온다. [골격과 자세](poses.py), [체형과 의상](fitting.py)을 게임 메시의 정점 가중치에 따라 결합한다. 예복 착용 시 몸을 줄이는 네 가지 변형도 적용한다. 고종과 순종의 인물 정의에는 고정 DNA가 없어 동아시아 얼굴 변형 0.95, 콧수염 `asian_01`, 턱수염 `asian_02`를 예시로 사용했다. 저장 게임의 인물별 외모와 조명은 달라질 수 있다.

저장소 루트에서 Blender 4.5 이상으로 실행한다. `$game`은 설치된 게임의 `game` 폴더로 지정한다. 게임 파일을 사용하는 착용 장면과 이미지는 모드 폴더 밖에 저장한다. `--scene`은 첫 시점의 정적 장면을 `Fitting.blend`에 저장하며 같은 파일이 있으면 중단한다. 이 파일을 다시 열 때 인물 텍스처를 원래 게임 경로에서 읽는다.

```powershell
$game = "D:/SteamLibrary/steamapps/common/Victoria 3/game"
blender --background --factory-startup --python-exit-code 1 -P docs/art/Daewonsu/try_on.py -- $game "$env:TEMP/Daewonsu" --pose idle5_1 --scene --views portrait front side back
blender --background --factory-startup --python-exit-code 1 -P docs/art/Daewonsu/try_on.py -- $game "$env:TEMP/DaewonsuHands" --pose idle1_1 --views hip
blender --background --factory-startup --python-exit-code 1 -P docs/art/Daewonsu/check_fitting.py -- $game
blender --background --factory-startup --python-exit-code 1 -P docs/art/Daewonsu/check_fitting.py -- $game gaunt 1
blender --background --factory-startup --python-exit-code 1 -P docs/art/Daewonsu/check_fitting.py -- $game fat 0.45
```

[교차 검사](check_fitting.py)는 남성 대기 동작 17종의 처음·중간·마지막 프레임을 비교한다. 아래 수치는 부위별로 삼각형이 교차한 표본 수다. 상의 안에 접어 넣은 옷깃 밑단은 제외했다. 체형 변형의 크기는 게임의 `common/genes/01_genes_morph.txt`에 있는 남성 체형 설정을 참고했다.

| 체형과 검사 시점 | 표본 수 | 머리와 예모 | 목과 옷깃 상단 | 손목과 소맷부리 | 손과 식대·예도·술 | 턱수염과 옷깃 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 기본형 최초 클리핑 보정 전 | 51 | 0 | 51 | 42 | 6 | 0 |
| 기본형 수정 후 | 51 | 0 | 0 | 0 | 0 | 0 |
| 마른 체형 1.0 수정 후 | 51 | 0 | 0 | 0 | 0 | 0 |
| 살찐 체형 0.45 수정 후 | 51 | 0 | 0 | 0 | 0 | 3 |

앞깃을 턱 아래로 낮추고 소맷부리가 손목을 따라 회전하도록 바꿨다. 예도는 손 뒤로 옮기고 술 장식의 각도와 길이를 조정했다. 두 손을 앞으로 모았을 때 식대가 손가락을 파고들지 않도록 상의, 대수와 식대의 허리 부분에 같은 체형 보정을 적용했다. 구두코와 뒤축을 닫고 바짓단에는 안감을 넣었다.

체격이 큰 표본의 `idle3_2`, `idle5_2`, `idle6_2` 중간에 턱수염 일부가 깃에 걸친다. 수염이 깃 위로 내려오는 모습을 유지했다. 다른 수염 길이와 얼굴 조합, 동작 사이의 모든 프레임, 게임 클라이언트의 최종 표시는 검사 범위에 포함되지 않는다.

## 복식과 참고 자료

[한국복식학회의 고종 사진 연구](https://kjournal.co.kr/_common/do.php?a=full&aidx=18234&b=12&bidx=1544)와 국립고궁박물관 소장 사진을 참고했다. 1901년과 1902년의 기념장을 함께 달아 1902년 가을 이후의 모습을 상정했다. 게임에서는 선포 연도와 관계없이 이 구성을 바로 착용한다. 외부의 3D 자료는 비례와 형태를 확인하는 데 사용했다. 배포용 메시와 텍스처는 직접 제작했다.

| 구성 | 표현한 특징 | 기본형 삼각형 수 |
| --- | --- | ---: |
| [예복 본체](coat/README.md) | 검은 늑골복, 매듭단추 다섯 개, 양 소매의 금사 수장 열한 줄, 바지와 구두 | 28,276 |
| [어깨와 가슴 장식](decorations/README.md) | 대례견장, 식서, 금척대훈장의 대수·정장·부장과 기념장 두 점 | 22,763 |
| [허리 장식과 예도](belt.py) | 식대의 금선 세 줄, 술 장식, 칼집과 손잡이, 도서 | 16,516 |
| [예모](headgear/README.md) | 이화와 가지, 새 모양의 꼭대기 장식, 금속 차양과 목가리개 | 21,212 |

허리 부분은 한국학중앙연구원의 [식대](https://dh.aks.ac.kr/hanyang2/wiki/index.php/대한제국_대원수예복_식대), [예도](https://dh.aks.ac.kr/hanyang2/wiki/index.php/대한제국_대원수예복_예도), [도서](https://dh.aks.ac.kr/hanyang2/wiki/index.php/대한제국_대원수예복_도서)를 참고했다. 칼의 길이와 각도, 술의 위치는 게임의 체형과 팔 동작을 고려해 조정했다. 식대는 몸통과 함께 변형되며, 예도와 술은 허리 위치를 따라가면서 원래 형태를 유지한다.

식대의 직조 무늬를 허리 둘레에 여덟 번 반복해 금선과 재봉선이 늘어지는 것을 줄였다. 예도의 손잡이에는 꼬아 감은 금속선과 새김 장식을 넣었다. 대수가 왼쪽 허리를 감싸는 부분에는 안감을 덧대어 옆에서 보이는 틈을 줄였다.

## 다시 만들기

저장소 루트에서 아래 명령을 실행한다. Python 3.10 이상, NumPy, Pillow, NVIDIA Texture Tools의 `nvcompress`가 필요하다. 실행 파일은 PATH 또는 `NVCOMPRESS`로 지정한다. 본체와 부속품은 기존 [칙임관 대례복](../Daeryebok/README.md)의 골격 및 체형 데이터를 공유한다.

```powershell
python -B docs/art/Daewonsu/coat/build.py
python -B docs/art/Daewonsu/decorations/build.py
python -B docs/art/Daewonsu/belt.py
python -B docs/art/Daewonsu/headgear/build.py
python -B docs/art/Daewonsu/assemble.py
blender --background --factory-startup --python-exit-code 1 -P docs/art/Daewonsu/render.py
blender --background --factory-startup --python-exit-code 1 -P docs/art/Daewonsu/studio.py -- docs/art/Daewonsu/Daewonsu_New.blend --proof
```

[조립 스크립트](assemble.py)는 본체와 예모, 액세서리 열 가지를 각각 별도 메시로 담은 미터 단위의 정적 GLB를 만든다. 어깨·가슴 장식 일곱 가지와 허리 장식 세 가지가 그룹별로 텍스처를 공유한다. 본체와 예모까지 합쳐 재질 4개와 DDS 12장을 쓴다. [기본 자세 렌더링](render.py)은 예모 위치를 가늠하기 위한 마네킹을 추가한다. [편집 파일 생성](studio.py)은 체형과 골격을 연결해 새 경로에 저장한다. 기존 편집본을 보존하도록 출력 파일이 이미 있으면 중단한다. `--proof`를 붙이면 출력 폴더에 `Daewonsu_Fitted.png`도 렌더링한다. 게임에서는 실제 인물의 머리 골격과 자세, 조명에 따라 보이는 모습이 달라진다.
