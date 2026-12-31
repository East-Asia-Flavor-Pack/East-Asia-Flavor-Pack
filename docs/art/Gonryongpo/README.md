# 조선 임금과 왕세자의 곤룡포

![왼쪽은 임금의 오조룡보, 오른쪽은 왕세자의 사조룡보](Yongbo.png)

| 착용자 | 제공받은 원본 | 게임용 의상 | 제작 코드 |
| --- | --- | --- | --- |
| 임금 | [붉은 오조룡보](ojoryongbo.png) | [홍곤룡포](../../../gfx/models/portraits/attachments/male_outfits/korean/imperial_01/) | [왕복 텍스처](royal.py) |
| 왕세자 | [푸른 사조룡보](sajoryongbo.png) | [아청색 곤룡포](../../../gfx/models/portraits/attachments/male_outfits/korean/gonryongpo_seja/) | [재단](build.py) · [원단과 자수](silk.py) |

두 PNG는 받은 그대로 보관했다. 옷마다 해당 용보를 가슴과 등, 양 어깨에 놓았다. 가장자리의 투명도를 반영해 바탕 비단이 보이도록 했고, 금실의 요철과 광택은 무늬의 밝기에 따라 따로 계산한다.

임금의 옷은 기존 메시와 옥대를 유지했다. 옥대가 가슴을 높게 가로지르므로 위아래 옷감에서 용보의 위치를 따로 맞췄다. 정면에서 용의 얼굴은 옥대 위에, 여의주는 아래에 보인다. 어깨는 팔의 둘레를 따라 무늬를 감았다. 이전 용무늬가 조명에 비쳐 나오지 않도록 붉은 옷의 노멀과 재질도 새로 만들었다.

## 왕세자 복식과 재단

![왕세자 곤룡포의 앞면과 옆면, 뒷면](Gonryongpo.png)

[왕세자 곤룡포 편집용 Blender 장면](Gonryongpo.blend)

조선 후기 왕세자의 서연복으로 만들었다. [한국민족문화대백과사전의 곤룡포](https://encykorea.aks.ac.kr/Article/E0004150)와 [역주조선왕조실록의 상복](https://waks.aks.ac.kr/rsh/dir/rview.aspx?dataID=AKS-2013-CKD-1240001_DIC%4000003316&rshID=AKS-2013-CKD-1240001)을 따라 흑단에 사조룡보 네 장을 달고 흑화를 신겼다. [옥대 기록](https://dh.aks.ac.kr/Edu/wiki/index.php/옥대)에 따라 검은 띠에 금선을 두르고 무늬 없는 옥판을 얹었다. 자료는 2026년 12월 31일에 열람했다.

- 흑색은 비단의 주름과 운문이 초상에서 보이도록 푸른 기가 도는 아청색으로 표현했다.
- [단령의 둥근 깃과 소매](../Dallyeong/build.py), [선비 옷의 몸판과 신](../Seonbi/robes/build.py)을 가져와 품을 넓혔다. 관원의 운학흉배와 품대는 쓰지 않는다. 검은 신의 발목 부분을 옷자락 안으로 올리고, 옥판 가장자리와 받침은 각각 돌과 금속으로 나누어 모델링했다.
- [전해지는 황제 곤룡포의 용문보](https://encykorea.aks.ac.kr/Article/E0004151)는 지름 19cm다. 왕세자 유물의 실측치는 확보하지 못했다. 게임에서는 가슴과 등에 약 24cm, 어깨에 약 19cm를 배정했다. 앞뒤 용보 크기, 옥판 20개의 크기와 배열, 색조는 초상에 맞춘 추정이다. 몸판과 소매의 표면에 금실 무늬와 요철을 함께 구워 넣어 옷이 움직일 때 들뜨지 않는다.

남성 기본 골격의 정지 자세에서 몸판을 수평으로 잘라 잰 폭이다. 단위는 cm이고 허리는 양쪽 소매를 뺀 값이다. 어깨선은 단령에 맞추고 허리와 무릎은 게임 왕복의 폭에 가깝게 잡았다.

| 옷 | 어깨 Y=141 | 허리 Y=111 | 무릎 Y=52 |
| --- | ---: | ---: | ---: |
| 게임 조선 왕복 | 42.49 | 36.28 | 54.74 |
| 모드 단령 | 42.40 | 34.36 | 53.10 |
| 왕세자 곤룡포 | 42.40 | 35.51 | 54.90 |

## 착용 대상

[착용 조건](../../../common/scripted_triggers/eafp_korea_clothes_triggers.txt)의 `eafp_joseon_crown_prince_clothes_trigger`를 옷과 익선관 선택, 기존 옷과 모자 해제, 장군 복식 제외에 함께 쓴다.

- 한국 문화를 주류로 둔 군주국의 한국 문화 남성 후계자가 입는다. 통치자와 흥선대원군은 제외한다. 장군이나 제독을 겸해도 구군복·전립·등채를 쓰지 않는다.
- 게임에 관례 여부를 구분하는 조건을 두지 않았다. 소년도 성인과 같은 익선관을 쓴다. 왕과 익선관 모델을 공유하고 세자의 액세서리에만 `cap1` 태그를 지정한다.
- 즉위하면 기존 왕복 규칙을 따른다. 대한제국 선포 뒤 황태자에게는 기존 원수 예복이 적용된다. Western Clothes Redux로 복식을 서구화한 뒤에는 이 곤룡포를 입지 않는다.

## 생성과 검사

저장소 뿌리에서 실행한다. 왕복 제작에는 저장소의 원래 붉은 비단(커밋 `72463968f`)이 필요하다. Git 기록이 없는 환경에서는 `royal.py`에 `--source`로 해당 버전의 색상 DDS 파일을 지정할 수 있다. 왕복의 좌표를 구할 때는 같은 재단을 쓰는 모드의 `imperial_02` 메시와 게임의 대기 자세를 읽는다. Python 3.10, NumPy, Pillow, OpenCV, resvg-py 0.6.0과 nvcompress를 사용했다. 압축기는 [공용 저장 코드](../Daewonsu/coat/outfit_io.py)의 `NVCOMPRESS` 환경 변수로 지정할 수 있다. Blender 4.5에서 여는 장면에는 골격, 체형 키 6개, DDS 세 장이 들어 있다. Blender에서 수정한 내용은 게임에 자동 반영되지 않는다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
$blender = 'E:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
$tools = 'skills/victoria-3-3d-modeling/scripts'
$out = Join-Path $env:TEMP ('seja-' + [guid]::NewGuid())
$coat = "$out/coat/male_outfit_korean_gonryongpo_seja"
$hat = 'gfx/models/portraits/attachments/male_headgear/korean_lia/02/male_headgear_korean_eafp_02'

python -B docs/art/Gonryongpo/royal.py --game $game --output "$out/king"
python -B "$tools/check_textures.py" "$out/king" --out "$out/king-textures"
python -B docs/art/Gonryongpo/build.py --output "$out/coat"
python -B "$tools/check_meshes.py" "$coat.mesh" --game $game --out "$out/meshes"
python -B "$tools/check_textures.py" "$out/coat" --out "$out/textures"
& $blender -b --factory-startup --python-exit-code 2 -P docs/art/Dallyeong/check_fit.py -- $game --coat $coat --all --compare
& $blender -b --factory-startup --python-exit-code 2 -P "$tools/render_masks.py" -- "$out/masks" --game $game --wear "coat=$coat" "helmet=$hat" --samples idle1_1:0 idle4_1:150 --alpha
python -B "$tools/check_masks.py" "$out/masks" "$out/masks-check"
foreach ($shape in 'gaunt', 'fat') {
    $weight = if ($shape -eq 'gaunt') { '1.0' } else { '0.45' }
    & $blender -b --factory-startup --python-exit-code 2 -P "$tools/render_masks.py" -- "$out/$shape" --game $game --wear "coat=$coat" --shape $shape --weight $weight --samples idle4_1:150 idle8_1:150 --views 0 45 90 180 270 315
    python -B "$tools/check_masks.py" "$out/$shape" "$out/$shape-check" --strict
}
```

`--output`을 빼면 `royal.py`는 임금용 DDS 3개를, `build.py`는 왕세자용 파일 11개를 모드 경로에 쓴다. 아래 명령은 모드에 들어 있는 의상을 읽어 새 폴더에 편집용 파일과 비교 그림을 만든다. 완성된 장면에 게임 인물 데이터는 포함되지 않는다.

```powershell
& $blender -b --factory-startup --python-exit-code 2 -P docs/art/Gonryongpo/preview.py -- "$out/studio" --game $game
```

## 검증 기록

- 두 옷에 쓰는 용보 원본은 모두 1120×1120 RGBA PNG다. 임금과 왕세자 각각 색상·노멀·재질 DDS 3장은 2048×2048 BC3, 밉맵 12단계다.
- 왕세자의 기본 메시와 체형 6종은 정점 13,761개, 삼각형 22,216개와 UV를 공유한다. 골격과 가중치 검사를 통과했다.
- 왕세자 곤룡포를 기본, `gaunt 1.0`, `fat 0.45` 체형에서 남성 대기 동작 17개의 처음·중간·끝을 검사했다. 총 153개 표본에서 옷 밖으로 드러난 피부는 검출되지 않았다. 손목과 손가락은 검사에서 제외했다.
- 마른 체형과 큰 체형은 익선관을 빼고 두 손을 모은 자세와 팔짱을 낀 자세를 여섯 방향에서 추가로 검사했다. 의상 마스크 24장이 모두 경고 없이 엄격 검사를 통과했다.
- 익선관을 포함한 기본 체형의 마스크는 두 자세 18시점과 별도 두 자세 10시점에서 일반 검사를 통과했다. 네 시점에서 기존 익선관 가장자리의 안쪽 면이 0.73~1.38cm² 보인다는 경고가 있었다. 같은 자세의 단령 비교본에도 같은 경고가 난다. 익선관과 머리·머리카락은 일부 삼각형이 교차한다. 확인한 렌더에서 관 밖으로 튀어나온 부분은 보이지 않아 공용 익선관은 유지했다.
- 왕세자 용보 변경 전후의 기본 메시와 체형 메시 6개, 에셋 정의는 바이트 단위로 동일하다. 자수를 얹기 전후를 비교해 색상·노멀·재질에서 용보 범위 밖의 변화가 없는지 검사했다. 앞판과 뒤판의 무늬를 나누는 옆선에 금실이 섞이지 않게 했다.
- 2027년 1월 1일에 새 용보를 적용한 모드만 켜고 무인 실행했다. `male_outfit_korean_imperial_01_mesh`와 `male_outfit_korean_gonryongpo_seja_mesh`가 모두 로드됐다. 1836년 1월 5일에 도달해 종료 코드 0으로 끝났고 두 옷과 관련된 오류는 없었다. 이 검사는 DLC 연결과 화면 출력 없이 진행했다.
- 임금과 왕세자의 착용 모습은 각각 9장씩 Blender에서 게임 골격에 입혀 확인했다. 옥대와 가슴 무늬가 겹치는 부분, 손을 모으거나 팔짱을 낄 때 어깨에서 용보가 접히는 부분을 살폈다. 게임의 인물별 얼굴과 체형, 조명과 재질 표현은 다를 수 있다.
