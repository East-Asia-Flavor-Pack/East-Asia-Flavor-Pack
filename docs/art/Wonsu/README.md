# 대한제국 황태자의 원수 예복

[전신 미리보기](Wonsu_Full.png) · [게임용 파일](../../../gfx/models/portraits/attachments/male_outfits/korean/wonsu/) · [황제의 대원수 예복](../Daewonsu/README.md)

## 착용 조건

[원수복 착용 조건](../../../common/scripted_triggers/eafp_korea_clothes_triggers.txt)의 `eafp_korean_empire_wonsu_trigger`는 대한제국 선포 변수 `KOR_korean_empire_declared`가 있는 군주국에서 현직 군주를 제외한 남성 후계자를 고른다. 인물 이름과 연도에 관계없이 소년에게도 같은 예복을 입힌다. 즉위한 뒤에는 기존 대원수복 조건을 따른다.

[본체](../../../gfx/portraits/portrait_modifiers/eafp_clothes.txt)와 [장식](../../../gfx/portraits/portrait_modifiers/eafp_accessories.txt)은 황태자에게 따로 지정했다. [예모](../../../gfx/portraits/portrait_modifiers/eafp_headgear.txt)와 [기본 옷·모자 해제](../../../gfx/portraits/portrait_modifiers/eafp_portrait_override.txt)는 황제와 황태자 양쪽에 적용한다. 원수복은 `eafp_outfits`의 107번이다.

## 1900년 무렵의 차림

국립고궁박물관 [『왕실문화도감』 278~279쪽](https://online.gogung.go.kr/ebook/access/ecatalogt.jsp?Dir=150&callmode=admin&catimage=&eclang=ko&start=140&um=s)과 [고궁543 사진 해설](https://www.gogung.go.kr/ebook/access/ecatalogt.jsp?Dir=193&callmode=admin&catimage=&eclang=ko&start=92&um=s)을 참고했다. 두 자료는 2026년 12월 31일 열람했다. 사진은 수록하지 않았다.

- 앞가슴은 매듭단추 다섯 개로 여민다. 양쪽 소매에는 금사 수장을 각각 열 줄 두른다. 황제의 열한 줄과 같은 간격을 유지하고, 맨 위 무궁화도 한 줄만큼 손목 쪽으로 옮겼다.
- 왼쪽 가슴에 금척대훈장 부장 한 점을 단다. 황제복과 구분하기 위해 대수와 대수 아래의 정장, 고종 기념장 두 점은 생략했다. 이화문 예모, 대례견장, 식서, 식대와 술, 예도는 황제복과 같은 부품을 사용한다.
- 예모의 꼭대기 장식과 매듭 모양은 기존 모델의 추정 표현을 따랐다. 장갑은 생략했다. 어린 황태자에게도 같은 계급의 복식을 쓰는 것은 게임상의 선택이다.

재단 기준은 모드의 대원수복이다. 정지 자세에서 본체의 어깨 높이 141cm와 허리 높이 108cm를 가로로 잘랐을 때 폭은 각각 47.91cm, 31.27cm다. 같은 방법으로 잰 바닐라 메이지 대례복은 44.07cm, 31.07cm다. 어깨는 공용 견장과 식서가 맞도록 대원수복의 폭을 유지했다. 수장 간격 1.075cm를 포함해 모두 게임 모델 기준이며 유물 실측값은 아니다.

## 재생성과 착용 확인

[제작 스크립트](../Daewonsu/coat/build.py)에 `--wonsu`를 주면 원수복만 만든다. 이 옵션을 빼면 기존 황제복을 다시 만든다. 원수복은 기본 메시와 체형 여섯 가지, 2048×2048 BC3 텍스처 세 장을 사용한다. 정점은 16,934개, 삼각형은 29,300개다.

저장소 뿌리에서 Python 3, NumPy, Pillow, nvcompress와 Blender 4.5를 사용한다. 아래 예시는 GLB와 렌더를 새 임시 폴더에 저장한다. GLB를 편집해도 게임 파일은 자동으로 바뀌지 않는다.

```powershell
$art = 'docs/art/Daewonsu'
$game = 'D:/SteamLibrary/steamapps/common/Victoria 3/game'
$blender = 'E:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
$out = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('Wonsu-' + [guid]::NewGuid()))
python -B "$art/coat/build.py" --wonsu
python -B "$art/assemble.py" --wonsu "$out/Wonsu.glb"
& $blender -b --factory-startup --python-exit-code 2 -P "$art/render.py" -- --wonsu "$out/Wonsu.glb"
& $blender -b --factory-startup --python-exit-code 2 -P "$art/try_on.py" -- $game "$out/fit" --wonsu "$out/Wonsu.glb" --pose idle4_1 --frame 150 --shaved --views portrait front side back
```

## 검사 기록

- 두 손을 모을 때 비어 보이던 옷자락 안쪽에 안감을 늘렸다. 수정 전후 18개 시점을 비교했고 다른 5개 시점에서도 마스크 검사를 통과했다. 공용 견장 밑면은 7개 시점에서 안쪽 면 경고가 나왔다. 옷자락 수정 뒤 본체에는 경고가 없었다.
- 기본형, 마른 체형 1.0, 살찐 체형 0.45에서 대기 동작 17종의 처음·중간·끝을 검사했다. 153개 표본에서 살이 옷을 뚫거나 예모가 머리·머리카락을 파고든 경우는 없었다. 살찐 체형의 `idle3_2`, `idle5_2`, `idle6_2` 중간에는 턱수염이 옷깃에 닿는다.
- Victoria 3 1.15.3의 격리된 새 게임에서 본체 로딩을 확인했다. 별도 시험 모드의 시작 설정에서 선포 전, 선포 후, 선포 변수 제거 후, 즉위 후, 일반 남성, 여성 후계자, 소년 후계자의 두 예복 착용 조건을 확인했다. 그래픽과 DLC가 없는 실행이므로 실제 게임 초상화는 미확인이다.
