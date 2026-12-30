# 장식과 소품이 등록된 위치

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다. 그림만 보고 유전자를 짐작하기 어려운 물건을 모았다.

## 물건별 유전자와 부착점

액세서리 파일은 `game/gfx/portraits/accessories/` 기준이다. `game/common/genes/02_genes_accessories_hairstyles.txt`의 주석에는 `gfx/portrait/accessories/`라고 적혀 있으나 실제 폴더는 `portraits`다.

| 물건 | `gene`과 `template` | 액세서리 키와 부착점 |
| --- | --- | --- |
| 조선 선동가의 갓 | `headgear`, `korean_headgear_agitators` | `headgear.txt`의 `male_headgear_korean_agitator_01`은 `shared_pose_entity = head` |
| 왕관 | `headgear`, `crown` | `headgear.txt`의 `female_headgear_power_blocks_01`은 `head`, `set_tags = "headgear"` |
| 머리 모양에 포함된 장식 | `hairstyles`, `korean_emperess_hair` | `hairstyles.txt`의 `female_hair_korean_emperess_01`은 `head` |
| 인도 왕실 모자에 단 초상 장식 | `power_blocks`, `male_necklace_indian_headgear_01` | `props.txt`의 `male_necklace_indian_headgear_01`은 `head` |
| 안경 | `props`, `glasses_02` | `props.txt`의 `props_glasses_02`는 `head` |
| 훈장 | `medals`, `generic_medals` | `clothes.txt`의 `male_medals_generic_01_02`는 `shared_pose_entity = torso` |
| 군도, 소총 | `props`, 각각 `gene_saber_01`과 `gene_rifle_01` | `props.txt`의 `prop_saber`는 왼손 `node = "bn_l_prop"`, `prop_rifle`은 오른손 `node = "bn_r_prop"` |
| 펜 | `props`, `gene_pen_01` | `props.txt`의 `prop_pen`은 `head` |
| 포대기에 싼 아기 | `props`, `gene_swaddled_baby_01` | `props.txt`의 `prop_swaddled_baby_01`은 `torso` |

`game/gfx/portraits/portraitsettings.txt`에서 `root = torso`다. `attach`의 `what = head`와 `where = torso`는 머리와 몸통을 잇고, 첫 `joint_attachment`는 몸통의 `bn_sp_thoracic`과 머리의 `head_root`를 짝짓는다. 소품 위치를 고칠 때 이 골격 연결은 건드리지 않고 액세서리의 `node`를 고친다.

## 머리 장식

- **머리 모양에 포함된 장식.** `game/gfx/portraits/portrait_modifiers/01_hairstyles.txt`의 `korean_queen_hairstyle`은 `mode = replace`로 `game/common/genes/02_genes_accessories_hairstyles.txt`의 `korean_emperess_hair`를 쓴다. `emperess` 철자를 유지한다. `game/gfx/models/portraits/attachments/female_hair/korean/emperess_01/female_hair_korean_emperess_01.asset`에서 `meshsettings`의 `index = 0`은 머리카락, `index = 1`은 머리 장식이다. 장식만 사라지면 두 번째 재질을 본다.
- **따로 붙이는 장식.** `game/gfx/portraits/portrait_modifiers/01_headgear.txt`의 `historical_india_royalty_03_headgear_british_addenda`는 한 `dna_modifiers` 안에 `headgear`의 `indian_royalty_03`과 `power_blocks`의 장식을 함께 둔다. 주석에는 이 초상 장식이 `male_headgear_indian_royalty_03`에만 맞는다고 적혀 있다. `power_blocks`와 `medals`는 `game/common/genes/97_genes_accessories_clothes.txt`에 있다.

## 안경

`game/gfx/portraits/portrait_modifiers/01_accessories.txt`의 `historical_glasses_wearer`가 `glasses_02`에서 `props_glasses_02`를 지정한다. `has_dlc_feature = ip2_cosmetics`와 인물 템플릿 조건도 확인한다. `game/common/genes/04_genes_accessories_misc.txt`에서 `glasses_02`의 여성 칸은 비어 있다. `power_bloc_research_female_glasses`가 쓰는 `female_glasses` 템플릿에는 남녀 후보가 모두 있다. 여성용 `female_glasses` 정의는 `props.txt`가 아니라 `headgear.txt`에 있다.

## 훈장과 예복 장식

- **인물별 지정.** `01_accessories.txt`의 `historical_reza_pahlavi_stage_one`은 인물과 통치자 여부를 함께 본다. `generic_medals`의 남성 목록에는 `empty`도 있으므로 특정 모양을 고를 때는 이 예처럼 `accessory = male_medals_generic_01_02`를 쓴다.
- **옷 후보와 겹치는 경우.** `game/gfx/portraits/portrait_modifiers/01_clothes.txt`의 `historical_stalin_military_clothes`처럼 옷 후보에도 `gene = medals`가 들어간다. 훈장이 겹치면 두 파일을 함께 검색한다.
- **모드에서 훈장과 병풍을 함께 보이기.** 같은 그룹의 후보는 하나만 뽑히므로 `mod/gfx/portraits/portrait_modifiers/eafp_accessories.txt`는 병풍의 `eafp_accessories`와 장식의 `eafp_uniform_accessories`를 나눈다. `eafp_korean_daewonsu_accessories` 후보의 조건은 `eafp_korean_empire_daewonsu_trigger`다. `mod/common/genes/eafp_genes_korean_flavor.txt`의 `eafp_uniform_badge`에서 `eafp_korean_daewonsu_badge`를 찾는다. `mod/gfx/portraits/accessories/eafp_korean_acc.txt`에서 `male_accessory_korean_badge`와 패용 예도 `male_accessory_korean_sword`는 `torso`, 병풍 `eafp_korean_canvas`는 `camera_torso_look_at` 노드에 붙는다.
