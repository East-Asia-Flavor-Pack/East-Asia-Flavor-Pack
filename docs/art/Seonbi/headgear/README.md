# 재야 유학자의 관

조선 후기 남성 초상화용 관 세 점이다. 외부 모형과 사진 텍스처를 쓰지 않고, 다음 자료를 바탕으로 윤곽과 직조 무늬를 만들었다. 개별 유물의 실측 복원과는 차이가 있다.

| 번호 | 형식과 참고 자료 | 모델에 반영한 특징 |
| --- | --- | --- |
| 09 | [정자관 · 한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0050823), [국립국악원](https://www.gugak.go.kr/ency/topic/view/1292) | 높이 약 18.6cm의 이층 관이다. 두 겹의 말총 관체가 옆으로 벌어지며, 산 모양으로 휘어진 윗변에 가는 끈을 둘렀다. |
| 10 | [복건 · 한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0023642), [한국민속대백과사전](https://folkency.nfm.go.kr/topic/detail/7037) | 성인의 검은 비단 복건이다. 이마의 맞주름, 둥글게 감싼 뒷머리, 귀 위에서 뒤로 이어지는 두 끈, 등을 덮는 드림을 구분했다. |
| 11 | [방건 · 한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0021659), [한국민속대백과사전](https://folkency.nfm.go.kr/kr/topic/detail/7021) | 윗면이 트인 사각 관체에 마름모꼴 말총 무늬를 넣고 모서리를 감쌌다. 관의 아랫둘레는 둥글게 잡아 머리에 맞췄다. |

09와 11은 말총 사이로 상투와 속모가 보인다. 10은 초상화에서 비단의 주름과 띠가 구별되도록 남빛을 살짝 더했다. 세 모델의 머리 뼈는 `bn_h_skull`이며, 모자용 머리카락 `male_hair_european_04_cap1`을 기준으로 맞췄다. 복건의 드림은 아래로 갈수록 `head_root`의 영향을 받도록 했다. 고개를 돌릴 때도 드림의 아랫단이 등을 따라 움직인다.

## 바닐라 두상에 맞춘 치수

바닐라의 `gfx/portraits/portrait_modifiers/01_headgear.txt`에서 조선인 전용 갓 `male_headgear_korean_agitator_01`은 선동가에 한해 배정된다. 일반 조선 남성 전체에 적용되는 전용 관은 없다. 갓의 넓은 챙은 두상 치수와 관련이 적어 귀 앞의 끈이 지나는 높이에서 비교했다. 머리 골격 좌표 Y=50cm에서 두 끈의 바깥 폭은 18.02cm, 선비 초상화에 쓰는 바닐라 `male_hair_european_04_cap1` 머리카락 폭은 17.59cm다.

이마 쪽 아랫단을 약 0.5cm 내리고 관자놀이와 뒷머리의 여유를 따로 조절했다. 아래 수치는 게임 메시 단면의 좌우 폭이며 단위는 cm다. 정자관은 옆으로 벌어지는 두 층을 살리고 복건은 정수리 쪽을 둥글게 좁혔다. 방건은 윗부분의 네 모서리를 살려 옆면을 곧게 세웠다.

| 관 | Y=50 조정 전 → 후 | Y=55 조정 전 → 후 | 전체 최대 폭 조정 전 → 후 |
| --- | --- | --- | --- |
| 정자관 | 19.33 → 18.99 | 22.29 → 20.99 | 31.67 → 26.97 |
| 복건 | 20.01 → 19.11 | 19.81 → 17.33 | 20.96 → 19.79 |
| 방건 | 19.10 → 18.42 | 19.17 → 18.39 | 20.29 → 18.76 |

## 생성과 검사

저장소 최상위 폴더에서 실행한다. 생성에는 Python, NumPy, Pillow와 NVIDIA Texture Tools의 `nvcompress`가 필요하다. 명령 검색 경로에 실행 파일이 없다면 환경 변수 `NVCOMPRESS`에 경로를 지정한다.

```powershell
python -B docs/art/Seonbi/headgear/build.py
blender --background --factory-startup --python-exit-code 1 -P docs/art/Seonbi/headgear/check_fit.py -- 'D:\SteamLibrary\steamapps\common\Victoria 3\game' --robes
blender --background --factory-startup --python-exit-code 1 -P docs/art/Seonbi/headgear/check_fit.py -- 'D:\SteamLibrary\steamapps\common\Victoria 3\game' --all --compare
```

`build.py`는 기존 모드 07번 관의 뼈대를 사용한다. `gfx/models/portraits/attachments/male_headgear/korean_lia` 아래의 09, 10, 11 폴더에 각 모델의 메시, 엔티티와 1024×1024 BC3 DDS 세 장을 다시 쓴다.

`check_fit.py`는 설치된 게임에서 남성 머리 및 머리카락을 읽는다. 기본 머리, 폭과 깊이를 함께 3% 및 6% 늘린 머리, 동아시아형 95%, 해당 동아시아형의 비만 45% 및 마른 체형 100%, 모자용 머리카락을 각각 검사한다. 세 모델 모두 일곱 조건에서 교차 삼각형 쌍이 없어야 통과한다.

`--robes`를 붙이면 복건과 심의·도포·중치막이 겹치는지도 검사한다. 기본 체형에 정지 자세와 `idle1_1`부터 `idle8_1`까지 각 동작의 0·30·70프레임을 적용한다. 다른 헤어스타일이나 모든 초상화 DNA와 동작까지 보장하지는 않는다.

`--compare`는 설치된 바닐라 갓의 끈, 모자용 머리카락과 관의 단면 폭을 출력한다. `--all`은 기본형, 마른 체형 100%, 비만 체형 45%에 게임의 대기 동작 17개를 적용하고 처음·중간·끝 프레임에서 검사한다. 한 프레임에서 세 관과 두상·머리카락의 여섯 쌍, 복건과 세 옷의 세 쌍을 검사해 총 1,377번 비교한다.
