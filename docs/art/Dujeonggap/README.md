# 조선 후기 두정갑

[Blender 4.5 편집본](Dujeonggap.blend) · [정적 GLB](Dujeonggap.glb) · [게임용 의상](../../../gfx/models/portraits/attachments/male_outfits/korean/dujeonggap/male_outfit_korean_dujeonggap.asset)

| [정면](Dujeonggap_front.png) | [측면](Dujeonggap_side.png) | [뒷면](Dujeonggap_back.png) |
| --- | --- | --- |
| ![전립과 두정갑 정면](Dujeonggap_front.png) | ![겉소매와 옆트임](Dujeonggap_side.png) | ![등의 두정과 뒷트임](Dujeonggap_back.png) |

| [금동 패식과 청색 띠](Dujeonggap_chest.png) | [어깨의 용](Dujeonggap_dragon.png) |
| --- | --- |
| ![동정과 둥근 깃, 두정과 띠 매듭](Dujeonggap_chest.png) | ![용의 눈과 뿔, 깃의 꽃장식](Dujeonggap_dragon.png) |

## 게임에서 입는 인물

평소 구군복을 입는 성인 남성 중 육군 장군이 전시에 두정갑을 입는다. 한국 문화가 주류인 군주국이 전쟁에 참여하면 적용되고, 마지막 전쟁이 끝나면 구군복으로 돌아간다. 참전 여부는 장군의 배치와 관계없이 소속국을 기준으로 한다. 기존 전립 04와 등채는 그대로 쓴다.

제독만 맡은 인물은 기존 복장을 유지한다. 군주, 대원군, 관복이 우선하는 고위 관료 등 구군복을 입지 않는 인물은 두정갑도 입지 않는다. 대한제국 선포 또는 Western Clothes Redux의 서구화 이후에도 해당 복식 규칙이 우선한다.

[착용 조건](../../../common/scripted_triggers/eafp_korea_clothes_triggers.txt)의 `eafp_joseon_dujeonggap_clothes_trigger`를 [두정갑과 구군복](../../../gfx/portraits/portrait_modifiers/eafp_clothes.txt)에 서로 반대로 적용했다. [의상 유전자](../../../common/genes/eafp_genes_accessories_clothes.txt) 번호는 110이며 [부착물](../../../gfx/portraits/accessories/eafp_clothes.txt) 이름은 `male_outfit_korean_dujeonggap`이다.

## 재단과 자료

[모스크바 국립동양박물관 9586Ⅰ 두정갑](https://portal.nrich.go.kr/kor/overseasSearchView.do?menuIdx=840&mseq=53332)을 중심으로 조선 후기 장수가 입는 붉은 융 갑옷을 만들었다. 현지에서 복원한 유물이다. 국립문화유산연구원 도판 130의 앞·뒤, 펼친 모습, 용과 꽃 장식의 세부 사진을 참고했다. 작약 모양의 금동 패식이 검은 깃을 감싸고 작은 못머리 줄 사이로 큰 원판이 엇갈린다. 등과 양옆에는 아래가 벌어지는 트임이 있다.

[국립고궁박물관 소장 창덕23754](https://www.gogung.go.kr/gogung/pgm/psgudMng/view.do?menuNo=800065&psgudSn=370244)의 길이 97cm, 너비 114cm와 [왕실문화도감의 두정갑](https://www.gogung.go.kr/ebook/access/ecatalogt.jsp?Dir=22&start=246)도 대조했다. [넓은 청색 띠](https://www.gogung.go.kr/ebook/access/ecatalogt.jsp?Dir=22&start=248)를 두르고, 속에 입는 동다리와 신발은 이 모드의 구군복에서 가져왔다. 착장 방식과 색, 묶은 띠의 모양은 초상화에 맞춘 추정이다. 2026년 12월 31일 열람했다. 국립고궁박물관 사진은 공공누리 출처표시 조건이고, 국립문화유산연구원 사진의 세부 이용 조건은 확인하지 못했다. 유물 사진과 외부 모델은 배포 파일에 포함하지 않는다.

사진에서 어깨 윗선부터 앞길 끝까지를 100으로 두었다. 평면에 펼친 앞모습에서 읽은 값은 추정이며 유물의 실측값과 구분한다. 게임은 양팔이 기울어진 정지 자세라 너비는 달라진다.

| 부위 | 실측 또는 사진상 비례 | 게임 정지 자세의 목표 |
| --- | --- | --- |
| 길과 소매 | 전체 길이 115cm, 양소매 폭 123cm. 어깨에서 소맷부리 하단까지 약 30, 화장 약 53 | 길이 110~115cm, 어깨에서 팔꿈치 부근까지 짧은 겉소매 |
| 앞여밈 | 깊이 약 22, 입구 폭 약 20의 둥근 깃. 중심에서 마주 닿는 모피 선단 한쪽 약 5 | 목 둘레에 맞춰 앞 파임 19~23cm, 선단 한쪽 4~5cm |
| 어깨·허리 | 용 한 쌍의 길이는 각각 20.5cm. 펼친 허리 폭 약 54, 밑단 약 90 | 용 길이 17~21cm, 어깨 폭 45~51cm, 허리 폭 35~39cm, 무릎 폭 47~54cm |
| 두정 | 상체에 촘촘한 가로줄 약 10단, 아래로 간격이 넓어짐. 아래 양옆은 마름모 무리 | 가슴에서 작은 두정 사이 약 2cm, 줄 간격 약 5cm. 아래는 간격을 넓게 둠 |

설치된 조선 하·중류층 옷과 일반복을 수평으로 잘라 잰 폭은 모두 어깨 42.22cm, 허리 33.02cm, 무릎 51.51cm였다. 구군복은 같은 위치에서 45.79cm, 32.67cm, 44.89cm다. 높이는 발바닥 기준 141, 111, 52cm이고 허리는 중앙 좌우 23cm 안에서 쟀다. 동다리 위에 두꺼운 융과 안감이 겹쳐 어깨와 허리에 여유를 더했다.

## 모델 구성

정지 자세에서 융으로 된 몸판의 폭은 어깨 46.85cm, 허리 35.69cm, 무릎 부근 50.97cm다. 같은 높이에서 겉소매와 용, 띠, 모피 선단까지 포함한 폭은 각각 55.21cm, 38.72cm, 51.90cm다. 어깨 단면은 겉소매만 포함하면 51.64cm다. 용 머리가 어깨 밖으로 나오는 모습을 살렸다.

[재단과 체형](build.py), [금동 장식과 띠](fittings.py), [융·모피·비단과 금속 재질](textile.py)을 별도로 조정할 수 있다. 못머리와 원판은 각 장식이 얹힌 삼각형에서 골격 가중치와 체형별 변형을 보간한다. 등과 가슴의 줄 간격을 다르게 하고, 허리 아래에서는 양옆에 마름모꼴로 못머리를 모았다. 용의 뿔과 턱, 눈은 별도 입체로, 밑자락 사자는 원판에 새긴 얼굴로 단순화했다. 실제 미늘은 겉에서 보이지 않아 모델 내부에 만들지 않았다. 깃에 꽃장식 32개와 여밈 단추 한 쌍을 달았다.

기본형과 체형 여섯 가지는 정점 43,234개, 삼각형 72,413개와 UV를 공유한다. 일반 부착물 셰이더를 쓰며 2048×2048 크기의 색상·노멀·재질 DDS는 각각 BC3와 밉맵 12단계로 저장했다. GLB에는 기본 체형의 두정갑 한 벌과 재질만 담았다.

[편집본 생성기](atelier.py)는 [선비의 스튜디오](../Seonbi/studio.py)를 불러온다. Blender에서는 두정갑, 기존 전립 04, 린넨 마네킹을 별도 컬렉션에서 켜고 끈다. 전신 사진은 전립을 함께 씌웠고, 세부 사진에서는 깃털이 어깨를 가리지 않도록 전립을 숨겼다. 의상과 전립의 DDS 여섯 장을 파일에 넣었다. 게임의 인체, 머리, 피부 재질과 대기 동작은 포함하지 않는다.

의상을 선택하고 데이터 속성의 Shape Keys에서 `fat`, `gaunt`, `old`, `thick`, `thin`, `infant`를 조절한다. 자세는 `03 | Pose` 컬렉션 안에 숨겨 둔 `Portrait rig`를 표시해 바꾼다. 촬영할 때 양팔을 조금 내렸으므로 원래 정지 자세를 보려면 골격을 Rest Position으로 놓는다. 편집본의 변경은 게임 파일로 자동 반영되지 않는다. 게임용 수정은 생성 코드에서 일곱 메시를 함께 다시 내보낸다.

## 재생성

Python 3.10 이상과 NumPy, OpenCV, Pillow, nvcompress 및 Blender 4.5를 사용한다. 저장소 뿌리의 PowerShell에서 실행한다. 동다리와 소매의 정점 순서를 보존하도록 생성기가 Git의 `a3444b5b` 시점에서 구군복 메시 일곱 개만 임시 폴더로 읽어 온다. 현재 작업 중인 구군복은 건드리지 않는다. 이 이력이 없는 환경에서는 같은 버전의 구군복 메시를 모은 폴더를 `--source`로 지정한다.

```powershell
$art = 'docs/art/Dujeonggap'
$tools = 'skills/victoria-3-3d-modeling/scripts'
$game = 'D:/SteamLibrary/steamapps/common/Victoria 3/game'
$blender = 'E:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
$out = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('Dujeonggap-' + [guid]::NewGuid()))
python -B "$art/build.py" --out "$out/model" --glb "$out/Dujeonggap.glb"
python -B "$tools/check_meshes.py" "$out/model" --game $game --out "$out/meshes"
python -B "$tools/check_textures.py" "$out/model" --out "$out/textures"
& $blender -b --factory-startup --python-exit-code 2 -P "$art/check_fit.py" -- $game --out "$out/model" --all
& $blender -b --factory-startup --python-exit-code 2 -P "$art/atelier.py" -- "$out/display" --model "$out/model"
& $blender -b --factory-startup --python-exit-code 2 -P "$art/atelier.py" -- "$out/worn" --model "$out/model" --fit $game
```

`--out`을 빼면 두정갑의 게임 파일을 다시 쓴다. `--plain --mesh-only`는 장식을 생략한 재단 확인용이며, `--shell`은 동다리와 신발을 빼고 겉옷만 내보낸다. 시험용 옵션을 쓸 때는 별도 출력 폴더를 지정한다.

`atelier.py`의 기본 출력은 편집본과 PNG 다섯 장이다. `--draft`는 해상도와 표본 수를 낮춘다. `--fit`을 붙이면 게임 인체를 입힌 시험용 PNG만 만든다. 이때 출력은 저장소와 게임 밖의 임시 폴더로 제한한다. 착용 사진과 검사 마스크는 배포하지 않는다.

다음 명령은 저장소의 두정갑을 기준으로 재생성본과 비교한다. 이후 재단을 바꿨다면 의도한 높이 범위만 `--allow-height`로 지정한다. 이번에 비교한 수정 전 시안은 배포물에 포함하지 않았다.

```powershell
$name = 'male_outfit_korean_dujeonggap'
$before = "gfx/models/portraits/attachments/male_outfits/korean/dujeonggap/$name"
$hat = 'gfx/models/portraits/attachments/male_headgear/korean_lia/04/male_headgear_korean_eafp_04'
$render = @('-b', '--factory-startup', '--python-exit-code', '2', '-P', "$tools/render_masks.py", '--')
$views = @('--samples', 'rest', 'idle1_1:0', 'idle2_1:150', '--views', '0', '45', '90', '180', '270')
& $blender @render "$out/before" --game $game --wear "coat=$before" "helmet=$hat" @views
& $blender @render "$out/after" --game $game --wear "coat=$out/model/$name" "helmet=$hat" --camera "$out/before" @views
python -B "$tools/check_masks.py" "$out/after" "$out/after-check"
python -B "$tools/compare_renders.py" "$out/before" "$out/after" "$out/diff"
& $blender @render "$out/unseen" --game $game --wear "coat=$out/model/$name" "helmet=$hat" --samples idle4_1:150 idle6_1:150 idle8_1:150 --views 20 110 200 290 30:35
python -B "$tools/check_masks.py" "$out/unseen" "$out/unseen-check"
& $blender @render "$out/extra" --game $game --wear "coat=$out/model/$name" "helmet=$hat" --samples idle5_2:150 idle7_2:150 --views 55:12 155:7 250 325:18
python -B "$tools/check_masks.py" "$out/extra" "$out/extra-check"
& $blender @render "$out/last" --game $game --wear "coat=$out/model/$name" "helmet=$hat" --samples idle5_2:150 --views 337:24 19:21
python -B "$tools/check_masks.py" "$out/last" "$out/last-check"
```

## 제작 중 확인한 차이

유물 앞·뒤를 펼쳐 찍은 사진에 장식 전의 겉옷 정지 자세를 겹쳐 보았다. 정면 IoU 0.547, 뒤 0.626으로 사진 일치 기준에는 미달했다. 펼친 사진보다 양팔이 아래로 기울고 허리와 옷자락이 몸을 감싸는 차이를 유지했다. 사진의 폭을 그대로 적용하면 소매와 옷자락이 양손을 덮는다. 첫 시안에서 넓었던 어깨를 줄이고 옆트임 안쪽에 동다리를 덧댔다. 전립 끈과 만나던 깃을 낮추고 앞섶에 가려지던 짧은 띠 끝도 앞으로 옮겼다.

## 최종 착용 검사

정지 자세에서도 장화 윗부분이 동다리 뒤로 나왔다. 수정 전에는 동다리 겉감과 장화 통 사이에 교차 삼각형이 정지 자세에서 537쌍, `idle1_1` 첫 프레임에서 516쌍 있었다. 동다리의 겉감과 안감을 종아리 뒤에서 최대 2.55cm 늘리고 옆주름 안쪽을 폈다. 옆트임 모피에 묻히던 마름모꼴 두정은 몸판 안쪽으로 옮겼다. 양팔을 앞으로 모을 때만 흰 동정 위에 작은 청색 면이 나타나는 현상은 속깃을 최대 3.7mm 안으로 넣어 고쳤다.

| 검사 | 결과 |
| --- | --- |
| 메시와 재질 | `check_meshes`와 `check_textures` 모두 경고·실패 0건. 일곱 메시의 면 순서와 UV가 서로 같다. |
| [착용 기하 검사](check_fit.py) | 기본형, `gaunt` 1.0, `fat` 0.45에서 각각 정지 1회와 대기 17종의 처음·중간·끝 51회. 총 156회 모두 열린 소맷부리 밖 피부 노출과 동다리·장화 통 교차 0건. 전립과 머리·머리카락·의상 교차도 0건. |
| 전립 04 | 정지 상태의 머리 폭 세 가지, 동아시아형, 마른 형과 살찐 형, `european_04_cap1` 머리카락과 각각 교차 0쌍. |
| 착용 마스크 | 기본 시점 15장, `idle4`·`idle6`·`idle8` 15장, `idle5`·`idle7` 8장과 띠 수정 뒤 새 시점 2장. 총 40장 모두 기본 판정 통과. 피부·머리카락 관통, 구멍, 떨어진 부품 0건. |
| 수정 전후 비교 | 정지, `idle1_1:0`, `idle2_1:150` 다섯 방향씩 15장. `compare_renders`에 자락과 두정 20~61cm, 깃 128~144cm 범위를 허용했다. 전체 윤곽 IoU 0.99684~0.99975, 최대 이동 1.875cm, 허용 범위 밖 최대 이동 0cm. |
| 편집본 | Blender 4.5.3에서 다시 열어 골격 71개 뼈, 의상 정점 그룹 21개, 기본형과 체형 여섯 가지의 좌표, 내장 DDS 여섯 장을 확인했다. 편집 모드에 들어갔다가 나와 정면을 다시 렌더했다. |

등 뒤에 손을 모은 `idle5_2:150`을 방위 325°, 고도 18°에서 내려다보자 청색 띠 위쪽에 구멍이 잡혔다. 마스크의 96픽셀(1.50cm²) 전체가 뒷면을 자르면 배경으로 바뀌었다. 착용 렌더에서도 같은 위치에 틈이 보여 띠와 주름·가중치가 같은 안감을 1.2mm 안쪽에 더했다. 같은 카메라로 다시 찍어 96픽셀 전부에 안감의 앞면이 보이는 것을 확인했다.

`inside` 경고 18건은 모두 기존 전립에 있었다. 표시 이미지를 확대하니 11건은 귀 앞과 턱 아래의 끈 가장자리, 7건은 챙 끝이었다. 가장 큰 곳은 `idle8_1:150` 방위 30°, 고도 35°에서 챙 바깥선을 따라 이어진 1.95cm²였다. 뒷면이 드러나는 전립의 가장자리라 경고를 유지했다. 두정갑의 구멍이나 머리카락 관통으로 집계하지 않았고, 검사에서 제외한 항목은 없다.

착용 렌더 열 장에서 정면·옆·뒤, 손을 모은 자세, 팔을 든 자세와 등 뒤로 손을 보낸 자세를 확인했다. 열린 소매 안으로 보이는 팔은 같은 쪽 소맷부리를 통과하는 시선만 허용했다. 손과 옷의 접촉은 별도로 셌다. 정지 자세에서는 0쌍이지만 `idle8_1:150`에서 팔짱을 끼면 반대쪽 소매와 가슴 등에 손이 일부 묻힌다. 기본형에서 손과 자기 소맷부리 외의 옷이 교차한 삼각형은 최대 2,434쌍이다. 뒤로 손을 돌리는 `idle5`·`idle7`에서도 손이 등판에 닿는다. 동작에 따라 천이 밀리는 변형은 구현하지 않았다.

## 게임에서 확인한 범위

Victoria 3 1.15.3을 별도 사용자 폴더에서 무화면으로 실행했다. 시험용 모드에서 조선의 장군과 제독을 한 명씩 생성하고 전쟁을 시작한 뒤 끝냈다. 같은 장군에게서 평시에는 구군복 조건만, 전시에는 두정갑 조건이, 종전 후에는 다시 구군복 조건만 성립했다. 전시에도 제독과 군주는 두정갑 대상에서 빠졌다. 서구화 변수를 켜면 장군도 제외됐고, 이를 해제하고 대한제국 선포 변수를 켜면 참장 복식 조건을 충족했다.

게임이 두정갑 메시를 읽었고 1836년 1월 10일에 정상 종료했다. 두정갑과 관련된 오류나 실패 세이브는 없었다. 시험용 사건과 전쟁은 배포 파일에 포함하지 않았다. DLC는 연결되지 않았으며 실제 초상화의 조명과 복장 갱신 시점, 연속 동작은 게임 화면에서 확인하지 못했다.
