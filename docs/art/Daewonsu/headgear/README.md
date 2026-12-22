# 대한제국 대원수 예복 모자

[고종과 순종의 군복 사진에 대한 국립고궁박물관 도록 해설](https://www.gogung.go.kr/ebook/access/ecatalogt.jsp?Dir=193&callmode=admin&catimage=&eclang=ko&start=92&um=s)에서 앞면의 이화문과 이를 두른 가지를 확인했다. [한국학중앙연구원의 고증 기록](https://dh.aks.ac.kr/hanyang2/wiki/index.php/대한제국_대원수예복_모자)은 덕수궁관리소의 재현품과 국립고궁박물관 소장 사진 고궁543을 참고한다.

[연구원의 공개 GLB](https://dh.aks.ac.kr/hanyang2/glb/복식/3D-대한제국_대원수예복_모자.glb)를 정면·사선·측면·뒷면으로 렌더링해 투구와 목가리개 비례, 띠의 배치, 정수리의 새 장식을 검토했다. 원본의 재배포 조건을 확인하지 못해 이 폴더에는 직접 모델링한 형상과 자체 생성한 재질만 수록했다. 새의 세부 형태, 가죽의 결, 금속의 색과 문양의 깊이는 초상화 크기에서 알아볼 수 있도록 추정했다. 차양의 투각은 얕은 음영과 굴곡으로 단순화했다.

이화문은 꽃잎마다 가장자리를 파고 가운데 꽃술 스무 개를 돌려 배치했다. 금속 차양에는 두 줄의 파형 음각과 장식 못을 넣었다. 새 장식에는 은빛의 겹날개와 굽은 부리를 만들었다. 검은 가죽의 결은 작은 요철과 부분별 거칠기 차이로 표현했다.

착용감을 맞추기 위해 차양과 옆 장식을 포함한 전체 폭을 21.86cm에서 20.02cm로 줄였다. 차양 앞끝을 7.9mm 뒤로 당기고 이마선을 3.4mm, 정수리 장식을 6.7mm 낮췄다. 뒤통수에는 여유를 남기고 머리카락과 맞닿던 띠 안쪽과 고정쇠를 얇게 만들었다. 게임의 메이지 황제 대례복과 군모 배색을 참고해 가죽을 남색이 도는 검정으로 바꾸고 금속의 주황빛과 광택을 줄였다.

![대원수 예모 정면과 사선](Daewonsu_Yemo.png)

## 파일과 제작 방법

- [Daewonsu_Yemo.glb](Daewonsu_Yemo.glb)는 미터 단위의 편집용 모델이다. 색상·노멀·금속성 및 거칠기 맵을 내장한다. 함께 있는 PNG는 Blender에서 GLB를 렌더링한 미리보기다.
- [게임용 파일](../../../../gfx/models/portraits/attachments/male_headgear/korean_lia/08)은 정점 13,913개와 삼각형 21,212개로 구성된다. 07번 대례모와 같은 두상 골격의 `bn_h_skull`에 고정했다. 색상·노멀·재질 DDS는 1024×1024 BC3이며 각각 밉맵 11단계를 포함한다.
- [build.py](build.py)는 Python 3.10 이상에서 NumPy와 Pillow, Blender 5.3, NVIDIA Texture Tools의 `nvcompress`를 사용한다. 필요하면 환경 변수 `BLENDER`, `NVCOMPRESS`로 각각의 실행 파일 경로를 지정한다. 실행하면 이 폴더의 GLB와 08번의 메시·DDS를 다시 생성한다.
- 제작 중 [occlusion.py](occlusion.py)가 Blender에서 투구와 장식의 표면 정점마다 48개 방향으로 1.7cm 범위의 가림을 계산한다. 이 값을 색상과 거칠기에 반영해 장식이 맞닿는 부분에 음영을 준다.
- [render.py](render.py)와 [check_fit.py](check_fit.py)는 Blender 5.3의 별도 백그라운드 프로세스에서 실행한다. 아래 명령은 이 폴더를 기준으로 작성했다.

```powershell
python build.py
blender --background --factory-startup --python-exit-code 1 -P render.py
blender --background --factory-startup --python-exit-code 1 -P check_fit.py -- "D:/SteamLibrary/steamapps/common/Victoria 3/game"
```

## 검증 범위

Blender에서 설치된 기본 남성 두상과 폭·깊이를 각각 3%, 6% 늘린 시험용 두상, 예모 착용 시의 `male_hair_european_04_cap1` 머리카락을 검사했다. 세 두상 모두 예모와 교차한 삼각형 쌍이 없었다. 기본 자세에서 머리카락과 띠 안쪽·고정쇠가 교차한 삼각형 쌍은 수정 전 27개에서 수정 후 0개로 줄었다. 남성 대기 동작 17종의 처음·중간·마지막 프레임에서도 이 머리카락이 예모와 교차하지 않았다. 다른 머리 모양과 모든 얼굴 조합은 검증 범위에 포함되지 않는다.
