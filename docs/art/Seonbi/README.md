# 조선의 재야 유학자

[Blender 편집 파일](Seonbi.blend) · [상반신](Seonbi_Portrait.png) · [전신](Seonbi_Full.png) · [아홉 가지 조합](Seonbi_Matrix.png) · [여섯 가지 자세](Seonbi_Poses.png)

![왼쪽부터 심의와 복건, 도포와 정자관, 중치막과 방건](Seonbi_Portrait.png)

## 바닐라 조선 남성 복식과의 비교

[정면 비교](Seonbi_Compare.png)와 [측면 비교](Seonbi_Profile.png)는 왼쪽부터 바닐라 하·중류층 복식, 바닐라 학자 복식, 기존 도포와 정자관, 수정한 도포와 정자관 순이다. 전부 같은 두상과 몸에 같은 자세를 적용했다. 바닐라 옷의 색은 게임의 원단 마스크와 팔레트에서 한 가지씩 골라 Blender에서 근사했다.

바닐라 `gfx/portraits/portrait_modifiers/01_clothes.txt`의 `korean_pop_clothes`와 `korean_clothes`, `common/genes/97_genes_accessories_clothes.txt`의 남성 모델을 대조했다. 조선의 하·중류층 주민은 `male_outfit_korean_01_low`, 학자를 포함한 상류층 주민과 군주 이외의 일반 인물은 `male_outfit_korean_common_01`을 기본으로 쓴다. 두 옷은 주요 단면이 일치한다. 선비 옷은 목둘레부터 어깨로 이어지는 선을 바닐라에 맞추고 허리와 아래쪽 옷자락의 폭을 더 좁혔다.

| 모델 | 어깨 폭 | 허리 폭 | 무릎 부근 폭 | 팔을 내렸을 때 뒤쪽 끝 Z |
| --- | ---: | ---: | ---: | ---: |
| 바닐라 두 벌 | 42.22 | 33.02 | 51.51 | 10.39 |
| 심의 | 49.72 → 42.58 | 37.90 → 31.71 | 56.56 → 46.27 | 20.31 → 9.98 |
| 도포 | 49.71 → 42.58 | 36.05 → 30.16 | 54.71 → 44.75 | 20.92 → 10.40 |
| 중치막 | 49.77 → 42.58 | 38.37 → 31.36 | 51.85 → 42.42 | 17.05 → 9.56 |

표는 게임 모델 좌표의 cm 단위 수치이며 화살표는 수정 전후를 나타낸다. 기본 자세의 Y=141, 111, 52에서 각각 수평으로 자른 폭을 측정했다. 허리는 좌우 23cm 안쪽만 측정해 팔을 제외했다. 마지막 열은 `idle1_1`의 첫 프레임에서 소매까지 포함한 Y=110 단면의 가장 뒤쪽 좌표다. [관 치수](headgear/README.md)는 바닐라 머리와 모자용 머리카락에 맞춰 따로 조정했다.

[착용 시험](Seonbi_Poses.png)의 위쪽은 손 모으기, 팔짱, 한 팔 굽히기다. 아래쪽은 두 손을 가슴 앞으로 올린 자세, 한 손을 뒤로 보낸 옆모습, 뒷짐을 진 뒷모습이다. 소맷부리의 겉감과 안감 간격을 벌리고, 손이 허리 뒤로 돌아갈 때 닿는 등판과 전삼을 안쪽으로 당겼다. 팔짱을 낄 때의 손과 반대쪽 소매, 손목 안쪽과 안감 사이에는 접촉이 남아 있다.

## 옷과 관 고르기

[Seonbi.blend](Seonbi.blend)를 열면 도포와 정자관이 보인다. 아웃라이너에서 **00 | 의관 선택 · Custom Properties**를 선택하고 오브젝트 속성의 **사용자 정의 속성**에서 아래 두 숫자를 바꾼다. 각 항목은 독립적으로 작동한다. F12로 선택한 조합을 렌더링한다.

| 사용자 정의 속성 | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 01 옷 | 심의 `simui` | 도포 `dopo` | 중치막 `jungchimak` |
| 02 관 | 정자관 `09` | 복건 `10` | 방건 `11` |

[조합표](Seonbi_Matrix.png)는 위에서 아래로 옷 번호, 왼쪽에서 오른쪽으로 관 번호 순이다. 예를 들어 옷 1과 관 2는 심의와 복건이다. 편집 파일에는 마네킹, 71개 뼈로 구성한 골격, 옷과 관 각각 세 점, DDS 18장을 넣었다. 의상 메시마다 **Shape Keys**에서 체형을 조절할 수 있다. 게임 인물 모델은 착용 시험 때만 로컬 설치본에서 읽는다.

## 인물 초상화에 적용되는 조건

[착용 조건](../../../common/scripted_triggers/eafp_korea_clothes_triggers.txt)의 `eafp_joseon_seonbi_clothes_trigger`에서 한국 문화를 주류로 하는 군주국의 한국 문화 성인 남성을 판별한다. 대한제국 선포 전이며 Western Clothes Redux의 서구화 표시가 없을 때 적용한다.

- 별도 직업이 없어 소속 이해집단의 집권 여부와 이념을 기준으로 삼았다. 비집권 유학자 집단(`ig_devout` 및 `ideology_confucian`)과 비집권 지식인 집단(`ig_intelligentsia` 및 `ideology_silhak`)이 해당한다. 인물 개인의 이념은 이 두 조건에 쓰지 않는다.
- 군주·후계자·대원군, 군복 착용자, 선교사 역할 및 관련 이념 보유자는 제외한다. 이해집단이 집권하거나 실학 이념을 잃는 등 조건이 바뀌면 기존 복식 규칙을 따른다.
- [옷](../../../gfx/portraits/portrait_modifiers/eafp_clothes.txt)과 [관](../../../gfx/portraits/portrait_modifiers/eafp_headgear.txt)은 서로 다른 유전자에서 하나씩 고른다. [기본 복식 해제](../../../gfx/portraits/portrait_modifiers/eafp_portrait_override.txt)에도 같은 조건을 써서 바탕 의상과 모자가 중복되지 않게 했다. 관 아래에는 `male_hair_european_04`의 `cap1` 머리 모양을 쓴다.

게임은 인물별로 자동 조합한다. 출현 비중은 [옷 목록](../../../common/genes/eafp_genes_accessories_clothes.txt)의 `eafp_korean_seonbi_outfits`와 [관 목록](../../../common/genes/eafp_genes_accessories_headgear.txt)의 `eafp_korean_seonbi_headgear`에서 바꾼다. 각각의 기본 가중치는 모두 1이다. 특정 조합을 고정하려면 해당 인물의 `dna_modifiers`에서 두 항목의 `range` 대신 `accessory`로 개별 모델을 지정할 수 있다. 심의와 복건의 예시는 아래와 같다.

```txt
accessory = { mode = add gene = eafp_outfits template = eafp_korean_seonbi_outfits accessory = male_outfit_korean_simui }
accessory = { mode = add gene = eafp_headgear template = eafp_korean_seonbi_headgear accessory = male_headgear_korean_eafp_10 }
```

## 복식과 제작 자료

유물과 복식 설명에서 형태를 참고해 게임의 남성 골격에 맞춰 새로 만들었다. 색과 장식은 초상화에서 서로 구별되도록 조정했다. 아홉 가지 조합 모두에 실제 착용 기록이 있다는 의미는 아니다.

- **심의**는 [유인석 심의](https://encykorea.aks.ac.kr/Article/E0077680)의 검은 단과 열두 폭 구성을 참고했다. 미색 바탕에 교차형 깃을 쓰고 소맷부리, 넓은 띠와 늘어진 두 끝에 검은 선을 둘렀다.
- **도포**는 [도포](https://encykorea.aks.ac.kr/Article/E0015901)의 넓은 소매와 등 뒤 전삼을 참고했다. 옥색 비단에 잔무늬를 넣고 자주색 [세조대](https://encykorea.aks.ac.kr/Article/E0029850)와 술을 달았다.
- **중치막**은 [중치막](https://encykorea.aks.ac.kr/Article/E0053946)의 옆트임과 누비옷을 참고했다. 짙은 청색으로 하고 도포보다 길이를 줄였다.
- **정자관·복건·방건**은 [관 제작 자료](headgear/README.md)에 설명을 정리했다. 말총을 표현한 정자관과 방건에는 투과 텍스처를 사용했다. 복건의 드림은 목을 돌릴 때 아랫부분이 등을 따라간다.

## 다시 만들기와 검사

저장소 루트에서 실행한다. 모델 생성에는 Python, NumPy, Pillow, NVIDIA Texture Tools의 `nvcompress`가 필요하다. 필요하면 환경 변수 `NVCOMPRESS`에 실행 파일 경로를 지정한다. 의상은 모드의 1900년 대례복에서 골격과 체형별 변형을 보간하고 [공통 내보내기 코드](../Daewonsu/coat/outfit_io.py)를 사용한다. Blender 파일을 직접 수정해도 게임용 파일에 자동으로 반영되지는 않는다.

```powershell
python -B docs/art/Seonbi/robes/build.py
python -B docs/art/Seonbi/headgear/build.py
```

생성 스크립트는 해당 게임용 메시와 텍스처를 다시 쓴다. 한 벌의 형상만 바꿀 때는 `python -B docs/art/Seonbi/robes/build.py dopo --mesh-only`를 사용한다. [의상 폴더](../../../gfx/models/portraits/attachments/male_outfits/korean/seonbi)에는 한 벌당 기본 메시, 체형별 메시 6개, 2048×2048 텍스처 3장과 엔티티 정의가 있다.

Blender 4.5에서 비교할 때는 아래처럼 게임·모드 폴더 밖에 새 경로를 지정한다. `studio.py`는 게임 설치 없이도 실행할 수 있다. 기존 편집본을 보존하기 위해 저장할 파일이 이미 있으면 멈춘다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
$out = Join-Path $env:TEMP ('Seonbi-' + (Get-Date -Format yyyyMMddHHmmss))
blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/studio.py -- "$out\Seonbi.blend" --outfit dopo --hat 09
blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/try_on.py -- $game $out --matrix
blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/try_on.py -- $game $out --poses
blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/try_on.py -- $game $out --lineup --scene --views portrait front
blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/try_on.py -- $game "$out\detail" --outfit simui --hat 10 --pose idle4_1 --frame 150 --views front side back
blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/headgear/check_fit.py -- $game --compare --all
blender -b --factory-startup --python-exit-code 1 -P docs/art/Seonbi/robes/check_fit.py -- $game --compare --all
```

[의상 검사](robes/check_fit.py)는 기본 체형, 마른 체형 100%, 비만 체형 45%에 대기 동작 17개의 처음·중간·끝을 적용한다. 게임의 몸통 축소 태그를 반영하고 손과 손목 부근을 제외한 몸 표면에서 여덟 방향으로 가시성을 검사한다. 옷 안쪽에서 가려지는 교차는 허용한다. [관 검사](headgear/check_fit.py)는 두상·머리카락과 관, 복건과 옷의 삼각형 교차를 검사한다. 결과 이미지는 설치된 게임의 메시와 동작을 Blender에서 렌더링한 것으로, 게임의 최종 조명이나 모든 인물 DNA를 재현하지는 않는다.
