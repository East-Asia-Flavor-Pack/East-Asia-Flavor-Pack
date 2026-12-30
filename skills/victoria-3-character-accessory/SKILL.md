---
name: victoria-3-character-accessory
description: Victoria 3 동아시아 플레이버 팩에서 인물의 모자·머리 장식·안경·훈장·손 소품을 추가하거나 머리카락 관통, 소품 위치와 이벤트 초상의 동작을 고칠 때 쓰는 victoria-3-character-accessory 스킬. character accessory, headgear, props, common/genes, gfx/portraits/accessories, portrait_modifiers, portrait_animations, gfx/models/portraits/attachments에서 부착점과 태그를 대조한다.
---

# 빅토리아 3 인물 액세서리

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

- **누가 무엇을 착용하는지** 바꿀 때는 `portrait_modifiers`의 후보와 조건부터 찾는다. [조선 선동가의 갓과 모자 빈 틀](references/headgear.md)에서 착용 조건부터 머리카락과 모델까지 대조한다.
- **손에 든 물건이나 자세**를 바꿀 때는 화면이 요청한 동작부터 찾는다. [전투의 군도, 이벤트의 두 지휘관, 모드의 등채와 빈 틀](references/hand-props.md)에서 같은 자세를 쓰는 화면까지 확인한다.

옷과 공통인 메시·재질·무늬 등록은 [인물 복장](../victoria-3-character-outfit/SKILL.md)에 맡긴다. 편집과 검증의 공통 규칙은 [모드 작업 지침](../victoria-3-modding/SKILL.md), 화면 문안은 [현지화 지침](../victoria-3-text-writing/SKILL.md)을 따른다.

## 부착 위치 고르기

`game/gfx/portraits/portraitsettings.txt`에서 `root = torso`다. `attach`의 `what = head`와 `where = torso`는 머리와 몸통을 잇는다. 첫 `joint_attachment`는 몸통의 `bn_sp_thoracic`과 머리의 `head_root`를 짝짓는다. 손 소품의 위치는 이 골격 연결을 그대로 두고 아래의 `node`에서 정한다.

`game/gfx/portraits/accessories/`에서 물건의 키를 찾고 그 안의 `entity`를 읽는다. `required_tags` 다음에 자세를 공유할 `shared_pose_entity` 또는 부착할 `node`가 오고, 안쪽 `entity`에 모델의 이름을 쓴다. 표의 파일은 이 폴더 기준이다. `game/common/genes/02_genes_accessories_hairstyles.txt`의 주석에는 `gfx/portrait/accessories/`라고 적혀 있으나 실제 폴더는 `portraits`다.

| 물건 | `gene`과 `template` | 액세서리 키와 부착점 |
| --- | --- | --- |
| 조선 선동가의 갓 | `headgear`, `korean_headgear_agitators` | `headgear.txt`의 `male_headgear_korean_agitator_01`은 `shared_pose_entity = head` |
| 왕관 | `headgear`, `crown` | `headgear.txt`의 `female_headgear_power_blocks_01`은 `head`, `set_tags = "headgear"` |
| 머리 모양에 포함된 장식 | `hairstyles`, `korean_emperess_hair` | `hairstyles.txt`의 `female_hair_korean_emperess_01`은 `head` |
| 인도 왕실 모자에 단 초상 장식 | `power_blocks`, `male_necklace_indian_headgear_01` | `props.txt`의 `male_necklace_indian_headgear_01`은 `head` |
| 안경 | `props`, `glasses_02` | `props.txt`의 `props_glasses_02`는 `head` |
| 훈장 | `medals`, `generic_medals` | `clothes.txt`의 `male_medals_generic_01_02`는 `shared_pose_entity = torso` |
| 군도, 소총 | `props`, 각각 `gene_saber_01`과 `gene_rifle_01` | `props.txt`의 `prop_saber`는 왼손 `node = "bn_l_prop"`, `prop_rifle`은 오른손 `node = "bn_r_prop"` |

`props.txt`의 `prop_pen`은 `head`, `prop_swaddled_baby_01`은 `torso`를 쓴다. 같은 `prop_large_sack_entity`도 `prop_large_sack`은 오른손, `female_prop_large_sack`은 왼손에 붙인다. 물건 이름으로 손을 정하면 이런 차이를 놓친다.

바닐라 갓과 군도는 액세서리 `<키>`에 `<키>_entity`, `<키>_mesh`, `<키>Shape`를 맞추고 텍스처에는 `_diffuse.dds`, `_normal.dds`, `_properties.dds`를 붙인다.
새 `.asset`에서 갓처럼 체형에 따라 변하는 모자는 `head_bs_fat_head`와 `head_bs_gaunt_head` 두 줄을 `attribute`로 연결하고, 군도·등채 같은 손 소품은 `attribute`를 생략한다.

### 장식이 어느 파일에 속하는지 모를 때

- **머리 장식**은 그림과 유전자 이름이 다를 수 있다. `game/gfx/portraits/portrait_modifiers/01_hairstyles.txt`의 `korean_queen_hairstyle`은 `mode = replace`로 `game/common/genes/02_genes_accessories_hairstyles.txt`의 `korean_emperess_hair`를 쓴다. `emperess` 철자를 유지한다. 여성 후보의 `game/gfx/models/portraits/attachments/female_hair/korean/emperess_01/female_hair_korean_emperess_01.asset`에서 `meshsettings`의 `index = 0`은 머리카락, `index = 1`은 머리 장식이다. 장식만 사라지면 두 번째 재질을 본다.
- **따로 붙이는 장식**은 `game/gfx/portraits/portrait_modifiers/01_headgear.txt`의 `historical_india_royalty_03_headgear_british_addenda`를 본다. 한 `dna_modifiers` 안에 `headgear`의 `indian_royalty_03`과 `power_blocks`의 장식을 함께 둔다. 주석에는 이 초상 장식이 `male_headgear_indian_royalty_03`에만 맞는다고 적혀 있다. `power_blocks`와 `medals`는 `game/common/genes/97_genes_accessories_clothes.txt`에 있다.
- **안경**은 `game/gfx/portraits/portrait_modifiers/01_accessories.txt`의 `historical_glasses_wearer`가 `glasses_02`에서 `props_glasses_02`를 지정한다. `has_dlc_feature = ip2_cosmetics`와 인물 템플릿 조건도 확인한다. `game/common/genes/04_genes_accessories_misc.txt`에서 `glasses_02`의 여성 칸은 비어 있다. `power_bloc_research_female_glasses`가 쓰는 `female_glasses` 템플릿에는 남녀 후보가 모두 있다. 여성용 `female_glasses` 정의는 `headgear.txt`에 있다.
- **훈장**은 `01_accessories.txt`의 `historical_reza_pahlavi_stage_one`처럼 인물과 통치자 여부를 보고 정할 수 있다. `generic_medals`의 남성 목록에는 `empty`도 있으므로 특정 모양을 고를 때는 이 예의 `accessory = male_medals_generic_01_02`를 본다. `game/gfx/portraits/portrait_modifiers/01_clothes.txt`의 `historical_stalin_military_clothes`처럼 옷에도 `gene = medals`가 들어간다. 겹칠 때는 두 파일을 함께 검색한다.

## 착용 조건과 기본값 구분하기

1. **선택 그룹을 먼저 찾는다.** `01_headgear.txt`의 `headgear`와 `01_accessories.txt`의 `accessories`는 각각 `usage = game`, `selection_behavior = weighted_random`이다. `headgear`는 `fallback = no_headgear`를 명시한다. `accessories`의 `fallback` 줄은 주석이다. 모자 쪽 기본값을 다른 그룹에 복사하지 않는다.
2. **후보의 가중치를 읽는다.** 갓 후보 `korean_agitator_headgear`의 `weight`는 `base = 0`에서 두 트리거가 모두 맞을 때 `add = 100`을 더한다. 같은 그룹의 `no_headgear`도 조건부 가중치를 갖는다. 큰 값도 착용을 보장하지 않는다. 인물 조건은 `scope:character`, 주민 조건은 `scope:pop`까지 들어가 확인한다.
3. **물건을 좁힌다.** `dna_modifiers` 안의 `accessory`에 `mode`, `gene`, `template`을 쓰고 원본에 따라 `range`, `value` 또는 안쪽 `accessory`를 둔다. 갓은 `range = { 0 1 }`, 군도는 `value = 1.0`, 위 훈장은 특정 키를 쓴다. 이 자리에 착용 확률을 쓰지 않는다. 템플릿 안 숫자도 구분한다. `index`는 템플릿 번호이고 `1 = empty`의 왼쪽 수는 후보 가중치다.
4. **유전자와 대상 칸을 확인한다.** `game/common/genes/98_genes_accessories_headgear.txt`의 `headgear`는 `special_genes` 안의 `accessory_genes`에 있다. `no_headgear`는 `index = 1`이고 `male`의 `empty`를 나머지 칸도 쓴다. `04_genes_accessories_misc.txt`의 `props`는 최상위 `accessory_genes`에 있고 `no_prop`이 `index = 0`이다. 두 유전자 모두 `inheritable = no`다. `boy = male`처럼 다른 칸을 가리키는지, 칸이 비었는지 구분한다.

## 모자와 머리카락 맞추기

모자가 `set_tags`로 주는 태그를 머리카락 쪽 `required_tags`에서 찾는다. 아래 바닐라 갓은 `cap1`을 준다. 갓 자체의 `required_tags = ""`는 그대로 둔다. `mod/gfx/portraits/accessories/eafp_headgear.txt`의 양반 갓 `male_headgear_korean_eafp_01`에는 `set_tags`가 없다. 같은 종류의 모자라도 각각 확인한다.

```txt
# 출처: game/gfx/portraits/accessories/headgear.txt
male_headgear_korean_agitator_01 = {
	set_tags ="cap1"
	entity = { required_tags = ""					shared_pose_entity = head		entity = "male_headgear_korean_agitator_01_entity" }
}
```

```txt
# 출처: game/gfx/portraits/accessories/hairstyles.txt
male_hair_european_04 = {
	entity = { required_tags = "no_hair"			shared_pose_entity = head		 }
	entity = { required_tags = "cap1"				shared_pose_entity = head		entity = "male_hair_european_04_cap1_entity" }
	entity = { required_tags = "pope_cap1"				shared_pose_entity = head	entity = "male_hair_european_05_entity" }
	entity = { required_tags = ""					shared_pose_entity = head		entity = "male_hair_european_04_entity" }
	
}
```

`male_hair_european_04`에서 `no_hair` 행에는 모델 이름이 없고, `cap1`은 모자용 머리카락, `pope_cap1`은 다른 머리 모양을 가리킨다. 빈 태그의 기본 행은 마지막에 둔다. `male_hair_chinese_01`에는 `cap1` 행이 없다. 모자에 태그를 더해도 그 머리에 맞는 모델이 생기지는 않는다. `female_hair_european_04`에는 `bonnet`, `headgear`, `slavic_common_01` 분기가 있다. 실제로 선택된 머리 모양의 분기를 기준으로 한다.

`no_hair`라는 이름은 두 곳에서 다른 역할을 한다. 위에서는 태그다. `game/gfx/portraits/portrait_modifiers/01_hairstyles.txt`에서는 `fallback = no_hair`가 같은 그룹의 후보를 가리킨다. 그 후보가 쓰는 `hairstyles` 템플릿은 `no_hairstyles`다.

`game/common/genes/99_genes_special.txt`의 `gene_shrink_body`는 `shrink_arms` 등 몸의 변형을 다룬다. `pose` 안의 자세 예는 주석이다. 머리카락은 위 두 액세서리 파일에서, 소품 동작은 아래 동작 파일에서 고친다.

## 손 소품과 이벤트 초상 연결하기

1. `game/gfx/portraits/portrait_animations/animations.txt`에서 화면이 요청하는 그룹과 성별·연령 칸을 연다. `commander_vs_left`의 `male` 기본 자세는 머리와 몸통 모두 `idle_entry`다. 군도 후보 `general_vs_left_saber`는 `animation`에 `head`와 `torso`를 따로 주고 같은 후보의 `portrait_modifier`에 `animations_props = saber_attachment`를 둔다.
2. `game/gfx/portraits/portrait_modifiers/01_animation_props.txt`의 `animations_props`는 `usage = none`이다. 여기서 `saber_attachment`가 `props`의 `gene_saber_01`을 지정한다. 소품이 필요한 자세에만 이 후보를 연결한다. 손을 편 동작에 같은 물건을 붙이면 손잡이가 손 밖에 남을 수 있다.
3. **이벤트에서는 창과 인물을 지정한다.** `game/events/commander_events.txt`의 `commander_events.4`는 `gui_window = event_window_2char`와 `left_icon`, `right_icon`을 쓴다. `game/gui/eventwindow.gui`의 이 창은 두 인물을 `game/gui/shared/character.gui`의 `character_portrait_duel_01`과 `character_portrait_duel_02`로 표시한다. 두 `Character.GetAnimatedPortrait` 호출의 세 번째 인수는 `idle`이다. 이 창에서 등채를 보이려면 `idle`의 해당 인물 후보에 `animation`과 `portrait_modifier`가 함께 있는지 본다.
4. **이벤트에만 보일지 확인한다.** `idle`을 쓰는 다른 화면에서도 조건이 맞을 수 있다. `game/events/` 아래 `.txt` 348개에서 행 첫 키로 `animation`을 대입한 예는 0건이다. `animations.txt`의 `Event Animations` 아래 감정 예도 주석이다. 이벤트 본문에서 직접 동작을 고정하는 문법은 확인하지 못했다. 전용 창의 초상 호출은 [GUI 패널](../victoria-3-gui-panel/SKILL.md), 창과 인물의 연결은 [이벤트 스크립트](../victoria-3-event/SKILL.md)에서 확인한다.

## 모드에 적용하고 확인하기

모드에서는 기존 파일의 해당 후보를 먼저 고친다. 새 동작을 별도 파일로 나눌 때는 `mod/gfx/portraits/portrait_animations/zz_eafp_*.txt` 두 파일처럼 대상 이름을 붙인다. 동작 그룹에는 `INJECT:idle`처럼 확장할 그룹을 쓰고 그 안의 새 후보에는 `eafp_`를 붙인다.

- **전립과 갓이 겹친다.** `mod/gfx/portraits/portrait_modifiers/eafp_headgear.txt`의 `eafp_korean_general_headgear`는 `eafp_headgear`에 전립을 더하고 `hairstyles`를 `east_asian_hairstyles`의 `male_hair_european_04`로 바꾼다. 같은 파일의 양반 갓 제외 조건과 `mod/gfx/portraits/portrait_modifiers/eafp_portrait_override.txt`의 `eafp_headgear_override`도 맞춘다. 후자는 바닐라 `headgear`에 `no_headgear`를 지정한다.
- **훈장과 병풍을 함께 표시하려면** 두 후보가 같은 그룹에서 경쟁하는지 확인한다. `mod/gfx/portraits/portrait_modifiers/eafp_accessories.txt`는 병풍의 `eafp_accessories`와 장식의 `eafp_uniform_accessories`를 나눈다. `eafp_korean_daewonsu_accessories` 후보의 조건은 `eafp_korean_empire_daewonsu_trigger`다. `mod/common/genes/eafp_genes_korean_flavor.txt`의 `eafp_uniform_badge`에서 `eafp_korean_daewonsu_badge`를 찾는다. `mod/gfx/portraits/accessories/eafp_korean_acc.txt`에서 `male_accessory_korean_badge`와 패용 예도 `male_accessory_korean_sword`는 `torso`, 병풍 `eafp_korean_canvas`는 `camera_torso_look_at` 노드에 붙는다.
- **등채가 뜨거나 동작이 안 나온다.** `mod/gfx/portraits/portrait_animations/zz_eafp_deungchae.txt`에서 화면별 후보, `weight` 조건, `portrait_modifier`를 차례로 본다. 물건이 보이면 `bn_l_prop`과 `torso = "idle2"`의 조합부터 확인한다. `mod/gfx/portraits/portrait_animations/zz_eafp_seonbi.txt`는 자세만 바꾸며 소품 연결이 없다.

저장소 뿌리에서 다음처럼 실제로 고친 키를 검색한다. 각 후보가 가리킨 그룹·템플릿·액세서리·모델이 이어지고 대상 칸에 의도한 후보가 있어야 한다. 양쪽 대결 자세와 평상시의 호출도 빠짐없이 확인한다. `rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
rg -n 'eafp_deungchae_attachment|eafp_gene_deungchae|eafp_prop_deungchae' common/genes gfx/portraits gfx/models/portraits/attachments/props -g '*.txt' -g '*.asset'
```

전립과 등채를 고쳤다면 [구군복 착용 검사](../../docs/art/Gugunbok/README.md)의 Blender 명령과 [소품별 합격 기준](references/hand-props.md)을 따른다. 게임에서는 [런타임 QA](../victoria-3-runtime-qa/SKILL.md) 절차로 대상 무관과 관복을 입는 정부 참여 이해집단 지도자를 비교한다. 전립과 머리카락이 겹치지 않고, 등채를 든 동안 손이 자루를 놓치지 않아야 한다. 관복을 입을 때는 전립과 등채가 없어야 한다. 평상시와 전투 양쪽, 이벤트 창을 확인한 뒤 `error.log`에 고친 키와 관련된 새 오류가 없어야 한다. 실행하지 못한 화면은 미확인으로 남긴다.
