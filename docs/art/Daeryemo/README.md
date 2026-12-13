# 대한제국 칙임관 대례모

## 제작 근거

[한국학중앙연구원 한양도성 타임머신 복식 목록](https://dh.aks.ac.kr/hanyang2/wiki/index.php/3D%EB%AA%A8%EB%8D%B8%EB%A7%81-%EB%B3%B5%EC%8B%9D)에서 1900년제도 문관 대례복의 상의와 바지는 확인했으나, 같은 제도의 칙임관 대례모는 찾지 못했다. 사용자가 제공한 오른쪽 옆모습 사진을 참고해 2026년 12월 13일에 새로 모델링했다. 사진은 모델이나 텍스처에 포함하지 않았다.

- [한국민족문화대백과사전 문관대례복제식](https://encykorea.aks.ac.kr/Article/E0079789)에서 검은 벨벳과 칙임관의 백색 깃털을 확인했다.
- [한국복식학회 문관 대례복 연구](https://kjournal.co.kr/_common/do.php?a=current&aidx=51532&b=11&bidx=4598)에서 모자 크기, 무궁화 측장, 금단추에 관한 제식과 유물 자료를 참고했다.
- 옆모습의 비례와 기울기는 사진을 따랐다. 정면 너비, 윗면의 접힘과 안감은 게임의 남성 머리에 맞게 추정했다. 금실 자수, 단추 무늬와 깃털의 결은 초상화 크기에서 읽히도록 단순화했다.

## 파일

- `Daeryemo_Chigimgwan_1900.glb`는 Blender에서 편집할 수 있는 미터 단위 모델이다. 몸체와 안감, 측장, 깃털 등 14개 부품과 내장 텍스처가 있다. 게임 골격은 포함하지 않는다.
- 모드 파일은 `gfx/models/portraits/attachments/male_headgear/korean_lia/07/`에 있다. 게임용 메시는 정점 11,074개, 삼각형 16,512개로 구성했다. 기존 03 관모의 골격에서 `bn_h_skull`에 고정했으며 1024×1024 DDS 세 장과 깃털의 투명도를 처리하는 `portrait_attachment_alpha_to_coverage` 셰이더를 사용한다.
- `eafp_korean_daeryemo_headgear`의 인덱스는 206이다. 대한제국의 칙임관 1등 대례복과 같은 `eafp_korean_empire_daeryebok_trigger`를 사용한다. 대례복을 입는 성인 남성 문관에게 자동으로 적용되며 황제, 후계자, 흥선대원군, 장군, 제독과 군부 정치인은 제외한다.
