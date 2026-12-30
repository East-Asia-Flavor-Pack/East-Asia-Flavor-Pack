# 두 벌의 옷을 파일별로 대조하기

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

## 바닐라의 아이자와 세이시사이 복장

### 메시와 색상

같은 폴더에 기본 메시, 체형 메시 여섯 개, 재질용 DDS 세 장과 부위 마스크 한 장이 있다. 첫 `entity`는 일반복이다. 둘째 `entity`는 같은 `pdxmesh`와 마스크를 쓰면서 `variation`을 따로 지정한다. 첫 엔티티의 체형 연결 여섯 줄만 줄였다.

```txt
# 출처: game/gfx/models/portraits/attachments/male_outfits/japanese/common_01/male_outfit_japanese_common_01.asset
pdxmesh = {
	name = "male_outfit_japanese_common_01_mesh"
	file = "male_outfit_japanese_common_01.mesh"

blend_shape = { id = "male_outfit_japanese_common_01_bs_fat"              type = "male_outfit_japanese_common_01_bs_fat.mesh" }
blend_shape = { id = "male_outfit_japanese_common_01_bs_gaunt"            type = "male_outfit_japanese_common_01_bs_gaunt.mesh" }
blend_shape = { id = "male_outfit_japanese_common_01_bs_infant"           type = "male_outfit_japanese_common_01_bs_infant.mesh" }
blend_shape = { id = "male_outfit_japanese_common_01_bs_old"              type = "male_outfit_japanese_common_01_bs_old.mesh" }
blend_shape = { id = "male_outfit_japanese_common_01_bs_thick"            type = "male_outfit_japanese_common_01_bs_thick.mesh" }
blend_shape = { id = "male_outfit_japanese_common_01_bs_thin"             type = "male_outfit_japanese_common_01_bs_thin.mesh" }

	meshsettings = {
		name = "male_outfit_japanese_common_01Shape"
		index = 0
		texture_diffuse = "male_outfit_japanese_common_01_diffuse.dds"
		texture_normal = "male_outfit_japanese_common_01_normal.dds"
		texture_specular = "male_outfit_japanese_common_01_properties.dds"
		shader = "portrait_attachment_pattern"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}
}

entity = {
	name = "male_outfit_japanese_common_01_entity"
	pdxmesh = "male_outfit_japanese_common_01_mesh"
# (생략)
	game_data = {
		portrait_entity_user_data = {
			portrait_accessory = {
				pattern_mask = "gfx/models/portraits/attachments/male_outfits/japanese/common_01/male_outfit_japanese_common_01_masks.dds"	#Any 4-channel texture. Each channel will be used to mask a pattern from the variation object
				variation = "male_outfit_japanese_common_01"	#A "variation" object in gfx/portraits/accessory_variations/
			}
		}
	}
}

entity = {
	name = "male_outfit_japanese_common_01_seishisai_entity"
	pdxmesh = "male_outfit_japanese_common_01_mesh"

	attribute = { name = "body_bs_fat"                              blend_shape = "male_outfit_japanese_common_01_bs_fat" }
	attribute = { name = "body_bs_gaunt"                            blend_shape = "male_outfit_japanese_common_01_bs_gaunt" }
	attribute = { name = "body_bs_infant"                           blend_shape = "male_outfit_japanese_common_01_bs_infant" }
	attribute = { name = "body_bs_old"                              blend_shape = "male_outfit_japanese_common_01_bs_old" }
	attribute = { name = "body_bs_thick"                            blend_shape = "male_outfit_japanese_common_01_bs_thick" }
	attribute = { name = "body_bs_thin"                             blend_shape = "male_outfit_japanese_common_01_bs_thin" }

	game_data = {
		portrait_entity_user_data = {
			portrait_accessory = {
				pattern_mask = "gfx/models/portraits/attachments/male_outfits/japanese/common_01/male_outfit_japanese_common_01_masks.dds"	#Any 4-channel texture. Each channel will be used to mask a pattern from the variation object
				variation = "male_outfit_japanese_common_01_seishisai"	#A "variation" object in gfx/portraits/accessory_variations/
			}
		}
	}
}
```

`variation`의 `name`이 둘째 엔티티의 값과 같다. `pattern` 안의 `textures`와 `layout`은 같은 파일의 `pattern_textures`와 `pattern_layout`에서 찾는다. 아래 팔레트 DDS는 가로 16픽셀, 세로 4픽셀이다.

```txt
# 출처: game/gfx/portraits/accessory_variations/asian.txt
variation = {
	name = "male_outfit_japanese_common_01_seishisai"
	pattern = { 
		weight = 2

		r = { textures = "generic_cotton_standard_fine_01" 		layout = "plain_fabric_layout" }
		g = { textures = "generic_wool_standard_fine_01" 		layout = "plain_fabric_layout" }
		b = { textures = "generic_wool_standard_plain_01" 		layout = "plain_fabric_layout" }
		a = { textures = "generic_wool_standard_plain_01"		layout = "plain_fabric_layout" }
	}	
	color_palette = { weight = 1		texture = "gfx/portraits/accessory_variations/textures/color_palettes/color_palette_male_outfits_japanese_common_01_seishisai.dds" }
}
```

### 액세서리와 유전자

액세서리 안쪽 `entity` 값에는 `_entity`가 붙는다. 유전자 남성 목록에는 액세서리의 바깥 키를 쓴다.

```txt
# 출처: game/gfx/portraits/accessories/clothes.txt
male_outfit_japanese_common_01_seishisai = {
	set_tags = "shrink_arms,shrink_legs,shrink_chest,shrink_belly"
	entity = { required_tags = ""					shared_pose_entity = torso		entity = "male_outfit_japanese_common_01_seishisai_entity" }
}
```

```txt
# 출처: game/common/genes/97_genes_accessories_clothes.txt
special_genes = {
	accessory_genes = {
# (생략)
		outfits = {
			inheritable = no
# (생략)
			ep2_character_outfits = {
				index = 59
				male = {
					1 = male_outfit_japanese_common_01_seishisai
				}
				female = {
					1 = female_outfit_japanese_01_mid
				}
				boy = male
				girl = female
			}
# (생략)
		}
# (생략)
	}
}
```

### 인물과 착용 조건

`game/common/character_templates/country_jap.txt`의 `JAP_aizawa_seishisai`는 `female = no`와 `dna = dna_aizawa_seishisai`를 쓴다. 여기서는 인물 템플릿과 `ep2_cosmetics`를 함께 검사한다. `top_layer`, `belts`, `outfits`, `legwear` 네 항목이 한 후보에 들어 있다. `japanese_legwear`의 남성용 하의 두 벌 중 흰색을 지정한 줄을 보라.

```txt
# 출처: game/gfx/portraits/portrait_modifiers/01_clothes.txt
clothes = {
    usage = game
    selection_behavior = weighted_random
    fallback = default_clothes
# (생략)
    aizawa_seishisai_clothes = {
        dna_modifiers = {
            accessory = {
                mode = add
                gene = top_layer
                template = ep2_character_top_layers
                accessory = male_top_layer_japanese_kataginu_01_seishisai
            }
            accessory = {
                mode = add
                gene = belts
                template = japanese_belts
                range = { 0 1 } # For the randomness to work correctly
            }
            accessory = {
                mode = add
                gene = outfits
                template = ep2_character_outfits
                accessory = male_outfit_japanese_common_01_seishisai
            }
            accessory = {
                mode = add
                gene = legwear
                template = japanese_legwear
                accessory = male_legwear_japanese_common_01_white
            }
        }
        weight = {
            base = 0
            modifier = {
                add = 90000
                has_dlc_feature = ep2_cosmetics
                scope:character ?= {
                    has_template = JAP_aizawa_seishisai
                }
            }
        }
    }
}
```

## 모드의 조선 고위 관료 단령

### 메시와 재질

`mod/docs/art/Dallyeong/README.md`의 게임용 변환 내역과 대조한다. 이 옷은 `portrait_attachment`를 쓰고 색을 기본 텍스처에 담았다. `variation`을 연결하는 단계가 없다.

```txt
# 출처: mod/gfx/models/portraits/attachments/male_outfits/korean/dallyeong/male_outfit_korean_dallyeong.asset
pdxmesh = {
	name = "male_outfit_korean_dallyeong_mesh"
	file = "male_outfit_korean_dallyeong.mesh"
	blend_shape = { id = "male_outfit_korean_dallyeong_bs_fat" type = "male_outfit_korean_dallyeong_bs_fat.mesh" }
	blend_shape = { id = "male_outfit_korean_dallyeong_bs_gaunt" type = "male_outfit_korean_dallyeong_bs_gaunt.mesh" }
	blend_shape = { id = "male_outfit_korean_dallyeong_bs_old" type = "male_outfit_korean_dallyeong_bs_old.mesh" }
	blend_shape = { id = "male_outfit_korean_dallyeong_bs_thick" type = "male_outfit_korean_dallyeong_bs_thick.mesh" }
	blend_shape = { id = "male_outfit_korean_dallyeong_bs_thin" type = "male_outfit_korean_dallyeong_bs_thin.mesh" }
	blend_shape = { id = "male_outfit_korean_dallyeong_bs_infant" type = "male_outfit_korean_dallyeong_bs_infant.mesh" }

	meshsettings = {
		name = "male_outfit_korean_dallyeongShape"
		index = 0
		texture_diffuse = "male_outfit_korean_dallyeong_diffuse.dds"
		texture_normal = "male_outfit_korean_dallyeong_normal.dds"
		texture_specular = "male_outfit_korean_dallyeong_properties.dds"
		shader = "portrait_attachment"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}
}

entity = {
	name = "male_outfit_korean_dallyeong_entity"
	pdxmesh = "male_outfit_korean_dallyeong_mesh"
	attribute = { name = "body_bs_fat" blend_shape = "male_outfit_korean_dallyeong_bs_fat" }
	attribute = { name = "body_bs_gaunt" blend_shape = "male_outfit_korean_dallyeong_bs_gaunt" }
	attribute = { name = "body_bs_old" blend_shape = "male_outfit_korean_dallyeong_bs_old" }
	attribute = { name = "body_bs_thick" blend_shape = "male_outfit_korean_dallyeong_bs_thick" }
	attribute = { name = "body_bs_thin" blend_shape = "male_outfit_korean_dallyeong_bs_thin" }
	attribute = { name = "body_bs_infant" blend_shape = "male_outfit_korean_dallyeong_bs_infant" }
}
```

### 액세서리와 유전자

단령은 `eafp_outfits`에 속한다. 템플릿에 `male`만 있어 착용 조건도 성인 남성으로 좁혀 두었다.

```txt
# 출처: mod/gfx/portraits/accessories/eafp_clothes.txt
male_outfit_korean_dallyeong = {
	set_tags = "shrink_arms,shrink_legs,shrink_chest,shrink_belly"
	entity = { required_tags = "" shared_pose_entity = torso entity = "male_outfit_korean_dallyeong_entity" }
}
```

```txt
# 출처: mod/common/genes/eafp_genes_accessories_clothes.txt
special_genes = {
	accessory_genes = {
# (생략)
		eafp_outfits = {
			inheritable = no
# (생략)
			eafp_korean_dallyeong_outfits = {
				index = 104
				male = { 1 = male_outfit_korean_dallyeong }
			}
# (생략)
		}
	}
}
```

### 단령을 입히고 기존 옷을 비우는 두 곳

`eafp_clothes`에서는 `eafp_outfits`에 단령을 넣는다. `eafp_clothes_override`에서는 바닐라 `outfits`를 비운다. 두 곳 모두 `eafp_joseon_high_official_clothes_trigger`를 쓴다.

```txt
# 출처: mod/gfx/portraits/portrait_modifiers/eafp_clothes.txt
eafp_clothes = {
	usage = game
	selection_behavior = weighted_random
# (생략)
	eafp_korean_dallyeong_clothes = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = eafp_outfits
				template = eafp_korean_dallyeong_outfits
				range = { 0 1 }
			}
		}
		weight = {
			base = 0
			modifier = {
				add = 10000
				eafp_joseon_high_official_clothes_trigger = yes
			}
		}
	}
# (생략)
}
```

```txt
# 출처: mod/gfx/portraits/portrait_modifiers/eafp_portrait_override.txt
eafp_clothes_override = {
	usage = game
	selection_behavior = weighted_random

	eafp_clothes_override = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = outfits
				template = no_outfit
				value = 0
			}
		}
		weight = {
			base = 0
# (생략)
			modifier = {
				add = 10000
				eafp_joseon_high_official_clothes_trigger = yes
			}
# (생략)
		}
	}
}
```

### 지휘관을 겸할 때

집권 이해집단 지도자인지 검사하고 군주·후계자·대원군은 제외한다. 구군복 쪽에서 이 조건을 부정한다. `eafp_korean_general_clothes`와 `eafp_korean_dallyeong_clothes`의 가산점은 모두 10000이다.

```txt
# 출처: mod/common/scripted_triggers/eafp_korea_clothes_triggers.txt
eafp_joseon_high_official_clothes_trigger = {
	korean_clothes_trigger = yes
	scope:character = {
		is_adult = yes
		is_female = no
		is_ruler_of_own_country = no
		is_heir_of_own_country = no
		is_interest_group_leader = yes
		exists = interest_group
		interest_group = { is_in_government = yes }
		NOT = { has_trait = special_character_kor_daewongun }
		exists = owner
		owner = {
			country_has_primary_culture = cu:korean
			country_has_monarchy_law = yes
			NOT = { has_variable = KOR_korean_empire_declared }
			NOT = { has_variable = WCR_westernized_nation }
		}
	}
}
# (생략)
eafp_joseon_general_clothes_trigger = {
	korean_clothes_trigger = yes
	eafp_joseon_high_official_clothes_trigger = no
# (생략)
}
```
