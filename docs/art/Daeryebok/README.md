# 1900년제도 칙임관 1등 대례복

## 원본과 고증

한국학중앙연구원 한양도성 타임머신의 [3D모델링 복식 목록](https://dh.aks.ac.kr/hanyang2/wiki/index.php/3D%EB%AA%A8%EB%8D%B8%EB%A7%81-%EB%B3%B5%EC%8B%9D)에서 2026년 12월 13일에 받은 GLB 두 개를 그대로 보관했다. 상의는 칙임관 1등용이고 바지는 칙임관 공통이다.

| 부위 | 고증 문서 | 원본 | SHA-256 |
| --- | --- | --- | --- |
| 상의 | [1900년제도 칙임관1등 대례복 상의](https://dh.aks.ac.kr/hanyang2/wiki/index.php/1900%EB%85%84%EC%A0%9C%EB%8F%84_%EC%B9%99%EC%9E%84%EA%B4%801%EB%93%B1_%EB%8C%80%EB%A1%80%EB%B3%B5_%EC%83%81%EC%9D%98) | [GLB](https://dh.aks.ac.kr/hanyang2/glb/%EB%B3%B5%EC%8B%9D/3D-1900%EB%85%84%EC%A0%9C%EB%8F%84_%EC%B9%99%EC%9E%84%EA%B4%801%EB%93%B1_%EB%8C%80%EB%A1%80%EB%B3%B5_%EC%83%81%EC%9D%98.glb) | `1186d9669e6c760267a3daca2893dbf27284dea7e4e8d0d56188eca370184761` |
| 하의 | [1900년제도 칙임관 대례복 바지](https://dh.aks.ac.kr/hanyang2/wiki/index.php/1900%EB%85%84%EC%A0%9C%EB%8F%84_%EC%B9%99%EC%9E%84%EA%B4%80_%EB%8C%80%EB%A1%80%EB%B3%B5_%EB%B0%94%EC%A7%80) | [GLB](https://dh.aks.ac.kr/hanyang2/glb/%EB%B3%B5%EC%8B%9D/3D-1900%EB%85%84%EC%A0%9C%EB%8F%84_%EC%B9%99%EC%9E%84%EA%B4%80_%EB%8C%80%EB%A1%80%EB%B3%B5_%EB%B0%94%EC%A7%80.glb) | `357cf77adceb62da208d24831565095e89a362187c6ecf592805efbc27a3407c` |

공개 문서와 GLB의 메타데이터에서 이 두 모델에 대한 별도 재배포 조건을 확인하지 못했다. 원본 또는 변환본을 외부에 공개하기 전 이용 조건을 확인해야 한다.

## 변환과 적용

- `gfx/models/portraits/attachments/male_outfits/korean/daeryebok_1900/`에서 상의와 바지를 한 벌로 구성한다. 제공된 사진의 허리선, 앞단과 뒷자락 길이, 자수와 바지 금선의 색을 참고했다. 사진은 게임 텍스처에 포함하지 않았다.
- 두 원본의 무궁화 자수, 단추, 푸른 깃과 소맷동을 살렸다. 흰 셔츠 앞판과 검은 구두를 추가하고 가슴 훈장은 제외했다. 허리의 별도 장신구는 포함하지 않았다.
- 게임의 남성 골격과 대기 자세에 맞춰 어깨와 소매, 바지를 조정했다. 기본 메시와 체형별 메시 6개를 만들고 두 벌의 원본 텍스처를 색상·노멀·재질 DDS 세 장으로 합쳤다. 자수 외곽의 투명도에는 `portrait_attachment_alpha_to_coverage` 셰이더를 사용한다.
- `eafp_korean_empire_daeryebok_trigger`는 기본 게임에서 복식이 바뀌는 대한제국 선포 변수 `KOR_korean_empire_declared`를 확인한다. 서구화 호환 모드의 `WCR_westernized_nation`만으로는 활성화되지 않는다. 1900년은 복식 제도의 명칭으로, 연도 제한은 없다.
- 칙임관 등급을 별도로 판별할 수 없어 한국 문화가 주류인 대한제국 군주정의 한국 문화 성인 남성 정치인을 문관으로 간주한다. 군주, 후계자, 흥선대원군, 장군, 제독과 군부 소속 정치인은 제외한다. 해당 문관은 갓이나 사모를 함께 쓰지 않는다.
