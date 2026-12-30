# 18세기 사모

## 원본

한국학중앙연구원 디지털인문학연구소의 한양도성 타임머신 [2022년 복식 3D 모델 목록](https://dh.aks.ac.kr/hanyang2/wiki/index.php/2022_3D%EB%AA%A8%EB%8D%B8%EB%A7%81-%EB%B3%B5%EC%8B%9D)에서 복식 078 ‘18세기 사모’ 저폴리 모델을 사용했다. [고증 문서](https://dh.aks.ac.kr/hanyang2/wiki/index.php/18%EC%84%B8%EA%B8%B0_%EC%82%AC%EB%AA%A8)에는 김현승의 이름이 기재되어 있다.

- [원본 GLB](https://dh.aks.ac.kr/hanyang2/glb/2022/%EB%B3%B5%EC%8B%9D/3D-18%EC%84%B8%EA%B8%B0_%EC%82%AC%EB%AA%A8.glb)를 2026년 12월 13일에 내려받아 이 폴더에 그대로 보관했다.
- 파일명은 `3D-18세기_사모.glb`이며 SHA-256은 `acb999d9471df4c747f3d7da9ca8c66f21d3601dfde8893bee39d1b07cb4a693`이다.
- 공개 문서와 GLB에서 개별 모델의 재배포 조건을 확인하지 못했다. 원본이나 변환본을 외부에 배포하기 전에 이용 조건을 확인해야 한다.

## 게임용 변환

`gfx/models/portraits/attachments/male_headgear/korean_lia/06/`에 `male_headgear_korean_eafp_06` 이름으로 등록했다.

- 제공된 초상화의 비례를 기준으로 첫 게임용 변환본보다 사모 높이를 약 31%, 양옆 각을 포함한 전체 폭을 약 8% 줄였다. 머리에 닿는 띠의 폭은 대부분 유지하고 윗부분의 모서리와 각 끝을 둥글게 다듬었다.
- 이마와 정수리가 닿지 않도록 앞쪽 깊이와 두 단이 만나는 부분을 조정했다. 좌표축과 면 방향을 변환하고 기존 조선 관모의 `bn_h_skull` 본에 고정했다.
- 사모 좌우의 얇은 각이 양쪽에서 보이도록 반대쪽 면 156개를 추가했다. 최종 메시에는 정점 3,994개와 삼각형 6,195개가 있다.
- 검은 천의 결이 초상화에서 보이도록 색과 밝기를 조정했다. 원본 색상, 노멀, 금속성·거칠기 맵을 게임 셰이더 채널에 맞춰 1024×1024 DDS 세 장으로 변환하고 밉맵을 생성했다.

## 착용 조건

사모와 [운학흉배 단령](../Dallyeong/README.md)은 `eafp_joseon_high_official_clothes_trigger`를 공유한다. 한국 문화를 주류 문화로 둔 군주국에서 정부에 참여한 이해집단의 한국 문화 성인 남성 지도자에게 함께 적용한다. 군주, 후계자, 흥선대원군은 제외한다. 군부 지도자나 장군·제독을 겸해도 관복이 우선하며 갓, 전립, 등채는 함께 쓰지 않는다. 대한제국 선포 또는 Western Clothes Redux의 서구화 이후에는 적용하지 않는다.

## 옆머리 관통 보정

`gfx/portraits/portrait_modifiers/eafp_headgear.txt`의 `eafp_korean_samo_headgear`에서 사모를 쓴 동안만 `male_hair_european_04`를 지정한다. 사모의 기존 `cap1` 태그가 바닐라의 `male_hair_european_04_cap1` 메시를 선택한다. 다른 머리 모양은 같은 태그에도 다른 메시를 쓸 수 있다.

머리 골격의 Y=50cm 단면에서 모자용 머리카락의 폭은 17.59cm다. 사모 띠의 바깥 폭을 17.33cm에서 18.97cm로 넓히고 뒤쪽 아랫단을 최대 약 2.8cm 내려 머리카락이 끝나는 선을 덮었다. 이마 앞쪽, 정수리, 양쪽 각 끝의 위치와 전체 폭 41.85cm는 유지했다. 원본 GLB, UV, 골격 가중치와 DDS는 바꾸지 않았다.

### 다시 만들고 검사하기

저장소 뿌리에서 실행한다. [build.py](build.py)는 Python, NumPy, Pillow와 Git을 사용한다. 커밋 `3bc702d32`에서 변환 직후의 메시를 읽어 게임용 파일을 갱신한다. Git 이력이 없으면 `--source`로 같은 원본 메시를, 별도 파일에 쓰려면 `--output`으로 출력 경로를 지정한다. 이미 보정한 파일에는 다시 적용하지 않는다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
$blender = 'E:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
python -B docs/art/Samo/build.py
& $blender -b --factory-startup --python-exit-code 2 -P docs/art/Samo/check_fit.py -- $game
```

[check_fit.py](check_fit.py)는 기본·마른 체형(100%)·비만 체형(45%)에서 정지 자세와 대기 동작 17개의 처음·중간·끝을 검사한다. 사모가 머리, 머리카락, 단령과 교차하지 않아야 한다. 기본 두상의 폭과 깊이를 3%, 6% 키운 경우도 확인한다. `$game` 뒤에 보정 전 메시 경로를 주면 정지 자세에서 머리카락과 교차하는 삼각형 395쌍이 검출된다.

Blender 4.5.3과 게임 1.15.3에서 같은 카메라로 비교했을 때, `idle1_1` 첫 프레임의 오른쪽 측면(방위 270°, 고도 3°)에서 7.08cm²로 검출되던 옆머리 관통이 사라졌다. 착용 렌더는 `render_masks.py`의 `--hair european_04_cap1`을 사용했다. 게임 내 모든 인물의 DNA를 시험한 결과는 아니다.
