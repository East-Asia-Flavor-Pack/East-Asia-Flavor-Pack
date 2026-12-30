# 성인 남성 한 사람에게 새 전신복 입히기

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

[바닐라 일본 의상과 모드 단령](outfit-chains.md)을 바탕으로 만든 빈 틀이다. 첫 두 단계는 일본 의상처럼 무늬를 쓴다. 등록과 기존 옷 해제는 단령처럼 모드의 기존 블록을 확장한다. 새 모델 파일을 제공하는 예제는 아니다. 메시와 DDS는 [3D 모델링](../../victoria-3-3d-modeling/SKILL.md)에서 준비한다.

- `my_character`는 이미 존재하는 인물 템플릿 키로 바꾼다. 나머지 새 이름의 `my_`는 모드에서 `eafp_`로 바꾼다. 파일명과 메시 안의 이름도 함께 맞춘다. 기존 `eafp_outfits`와 `eafp_clothes`는 그대로 둔다.
- 붙여 넣는 곳에 바깥 블록이 이미 있으면 아래 조각만 넣는다. `index = 107`은 조사 당시 `eafp_outfits`에서 비어 있던 예시 값이다.
- 모델에 무늬용 마스크와 둘째 UV가 없고 단령처럼 색이 기본 텍스처에 들어 있다면 `shader = "portrait_attachment"`를 쓴다. 이때 아래 `entity`의 `game_data` 전체와 2단계를 뺀다.

## 1. 모델과 엔티티

`mod/gfx/models/portraits/attachments/male_outfits/korean/my_official_01/my_male_outfit_korean_official_01.asset`을 만든다. `file`과 여섯 `type`에 적은 메시, 재질 DDS 세 장과 `pattern_mask`용 DDS 한 장은 이 예에서 같은 폴더에 둔다. `meshsettings`의 `name`은 실제 메시 안의 이름으로 맞춘다.

```txt
# 견본
pdxmesh = {
	name = "my_male_outfit_korean_official_01_mesh"
	file = "my_male_outfit_korean_official_01.mesh"

	blend_shape = { id = "my_male_outfit_korean_official_01_bs_fat" type = "my_male_outfit_korean_official_01_bs_fat.mesh" }
	blend_shape = { id = "my_male_outfit_korean_official_01_bs_gaunt" type = "my_male_outfit_korean_official_01_bs_gaunt.mesh" }
	blend_shape = { id = "my_male_outfit_korean_official_01_bs_infant" type = "my_male_outfit_korean_official_01_bs_infant.mesh" }
	blend_shape = { id = "my_male_outfit_korean_official_01_bs_old" type = "my_male_outfit_korean_official_01_bs_old.mesh" }
	blend_shape = { id = "my_male_outfit_korean_official_01_bs_thick" type = "my_male_outfit_korean_official_01_bs_thick.mesh" }
	blend_shape = { id = "my_male_outfit_korean_official_01_bs_thin" type = "my_male_outfit_korean_official_01_bs_thin.mesh" }

	meshsettings = {
		name = "my_male_outfit_korean_official_01Shape"
		index = 0
		texture_diffuse = "my_male_outfit_korean_official_01_diffuse.dds"
		texture_normal = "my_male_outfit_korean_official_01_normal.dds"
		texture_specular = "my_male_outfit_korean_official_01_properties.dds"
		shader = "portrait_attachment_pattern"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}
}

entity = {
	name = "my_male_outfit_korean_official_01_entity"
	pdxmesh = "my_male_outfit_korean_official_01_mesh"

	attribute = { name = "body_bs_fat" blend_shape = "my_male_outfit_korean_official_01_bs_fat" }
	attribute = { name = "body_bs_gaunt" blend_shape = "my_male_outfit_korean_official_01_bs_gaunt" }
	attribute = { name = "body_bs_infant" blend_shape = "my_male_outfit_korean_official_01_bs_infant" }
	attribute = { name = "body_bs_old" blend_shape = "my_male_outfit_korean_official_01_bs_old" }
	attribute = { name = "body_bs_thick" blend_shape = "my_male_outfit_korean_official_01_bs_thick" }
	attribute = { name = "body_bs_thin" blend_shape = "my_male_outfit_korean_official_01_bs_thin" }

	game_data = {
		portrait_entity_user_data = {
			portrait_accessory = {
				pattern_mask = "gfx/models/portraits/attachments/male_outfits/korean/my_official_01/my_male_outfit_korean_official_01_masks.dds"
				variation = "my_male_outfit_korean_official_01"
			}
		}
	}
}
```

## 2. 무늬와 색

`mod/gfx/portraits/`에 `accessory_variations` 폴더가 없으면 만든다. 다음 블록을 `mod/gfx/portraits/accessory_variations/my_clothes.txt`에 넣는다. `game/gfx/portraits/accessory_variations/asian.txt`의 `male_outfit_japanese_common_01_seishisai`에서 원단과 배치를 가져왔다. 팔레트는 `male_outfit_korean_common_01`의 것으로 바꿨다. 원단의 마스크가 쓰는 색과 옷의 부위가 맞는지 확인한다.

```txt
# 견본
variation = {
	name = "my_male_outfit_korean_official_01"
	pattern = {
		weight = 2

		r = { textures = "generic_cotton_standard_fine_01" layout = "plain_fabric_layout" }
		g = { textures = "generic_wool_standard_fine_01" layout = "plain_fabric_layout" }
		b = { textures = "generic_wool_standard_plain_01" layout = "plain_fabric_layout" }
		a = { textures = "generic_wool_standard_plain_01" layout = "plain_fabric_layout" }
	}
	color_palette = { weight = 1 texture = "gfx/portraits/accessory_variations/textures/color_palettes/color_palette_male_outfits_korean_common_01.dds" }
}
```

## 3. 액세서리와 유전자 템플릿

`mod/gfx/portraits/accessories/eafp_clothes.txt`의 최상위에 넣는다. 이 전신복은 단령처럼 팔과 다리, 가슴과 배를 덮는다고 가정한다.

```txt
# 견본
my_male_outfit_korean_official_01 = {
	set_tags = "shrink_arms,shrink_legs,shrink_chest,shrink_belly"
	entity = { required_tags = ""					shared_pose_entity = torso		entity = "my_male_outfit_korean_official_01_entity" }
}
```

`mod/common/genes/eafp_genes_accessories_clothes.txt`에서 `special_genes` 안의 `accessory_genes`를 연다. 아래 조각은 기존 `eafp_outfits` 안에 넣는다.

```txt
# 견본
			my_official_outfits = {
				index = 107
				male = {
					1 = my_male_outfit_korean_official_01
				}
			}
```

## 4. 착용과 해제에 쓸 같은 조건

`mod/common/scripted_triggers/eafp_korea_clothes_triggers.txt`의 최상위에 넣는다. 다음 두 곳에서 같은 대상을 가려야 하므로 조건을 공유한다. 아래 틀은 `my_character`로 만든 성인 남성만 고른다. 인물의 이름이나 관직을 따로 검사하지 않는다.

```txt
# 견본
my_official_clothes_trigger = {
	exists = scope:character
	scope:character = {
		has_template = my_character
		is_adult = yes
		is_female = no
	}
}
```

## 5. 새 옷을 입히고 기존 옷을 비우기

`mod/gfx/portraits/portrait_modifiers/eafp_clothes.txt`의 기존 `eafp_clothes` 안에 넣는다. 이 그룹의 다른 후보가 같은 사람에게도 가중치를 얻으면 그 후보의 해당 `modifier`에 `my_official_clothes_trigger = no`를 넣어 겹치는 대상을 뺀다. 다른 곳에서도 쓰는 공용 조건을 바꾸면 그 조건을 참조하는 다른 복식까지 달라질 수 있다.

```txt
# 견본
	my_official_clothes = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = eafp_outfits
				template = my_official_outfits
				accessory = my_male_outfit_korean_official_01
			}
		}
		weight = {
			base = 0
			modifier = {
				add = 10000
				my_official_clothes_trigger = yes
			}
		}
	}
```

`mod/gfx/portraits/portrait_modifiers/eafp_portrait_override.txt`에는 이름이 `eafp_clothes_override`인 그룹과 그 안의 같은 이름의 후보가 있다. 안쪽 후보가 `gene = outfits`, `template = no_outfit`, `value = 0`인지 확인한다. 그 후보의 `weight` 안에 다음 조각을 넣는다. 같은 조건이 이미 있으면 중복해서 넣지 않는다.

```txt
# 견본
			modifier = {
				add = 10000
				my_official_clothes_trigger = yes
			}
```

원래 복장이 외투와 바지를 따로 입혔다면 `outfits`만 비워도 그 옷은 남을 수 있다. `mod/gfx/portraits/portrait_modifiers/eafp_clothes.txt`의 `eafp_korean_seonbi_clothes`를 대조해 겹치는 부분만 새 후보의 `dna_modifiers` 안에서 비운다. [본문의 증상별 점검](../SKILL.md#증상별-점검과-합격-기준)으로 착용자와 같은 문화의 다른 인물을 비교한다.
