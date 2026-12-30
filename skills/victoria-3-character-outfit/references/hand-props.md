# 군도와 등채가 손을 따라가는 과정

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다. 자세와 소품을 잇는 순서는 [본문 5절](../SKILL.md#5-손-소품과-이벤트-초상-연결하기)에 있다.

- 전투에서만 어긋나면 **바닐라 군도**에서 화면과 자세 이름을 확인한다.
- 이벤트에서만 안 보이면 **이벤트의 두 지휘관**에서 창이 요청한 동작을 확인한다.
- 새 물건을 달거나 손의 위치를 맞추려면 **모드의 등채**와 마지막 **빈 틀과 검사**를 본다.

## 바닐라 군도

### 전투 화면의 왼쪽 지휘관

`left`는 이 화면에서 공격측 초상의 자리다. 군도를 어느 손에 쥐는지는 뒤의 `node`가 정한다.

```gui
# 출처: game/gui/battle.gui
				character_portrait_front_vs_left = {
					visible = "[And(Character.IsValid, Not(Battle.HasEnded))]"
					datacontext = "[Battle.GetAttackerSide.GetCommander]"
					blockoverride "portrait_icons" {}
				}
```

```gui
# 출처: game/gui/shared/character.gui
	type character_portrait_front_vs_left = character_portrait_base_no_mask {
		size = { 270 360 }
		blockoverride "portrait_size" {
			size = { 350 390 }
		}
		blockoverride "portrait_texture" {
			portrait_texture = "[Character.GetAnimatedPortrait('environment_front_generals_left', 'camera_event_left', 'commander_vs_left', GetPortraitRenderSize(PdxGuiWidget.Self))]"
		}
# (생략)
	}
```

`Character.GetAnimatedPortrait`의 세 번째 인수로 `commander_vs_left`를 찾는다. 남성 칸에서 군도 후보에 머리와 몸통의 자세 이름, 부착할 소품이 함께 있다. 이 후보에는 `weight`가 따로 없다. 같은 칸에 지팡이를 부르는 다른 후보들도 있다.

```txt
# 출처: game/gfx/portraits/portrait_animations/animations.txt
commander_vs_left = {

	male = {
		default = { head = "idle_entry" torso = "idle_entry" }

		general_vs_left_saber= {

			animation = { head = "idle_head_general_vs_left_saber" torso = "idle_body_general_vs_left_saber" }

			portrait_modifier = {
				animations_props = saber_attachment
			}
		}
# (생략)
	}
# (생략)
}
```

### 자세와 실제 동작 파일

`game/gfx/portraits/portraitsettings.txt`의 `male`은 `head`에 `male_head_entity`, `torso`에 `male_body_entity`를 쓴다. 위의 자세 이름으로 각 `entity`의 `state`를 찾는다. 그 줄의 `animation` 값이 `pdxmesh` 안의 `animation`에 적힌 `id`와 맞아야 한다. `type`은 같은 폴더의 `.anim` 파일명이다.

```txt
# 출처: game/gfx/models/portraits/male_head/male_head.asset
pdxmesh = {
	name = "male_head_mesh"
# (생략)
		animation = { id = "head_general_vs_left_saber"						type = "male_head_general_vs_left_saber.anim" }		
# (생략)
}
# (생략)
entity = {
	name = "male_head_entity"
	pdxmesh = "male_head_mesh"
# (생략)
	state = {	name = "idle_head_general_vs_left_saber"				animation = "head_general_vs_left_saber" chance = 10 looping = yes  }
# (생략)
}
```

```txt
# 출처: game/gfx/models/portraits/male_body/male_body.asset
pdxmesh = {
	name = "male_body_mesh"
# (생략)
	animation = { id = "body_general_vs_left_saber"						type = "male_body_general_vs_left_saber.anim" }			
# (생략)
}
# (생략)
entity = {
	name = "male_body_entity"
	pdxmesh = "male_body_mesh"
# (생략)
	state = {	name = "idle_body_general_vs_left_saber"				animation = "body_general_vs_left_saber" chance = 10 looping = yes  }		
# (생략)
}
```

### 자세에 붙이는 물건

`portrait_modifier` 안에서 등호 왼쪽은 그룹, 오른쪽은 그 안의 후보 이름이다. 그룹 `animations_props`와 파일명 `01_animation_props.txt`는 철자가 다르다.

```txt
# 출처: game/gfx/portraits/portrait_modifiers/01_animation_props.txt
animations_props = {
	usage = none
# (생략)
	saber_attachment = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = props
				template = gene_saber_01
				value = 1.0
			}
		}
	}
# (생략)
}
```

`gene_saber_01`은 네 칸이 같은 물건을 참조한다. 이 사실만으로 네 칸에서 같은 동작을 쓴다고 판단할 수는 없다. 위의 `general_vs_left_saber`는 `male` 안에 있다.

```txt
# 출처: game/common/genes/04_genes_accessories_misc.txt
accessory_genes = {
# (생략)
 	props = {
 		inheritable = no
# (생략)
		gene_saber_01 = {
			index = 9
			male = {
				1 = "prop_saber"
			}
			female = male
			boy = male
			girl = male
		}
# (생략)
	}
# (생략)
}
```

```txt
# 출처: game/gfx/portraits/accessories/props.txt
prop_saber = {
	entity = { required_tags = ""					node = "bn_l_prop"		entity = "prop_saber_entity" }	
}
```

`prop_saber_entity`가 가리키는 `prop_saber_mesh`에는 손 이름이 없다. 손을 바꿀 때는 위의 노드와 쥐는 자세를 같이 대조한다.

```txt
# 출처: game/gfx/models/portraits/attachments/props/saber/prop_saber.asset
pdxmesh = {
	name = "prop_saber_mesh"
	file = "prop_saber.mesh"

	meshsettings = {
		name = "prop_saberShape"
		index = 0
		texture_diffuse = "prop_saber_diffuse.dds"
		texture_normal = "prop_saber_normal.dds"
		texture_specular = "prop_saber_properties.dds"
		shader = "portrait_attachment"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}
}

entity = {
	name = "prop_saber_entity"
	pdxmesh = "prop_saber_mesh"
}
```

## 이벤트의 두 지휘관

`commander_events.4`의 `immediate`가 각각 저장한 인물을 `left_icon`과 `right_icon`이 참조한다. 전투와 같은 인물이 나와도 창이 요청하는 동작은 달라질 수 있다.

```txt
# 출처: game/events/commander_events.txt
commander_events.4 = {
	type = country_event
    placement = ROOT
# (생략)
    gui_window = event_window_2char

	left_icon = scope:arguing_commander_one
	right_icon = scope:arguing_commander_two
# (생략)
	immediate = {
		random_scope_character = {
# (생략)
			save_scope_as = arguing_commander_one
# (생략)
		}
# (생략)
		random_scope_character = {
# (생략)
			save_scope_as = arguing_commander_two
# (생략)
		}
	}
# (생략)
}
```

```gui
# 출처: game/gui/eventwindow.gui
event_window = {
	name = "event_window_2char"

	blockoverride "event_content" {
# (생략)
		container = {
			position = { 24 -2 }
			datacontext = "[Event.GetIcon('left_icon')]"

			character_portrait_duel_01 = {
				visible = "[EventIcon.IsPortrait]"
				datacontext = "[EventIcon.GetCharacter]"
				blockoverride "show_hat" {}
				blockoverride "portrait_mask" {
					mask = "gfx/event_pictures/2characters_mask.dds"
				}
				blockoverride "portrait_icons" {}
			}
		}
# (생략)
		container = {
			position = { 251 198 }
			datacontext = "[Event.GetIcon('right_icon')]"

			character_portrait_duel_02 = {
				visible = "[EventIcon.IsPortrait]"
				datacontext = "[EventIcon.GetCharacter]"
				blockoverride "show_hat" {}
				blockoverride "portrait_mask" {
					mask = "gfx/event_pictures/2characters_mask.dds"
				}
				blockoverride "portrait_icons" {}
			}
		}
	}
}
```

```gui
# 출처: game/gui/shared/character.gui
	type character_portrait_duel_01 = character_portrait_base {
# (생략)
		blockoverride "portrait_texture" {
			portrait_texture = "[Character.GetAnimatedPortrait('environment_event_01', 'camera_duel_01', 'idle', GetPortraitRenderSize(PdxGuiWidget.Self))]"
		}
	}
# (생략)
	type character_portrait_duel_02 = character_portrait_base {
# (생략)
		blockoverride "portrait_texture" {
			portrait_texture = "[Character.GetAnimatedPortrait('environment_event_01', 'camera_duel_02', 'idle', GetPortraitRenderSize(PdxGuiWidget.Self))]"
		}
	}
```

이 창은 양쪽 모두 `idle`을 요청한다. `game/events/acceptance_events.txt`의 `acceptance_events.1`은 `event_window_1char_tabloid`를 쓴다. 그 창의 `character_portrait_situation_1char`는 `game/gui/shared/character.gui`에서 `Character.GetPortrait`로 `idle`을 요청한다. 두 창을 비교할 때는 같은 자세가 보이는지와 동작이 재생되는지를 나눠 검사한다.

모자나 손끝이 특정 창에서만 잘리면 카메라와 `portrait_mask`를 먼저 대조한다. `game/gfx/portraits/cameras/portrait_cameras.txt`의 `camera_duel_01`과 `camera_duel_02`는 `camera_torso_look_at`을 기준으로 서로 다른 각도를 쓴다. `game/gui/shared/character.gui`의 `character_portrait_base`에서 `show_hat` 블록의 내용은 `scissor = yes`다. 위의 두 인물 창은 양쪽 모두 이 블록을 비우고 `2characters_mask.dds`를 쓴다. `show_hat`을 모자 착용 조건으로 해석하면 잘림을 놓칠 수 있다.

`idle`에도 군도 후보가 있지만, 아래의 `officers_clothes_pop_trigger`는 `game/common/scripted_triggers/00_clothes_triggers.txt`에서 `exists = scope:pop`과 `is_pop_type = officers`를 확인한다. 같은 파일의 `struggling_pop_trigger`는 `is_in_severe_starvation`을 본다. 두 조건을 장군 인물에게 그대로 쓰면 의도한 대상을 고르지 못한다.

```txt
# 출처: game/gfx/portraits/portrait_animations/animations.txt
idle = {
	male = {
		default = { head = "idle_entry" torso = "idle_entry" }
# (생략)
		saber_pop_idle= {
			animation = { head = "idle_head_pop_saber" torso = "idle_body_saber" }

			weight = {
				base = 0

				modifier = {
					add = 110
					officers_clothes_pop_trigger = yes
					struggling_pop_trigger = no
				}
			}
			portrait_modifier = {
				animations_props = saber_attachment
			}
		}
# (생략)
	}
# (생략)
}
```

이벤트 창에서도 무관에게 소품을 보이려면 아래처럼 `idle`의 인물 후보에 `animation`을 넣고 같은 후보에서 소품을 부른다. 이런 변경은 `idle`을 요청하는 다른 화면에도 영향을 줄 수 있다. 이벤트에서만 다른 동작을 쓰는 예는 찾지 못했다. `game/events/` 아래 `.txt` 348개에서 행 첫 키로 `animation`을 대입한 예는 0건이고, `animations.txt`의 `Event Animations` 아래 감정 예도 주석이다. `game/common/genes/99_genes_special.txt`의 `pose` 안에 있는 자세 예도 모두 주석이라 여기서 동작을 고치지 않는다. 전용 창을 설계할 때는 위의 전투 예처럼 `GetAnimatedPortrait`의 세 번째 인수와 동작 그룹을 대조한다. `saber_attachment`는 소품 후보라서 그 인수에 넣을 그룹명이 아니다.

## 모드의 등채

### 무관 조건과 세 가지 자세

평상시와 전투 양쪽에 후보를 추가한다. 세 후보 모두 `torso = "idle2"`를 유지하고 전투에서는 왼쪽과 오른쪽에 서로 다른 `head` 상태를 쓴다. `INJECT:`는 이 모드가 기존 동작에 후보를 더할 때 쓴 표기다. 바닐라의 원래 그룹 선언과 구분한다.

```txt
# 출처: mod/gfx/portraits/portrait_animations/zz_eafp_deungchae.txt
# 구군복 무관의 등채는 idle2의 왼손 위치에 맞춰져 있다.
INJECT:idle = {
	male = {
		eafp_deungchae_idle = {
			animation = { head = "idle2" torso = "idle2" }
			weight = {
				base = 0
				modifier = {
					add = 10000
					eafp_joseon_general_clothes_trigger = yes
				}
			}
			portrait_modifier = { eafp_animation_props = eafp_deungchae_attachment }
		}
	}
}

INJECT:commander_vs_left = {
	male = {
		eafp_deungchae_commander_vs_left = {
			animation = { head = "idle_head_general_vs_left_rider" torso = "idle2" }
# (생략)
			portrait_modifier = { eafp_animation_props = eafp_deungchae_attachment }
		}
	}
}

INJECT:commander_vs_right = {
	male = {
		eafp_deungchae_commander_vs_right = {
			animation = { head = "idle_head_general_vs_right_rider" torso = "idle2" }
# (생략)
			portrait_modifier = { eafp_animation_props = eafp_deungchae_attachment }
		}
	}
}
```

세 후보의 `weight`가 같은 조건에서 `10000`을 더한다. 장군을 겸하는 고위 관료는 다음 조건에서 제외된다. 전립과 등채를 다르게 배정하려는 요청이 없다면 두 곳에서 이 조건을 공유한다.

```txt
# 출처: mod/common/scripted_triggers/eafp_korea_clothes_triggers.txt
eafp_joseon_general_clothes_trigger = {
	korean_clothes_trigger = yes
	eafp_joseon_high_official_clothes_trigger = no
	OR = {
		military_clothes_trigger = yes
		AND = {
			armed_forces_clothes_trigger = yes
			politician_clothes_trigger = yes
		}
	}
	scope:character = {
		is_adult = yes
		is_female = no
		is_ruler_of_own_country = no
		NOT = { has_trait = special_character_kor_daewongun }
		exists = owner
		owner = {
			NOT = { has_variable = KOR_korean_empire_declared }
			NOT = { has_variable = WCR_westernized_nation }
		}
	}
}
```

전투에서는 등채를 들지만 평상시나 이벤트에서 담배를 문다면 `game/gfx/portraits/portrait_animations/animations.txt`의 `idle`에서 남성 후보 `smoker_character_idle`도 본다. 이 후보에는 `has_dlc_feature = ep1_cosmetics`, `is_historical = no`, 특성과 담배 시장 조건 등이 있다. 여기에 `add = 90000`과 `animations_props = smoking_attachment`가 적혀 있다. 같은 칸의 다른 후보까지 확인한 뒤 등채의 조건을 조정한다.

몸통의 `idle2`에는 두 동작 파일이 연결돼 있다. 첫 자세에서 자루가 맞아도 두 파일을 모두 확인한다. 머리의 `idle2`와 양쪽 `rider` 자세는 위의 `male_head.asset`에서 찾는다.

```txt
# 출처: game/gfx/models/portraits/male_body/male_body.asset
	animation = { id = "body_idle2_1"					type = "male_body_idle2_1.anim" }
	animation = { id = "body_idle2_2"					type = "male_body_idle2_2.anim" }
# (생략)
	state = {	name = "idle2"							animation = "body_idle2_1" chance = 10 looping = no next_state = "idle2" }
	state = {	name = "idle2"							animation = "body_idle2_2" chance = 5 looping = no next_state = "idle2" }
```

등채가 뜨거나 동작이 안 나오면 화면별 후보, `weight` 조건, `portrait_modifier`를 차례로 본다. 물건이 보이는데 손에서 떨어져 있으면 `bn_l_prop`과 `torso = "idle2"`의 조합부터 확인한다. `mod/gfx/portraits/portrait_animations/zz_eafp_seonbi.txt`는 자세만 바꾸며 소품 연결이 없다.

### 등채 모델까지 추적하기

모드의 소품 그룹은 `eafp_animation_props`다. 바닐라의 `animations_props`와 이름을 섞지 않는다. `value = 0.5`는 템플릿 안에서 쓸 값이다. 등장 확률 50%를 뜻하지 않는다.

```txt
# 출처: mod/gfx/portraits/portrait_modifiers/eafp_accessories.txt
# 등채는 왼손을 쥐는 자세에서만 부착한다.
eafp_animation_props = {
	usage = none

	eafp_deungchae_attachment = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = eafp_korean_props
				template = eafp_gene_deungchae
				value = 0.5
			}
		}
	}
}
```

아래 유전자는 바닐라 `props`와 달리 `special_genes` 아래 있으며 등채 템플릿에는 남성 칸만 있다.

```txt
# 출처: mod/common/genes/eafp_genes_korean_flavor.txt
special_genes = {
	accessory_genes = {
# (생략)
		eafp_korean_props = {
			inheritable = no
# (생략)
			eafp_gene_deungchae = {
				index = 2
				male = { 1 = eafp_prop_deungchae }
			}
		}
# (생략)
	}
}
```

```txt
# 출처: mod/gfx/portraits/accessories/eafp_korean_acc.txt
eafp_prop_deungchae = {
	entity = { required_tags = "" node = "bn_l_prop" entity = "eafp_prop_deungchae_entity" }
}
```

```txt
# 출처: mod/gfx/models/portraits/attachments/props/lia_korean/eafp_korean_props.asset
# 구군복 당상관 등채
pdxmesh = {
	name = "eafp_prop_deungchae_mesh"
	file = "eafp_prop_deungchae.mesh"

	meshsettings = {
		name = "eafp_prop_deungchaeShape"
		index = 0
		texture_diffuse = "eafp_prop_deungchae_diffuse.dds"
		texture_normal = "eafp_prop_deungchae_normal.dds"
		texture_specular = "eafp_prop_deungchae_properties.dds"
		shader = "portrait_attachment"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}
}

entity = {
	name = "eafp_prop_deungchae_entity"
	pdxmesh = "eafp_prop_deungchae_mesh"
}
```

`mod/gfx/portraits/accessories/eafp_korean_acc.txt`에는 조총 `eafp_prop_birdgun`과 오른손 노드 `bn_r_prop`도 있다. `mod/gfx/portraits/`에서는 `eafp_gene_birdgun`을 고르는 후보를 찾지 못했다. 모델이 등록된 사실만으로 화면에 나온다고 판단하지 않는다.

## 빈 틀과 검사

### 새 왼손 소품

기존 등채의 대상만 바꾼다면 위의 동작 조건만 검토한다. 아래 조각은 새 물건이 필요할 때 쓴다. `my_`는 바꿔 넣을 이름이다. 새 모드 키에는 `eafp_`를 붙이고, 기존 모델과 인물 템플릿은 등록된 이름을 쓴다. `idle2`의 왼손에 맞는 물건을 전제로 한다.

1. `mod/gfx/portraits/accessories/eafp_korean_acc.txt`에서 소품을 붙일 노드를 정한다. `my_prop_01_entity`는 `mod/gfx/models/portraits/attachments/props/lia_korean/eafp_korean_props.asset` 등에 등록한 실제 `entity`의 `name`이다. 새 모델을 등록하는 경우 위의 군도 발췌와 [본문 3절](../SKILL.md#3-준비된-모델-등록하기)의 순서를 함께 본다.

```txt
# 견본
my_prop_01 = {
	entity = { required_tags = "" node = "bn_l_prop" entity = "my_prop_01_entity" }
}
```

2. `mod/common/genes/eafp_genes_korean_flavor.txt`에서 `eafp_korean_props` 안에 넣는다. 같은 유전자의 기존 `index` 1과 2 다음 번호를 예로 썼다. 새로 추가한 항목과 겹치지 않는지 확인한다.

```txt
# 견본
			my_gene_prop_01 = {
				index = 3
				male = { 1 = my_prop_01 }
			}
```

3. `mod/gfx/portraits/portrait_modifiers/eafp_accessories.txt`의 `usage = none`인 `eafp_animation_props` 안에 넣는다.

```txt
# 견본
	my_prop_attachment = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = eafp_korean_props
				template = my_gene_prop_01
				value = 0.5
			}
		}
	}
```

4. `mod/gfx/portraits/portrait_animations/zz_eafp_deungchae.txt`처럼 `INJECT:idle` 안의 `male`에 후보를 둔다. 기존 블록을 고칠 때는 그 안의 후보만 추가한다. `my_character_template`을 대상 인물의 실제 템플릿으로 바꾼다. 전투에서도 써야 한다면 양쪽 대결 그룹에서 머리 방향과 손 위치를 따로 확인한다.

```txt
# 견본
INJECT:idle = {
	male = {
		my_prop_idle = {
			animation = { head = "idle2" torso = "idle2" }
			weight = {
				base = 0
				modifier = {
					add = 10000
					exists = scope:character
					scope:character = {
						has_template = my_character_template
					}
				}
			}
			portrait_modifier = { eafp_animation_props = my_prop_attachment }
		}
	}
}
```

### 전립과 등채를 고친 뒤

착용 검사는 [3D 모델링](../../victoria-3-3d-modeling/SKILL.md)에 맡긴다. 전립과 등채에 쓰는 Blender 4.5 명령은 [구군복 착용 검사](../../../docs/art/Gugunbok/README.md)의 ‘바닐라 모델로 검사’에 있다. 아래 표는 그 결과를 읽고 등록이나 동작 중 어디를 고칠지 정할 때 쓴다. 두 검사는 모드의 전립과 등채 경로를 직접 읽으므로 다른 모델의 합격 근거로 쓰지 않는다.

| 검사 | 통과 기준 | 실패하면 볼 곳 |
| --- | --- | --- |
| `mod/docs/art/Gugunbok/jeonrip/check_fit.py` | `Triangle pairs`의 값이 모두 0이고 `Failed frames by target {}`로 정상 종료 | 정지 검사에서는 모자용 머리카락을 `cap1`으로, 동작 검사에서는 같은 머리카락을 `hair`로 표시한다. 동작 중에는 `head`, `hair`, `coat` 중 어느 부분이 전립과 겹쳤는지 본다. |
| `mod/docs/art/Gugunbok/baton.py`의 `check` | 기본 체형에서 `male_body_idle2_1.anim`과 `male_body_idle2_2.anim`이 각각 `0 issues`로 정상 종료 | `no grip`은 접촉이 없고 `body outside hand`는 손 밖의 몸과 겹친 경우다. `coat`, `helmet`, `head`가 찍히면 해당 부위를 본다. |

등채가 계속 같은 만큼 떠 있으면 `baton.py`에서 `bn_l_prop`을 기준으로 모델을 어떻게 놓는지 확인한다. 특정 순간에만 놓치면 실패한 동작과 프레임에서 손과 자루를 비교한다. 게임 화면에서는 카메라가 손을 잘라 내는 경우와 물건 자체가 없는 경우도 구분한다.

게임에서는 대상 무관과 관복을 입는 정부 참여 이해집단 지도자를 비교한다. 무관은 전립과 머리카락이 겹치지 않고 등채를 든 동안 손이 자루를 놓치지 않아야 한다. 관복을 입을 때는 전립과 등채가 없어야 한다.
