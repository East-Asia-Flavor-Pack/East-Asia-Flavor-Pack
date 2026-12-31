# 대한제국 육군 참장 예복

[Blender 편집본](Chamjang.blend) · [재질 포함 GLB](Chamjang.glb) · [정면·측면·후면](Chamjang_Views.png) · [전신](Chamjang_Full.png) · [상반신](Chamjang_Fitted.png)

![흑색 융에 청색 깃과 소맷부리를 댄 참장 예복](Chamjang_Fitted.png)

## 게임에서 입는 인물

대한제국을 선포하면 군주제 아래에서 복무하는 성인 남성 육군 장군이 참장 예복과 대례견장, 예모를 함께 착용한다. 출신 문화와 임명 시점은 관계없다. 장군을 겸한 황제와 황태자는 각각 대원수복과 원수복을 유지한다. 제독이나 군부 정치인도 육군 장군을 겸해야 참장 예복을 입는다.

[착용 조건](../../../common/scripted_triggers/eafp_korea_clothes_triggers.txt)인 `eafp_korean_empire_chamjang_trigger`는 소속국의 선포 기록 `KOR_korean_empire_declared`와 인물의 `general` 직책을 확인한다. 서구화만으로는 발동하지 않는다. [본체](../../../gfx/portraits/portrait_modifiers/eafp_clothes.txt), [예모](../../../gfx/portraits/portrait_modifiers/eafp_headgear.txt), [견장](../../../gfx/portraits/portrait_modifiers/eafp_accessories.txt)과 [기본 복장 제거](../../../gfx/portraits/portrait_modifiers/eafp_portrait_override.txt)에 같은 조건을 쓴다.

## 복식과 계급 표식

- 앞판이 겹치는 상의에 이화문 단추를 좌우 일곱 개씩 달았다. 입령 양쪽의 별 세 개와 금실로 수놓은 정도기자 무늬는 장관급의 표식이다. 소매마다 인자형 수장 일곱 줄이 손목에서 위팔 쪽으로 길게 뻗는다.
- 대례견장의 타원형 머리에 교차하는 가지와 태극을 두고 좌우에 금색 별을 한 개씩 놓았다. 깃 가까이에서 솟았다가 어깨를 따라 내려오며, 양쪽에 금사 술이 37가닥씩 달린다.
- 예모는 검은 케피형 몸체에 청색 띠를 두르고, 앞쪽에 이화와 가지를 단 타원형 표장을 붙였다. 네 방향의 세로 금선은 각각 세 줄이다. 가로 금선은 제식상 일곱 줄이지만 [유물 해설](https://encykorea.aks.ac.kr/Article/E0079801)에 따라 여섯 줄로 만들었다. 정수리 이화와 표장의 세부 형태, 차양 각도와 염색 당시 색은 추정이다.

## 재단 기준

육군박물관이 소장한 [국가등록문화유산 참장 예복](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=4411105430300&ctptUid=13983497610515028704)의 전면, 양 측면, 배면 사진과 [한국민족문화대백과사전의 복식 해설](https://encykorea.aks.ac.kr/Article/E0079801)을 2026년 12월 31일에 확인했다. 사진과 외부 모델은 재배포하지 않는다.

청색 융으로 보아 회계관의 것으로 추정되는 1900년 제식 개정 이후 유물이다. 상의와 대례견장 두 점, 예모를 기준으로 했다. 식서나 훈장, 식대가 앞섶과 단추를 가리지 않도록 유물 전시 상태를 따랐다. 바지와 구두는 전신 초상화용으로 보완한 추정이다.

사진은 원근과 마네킹의 자세 때문에 대략적인 비례만 읽었다. 정면에서 깃 위부터 밑단까지를 100으로 놓았다. cm는 게임의 남성 정지 자세에 맞춘 설계값이다.

| 부위 | 사진에서 읽은 비례 또는 근거 | 목표 |
| --- | --- | --- |
| 상의 | 앞길이 100, 어깨 폭 약 45, 허리 폭 약 36, 밑단 폭 약 38 | 높이 약 80cm, 어깨 47.9cm, 허리 31.3cm, 밑단 45cm 안팎 |
| 앞여밈 | 위 단추 간격 약 22, 아래 간격 약 14, 허리 이음선은 위에서 약 63 | 가슴 좌우에 7개씩, 간격 17→11cm, 이음선 Y=102cm |
| 팔 | 어깨부터 손목까지 약 68, 청색 끝단 약 10 | 소맷부리 약 8cm, 위팔 쪽으로 길게 뻗는 수장 7줄과 뒤쪽 작은 단추 3개 |
| 대례견장 | 양쪽 술 끝을 이은 전체 폭 약 54, 술 길이 약 9 | 기존 장관용 어깨 받침 사용, 술 길이 약 7cm |
| 예모 | 해설의 케피형과 표장, 치수는 추정 | 머리 좌표 Y=50cm에서 머리카락 폭 17.54cm에 여유를 둔 폭 약 19cm, 높이 약 13cm |

설치된 메이지 대례복과 모드 원수복의 삼각형을 같은 높이에서 잘랐다. Y=141cm의 폭은 44.07cm와 47.91cm, Y=108cm에서 팔을 뺀 허리 폭은 31.07cm와 31.27cm였다. 견장과 소매가 맞도록 원수복 어깨 폭을 유지했다. 밑자락은 움직이는 두 다리를 가리도록 유물 사진보다 넓게 잡았다.

완성한 본체의 폭은 Y=141, 108, 73cm에서 각각 47.91, 31.27, 45.04cm다. 맨 위 단추 중심 사이는 18.79cm, 맨 아래는 11.21cm다. 예모는 차양과 옆 단추를 포함해 폭 20.64cm, 높이 13.76cm다. 예모의 안감은 6% 넓힌 시험 두상의 이마에 닿아 양옆을 최대 2.3mm 얇게 했다.

## 파일과 편집 방법

| 부품 | 정점 | 삼각형 | 색상·노멀·재질 DDS 한 장의 크기 |
| --- | ---: | ---: | ---: |
| [상의·바지·구두](../../../gfx/models/portraits/attachments/male_outfits/korean/chamjang/male_outfit_korean_chamjang.asset) | 14,693 | 26,464 | 2048×2048 |
| [대례견장 한 쌍](../../../gfx/models/portraits/attachments/male_outfits/korean/chamjang/male_accessory_korean_chamjang_epaulettes.asset) | 6,824 | 9,776 | 512×512 |
| [예모](../../../gfx/models/portraits/attachments/male_headgear/korean_lia/12/male_headgear_korean_eafp_12.asset) | 10,997 | 17,563 | 1024×1024 |

Blender 4.5에서 `01  Tunic and trousers`의 Shape Keys로 체형을 바꾸면 견장도 따라간다. 자세는 `02  |  Pose` 컬렉션의 `Portrait rig`를 표시한 뒤 조절한다. F12는 상반신을 렌더링한다. GLB는 기본 자세의 세 부품과 재질을 담은 정적 모델이다. 두 편집본에서 고친 내용은 게임용 메시로 자동 반영되지 않는다.

세 부품의 `.asset`에 각각 엔티티와 재질을 정의했다. 본체와 견장은 몸통 골격에 연결하고 여섯 체형 메시를 둔다. 예모는 머리 골격의 `bn_h_skull`에 고정한다. 초상화의 복장, 모자, 견장 유전자에 각각 108번, 209번, 2번 템플릿을 등록했다.

## 다시 만들기

저장소 뿌리에서 Python 3.10 이상, NumPy, OpenCV, Pillow, nvcompress와 Blender 4.5를 사용한다. [본체와 견장](uniform.py), [예모](kepi.py), [직물과 자수](fabric.py)는 기존 원수복 재단과 장식 도구를 불러온다. 사진과 게임 인체 자료는 제작 파일에 들어 있지 않다.

아래 명령은 임시 폴더에 새 사본을 생성한다. `--out`을 빼면 게임용 파일을 모드 경로에 다시 쓴다. `--pack-only --glb`로 기존 메시에서 GLB만 만들 수 있다. Blender 편집본과 인물 착용 장면은 모드 경로에 있는 메시를 읽으므로 같은 버전의 GLB와 함께 사용한다.

```powershell
$art = 'docs/art/Chamjang'
$tools = 'skills/victoria-3-3d-modeling/scripts'
$studio = 'docs/art/Daewonsu'
$blender = 'E:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
$game = 'D:/SteamLibrary/steamapps/common/Victoria 3/game'
$out = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('Chamjang-' + [guid]::NewGuid()))
python -B "$art/build.py" --out "$out/model" --glb "$out/Chamjang.glb"
python -B "$tools/check_meshes.py" "$out/model/chamjang" "$out/model/12" --game $game --out "$out/meshes"
python -B "$tools/check_textures.py" "$out/model/chamjang" "$out/model/12" --out "$out/dds"
& $blender -b --factory-startup --python-exit-code 2 -P "$art/check_fit.py" -- $game --out "$out/model" --all
& $blender -b --factory-startup --python-exit-code 2 -P "$studio/render.py" -- --chamjang "$out/Chamjang.glb"
& $blender -b --factory-startup --python-exit-code 2 -P "$studio/studio.py" -- "$out/Chamjang.blend" --chamjang "$art/Chamjang.glb" --proof
& $blender -b --factory-startup "$out/Chamjang.blend" --python-exit-code 2 -P "$art/views.py"
& $blender -b --factory-startup --python-exit-code 2 -P "$studio/try_on.py" -- $game "$out/fit" --chamjang "$art/Chamjang.glb" --shaved --pose idle1_1 --views front side back portrait
```

## 검사 기록

- Victoria 3 1.15.3을 DLC와 그래픽 없이 격리 실행했다. 임시 인물과 선포 변수를 사용해 선포 전후, 서구화, 임명 시점, 소속국과 출신 문화, 제독, 문관, 군부 정치인, 겸직, 성별, 황제와 황태자 등 15가지 조건을 게임 로그에서 확인했다.
- 대례견장의 가지가 술 쪽에서 교차하도록 방향을 조정하고 별에 옆면을 덧댔다. 기본형과 여섯 체형에서 별 네 개가 받침에 닿고 앞뒤 단추가 옷감에 닿는다. 소매 재질 지도에서 수장 일곱 줄과 소맷부리 금띠가 각각 분리돼 있다.
- 본체와 견장에 기본형과 `fat`, `gaunt`, `old`, `thick`, `thin`, `infant`를 적용했다. 메시의 정점 순서, 면, UV와 가중치 및 DDS 9장의 채널과 밉맵 검사에 통과했다. Blender에서 파일을 다시 열어 재질 이미지 9장의 내장 상태와 여섯 체형의 견장 연동을 확인했다.
- [착용 검사](check_fit.py)는 머리 모양 `male_hair_european_04_cap1`과 몸 축소 태그 네 가지를 적용했다. 두상 6종과 예모 사이에 교차가 없었다. 기본형과 마른 체형 1.0, 살찐 체형 0.45에서 대기 동작 17종의 처음·중간·끝 153개 표본 모두 노출된 살, 예모와 머리·머리카락의 교차가 검출되지 않았다.
- 기본형에서 `idle1_1:0`, `idle4_1:150`의 각 9개 시점과 `idle8_1:150`, `idle5_1:0`의 각 5개 추가 시점으로 마스크 28장을 검사했다. 관통, 구멍, 뒷면, 분리된 부품 경고가 없었다. 견장의 경사와 예모를 고친 전후 18개 시점에서 두 부위의 높이 범위 밖 윤곽이 유지됐다. 정면·측면·후면, 손 모은 자세와 팔짱 낀 자세를 Blender로 확인했다.
- 상의와 견장만 남겨 유물 사진을 손으로 딴 윤곽과 견준 결과 정면 IoU 0.67, 뒤 0.71로 사진 일치 기준에는 미달했다. 팔을 벌린 자세, 골격에 맞춘 어깨와 넓은 밑단 차이를 유지했다. 수장은 팔을 접으면 팔꿈치 주름을 따라 휜다. 다른 머리 모양과 인물별 DNA, 게임 화면의 조명과 표시는 미확인이다.
