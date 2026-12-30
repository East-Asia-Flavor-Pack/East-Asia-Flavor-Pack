# 갓을 씌우는 조건과 모자용 머리카락

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

## 바닐라 조선 선동가의 갓

### 누가 쓰는가

`headgear` 그룹의 후보 이름은 `korean_agitator_headgear`다. 유전자에서 찾을 이름은 `template` 값인 `korean_headgear_agitators`다. 두 이름은 어순과 끝 글자가 다르다.

```txt
# 출처: game/gfx/portraits/portrait_modifiers/01_headgear.txt
headgear = {
	usage = game
	selection_behavior = weighted_random
	fallback = no_headgear
# (생략)
    korean_agitator_headgear = {
        dna_modifiers = {
            accessory = {
                mode = add
                gene = headgear
                template = korean_headgear_agitators
                range = { 0 1 } # For the randomness to work correctly
            }
        }
        weight = {
            base = 0
            modifier = {
                add = 100
                korean_clothes_trigger = yes
                agitator_character_trigger = yes
            }
        }
    }
# (생략)
}
```

`korean_clothes_trigger`는 인물의 문화를, `agitator_character_trigger`는 역할을 확인한다. 이 후보만 보면 한국 문화 선동가에게 가중치 100이 붙는다. 갓이 안 보이면 같은 그룹의 `no_headgear` 후보도 확인한다.

```txt
# 출처: game/common/scripted_triggers/00_clothes_triggers.txt
korean_clothes_trigger = {
	exists = scope:character
	scope:character = {
		culture = cu:korean
	}
}
# (생략)
agitator_character_trigger = {
	scope:character ?= {
		has_role_of_type = agitator
	}
}
```

`no_headgear`에는 `weight`가 두 번 나온다. 첫 블록은 미성년 인물에게 `add = 200000`을 적고, 두 번째 `modifier`에서 역사 인물인 선동가와 예외 목록 등을 검사한다. 다음 `weight`는 성직자 주민의 조건을 검사한다. 두 블록을 엔진이 어떻게 처리하는지는 확인하지 못했다. 대상 인물과 같은 문화의 성인·미성년 인물, 역사 인물 여부가 다른 선동가를 게임에서 비교한다.

```txt
# 출처: game/gfx/portraits/portrait_modifiers/01_headgear.txt
    no_headgear = {
# (생략)
        weight = {
            base = 0
            modifier = {
                add = 200000
                scope:character ?= {
                    is_adult = no
                }
            }
            modifier = {
                add = 90000
                scope:character ?= {
                    OR = {
                        has_role_of_type = agitator
# (생략)
                    }
                    OR = {
                        is_historical = yes
# (생략)
                    }
                    NOR = {
                        has_template = rus_lenin_character_template
# (생략)
                    }
                }
            }
        }
        weight = {
            base = 0
            modifier = {
                add = 5000
                scope:pop ?= {
                    is_pop_type = clergymen
# (생략)
                }
            }
        }
    }
```

### 어느 물건을 고르는가

`no_headgear`의 남성 칸은 `empty`이고 나머지 칸도 이를 참조한다. 갓 템플릿의 남성 칸은 갓 한 개를 담고 여성 칸에는 주석만 있다. `boy = male`은 소년이 남성 목록을 참조한다는 뜻이다. 인물에게 갓이 선택됐다는 뜻으로 읽지 않는다.

```txt
# 출처: game/common/genes/98_genes_accessories_headgear.txt
special_genes = {
	accessory_genes = {
# (생략)
		headgear = {
			inheritable = no
# (생략)
			no_headgear = {
				index = 1
				male = {
					1 = empty
				}
				female = male
				boy = male
				girl = male
			}
# (생략)
			korean_headgear_agitators = {

				index = 41

				male = {

					1 = male_headgear_korean_agitator_01
				}

				female = {
					#
				}
				boy = male
				girl = female
			}
# (생략)
		}
	}
}
```

### 어디에 붙고 어떤 메시를 쓰는가

```txt
# 출처: game/gfx/portraits/accessories/headgear.txt
male_headgear_korean_agitator_01 = {
	set_tags ="cap1"
	entity = { required_tags = ""					shared_pose_entity = head		entity = "male_headgear_korean_agitator_01_entity" }
}
```

안쪽 `entity`를 아래 `entity`의 `name`과 맞춘다. `pdxmesh` 이름으로 같은 파일 앞부분을 찾는다. 이 갓은 얼굴이 살찌거나 야윌 때 쓰는 `blend_shape` 두 개와 무늬 마스크가 있다. `file`과 두 `type`에 적힌 메시가 같은 폴더에 있는지 확인한다.

```txt
# 출처: game/gfx/models/portraits/attachments/male_headgear/korean_agitator/male_headgear_korean_agitator_01/male_headgear_korean_agitator_01.asset
pdxmesh = {
	name = "male_headgear_korean_agitator_01_mesh"
	file = "male_headgear_korean_agitator_01.mesh"

	blend_shape = { id = "male_headgear_korean_agitator_01_bs_fat"                type = "male_headgear_korean_agitator_01_bs_fat.mesh" }
    blend_shape = { id = "male_headgear_korean_agitator_01_bs_gaunt"              type = "male_headgear_korean_agitator_01_bs_gaunt.mesh" }

	meshsettings = {
		name = "male_headgear_korean_agitator_01Shape"
		index = 0
		texture_diffuse = "male_headgear_korean_agitator_01_diffuse.dds"
		texture_normal = "male_headgear_korean_agitator_01_normal.dds"
		texture_specular = "male_headgear_korean_agitator_01_properties.dds"
		shader = "portrait_attachment_pattern"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}
}

entity = {
	name = "male_headgear_korean_agitator_01_entity"
	pdxmesh = "male_headgear_korean_agitator_01_mesh"


	attribute = { name = "head_bs_fat_head"					blend_shape = "male_headgear_korean_agitator_01_bs_fat" }
	attribute = { name = "head_bs_gaunt_head"				blend_shape = "male_headgear_korean_agitator_01_bs_gaunt" }

		game_data = {
        portrait_entity_user_data = {
			portrait_accessory = {
			pattern_mask = "gfx/models/portraits/attachments/male_headgear/korean_agitator/male_headgear_korean_agitator_01/male_headgear_korean_agitator_01_masks.dds"	
			variation = "asian_agitator_01"	
        }
	}
}
}
```

`variation`이 가리키는 이름과 색상표는 다음과 같다. 무늬와 재질을 새로 만들 때는 [복장 스킬](../../victoria-3-character-outfit/SKILL.md)을 본다.

```txt
# 출처: game/gfx/portraits/accessory_variations/asian.txt
variation = {
	name = "asian_agitator_01"
# (생략)
	color_palette = { weight = 1		texture = "gfx/portraits/accessory_variations/textures/color_palettes/color_palette_trade_unions_agitator_01.dds" }	
}
```

`cap1`은 갓과 함께 쓰는 머리 모양에 따라 결과가 다르다. 예를 들어 `game/gfx/portraits/accessories/hairstyles.txt`의 `male_hair_european_04`를 골랐다면 아래 메시를 확인한다. 갓 후보 자체에는 이 머리 모양을 강제하는 줄이 없다.

```txt
# 출처: game/gfx/models/portraits/attachments/male_hair/european/male_hair_european_04/male_hair_european_04.asset
pdxmesh = {
	name = "male_hair_european_04_cap1_mesh"
	file = "male_hair_european_04_cap1.mesh"
# (생략)
}

entity = {
	name = "male_hair_european_04_cap1_entity"
	pdxmesh = "male_hair_european_04_cap1_mesh"
# (생략)
}
```

이 모드에서 한국 문화의 일반 선동가에게 씌울 갓은 `eafp_headgear` 그룹의 `eafp_korean_yangban_headgear` 후보부터 고친다. `mod/gfx/portraits/portrait_modifiers/eafp_portrait_override.txt`의 `eafp_headgear_override`가 바닐라 `headgear`를 `no_headgear`로 비우기 때문이다. 스크립트로 확인했으며 게임 화면에서는 확인하지 못했다.

## 모드의 장군 전립과 대조하기

`mod/common/genes/eafp_genes_accessories_headgear.txt`의 `eafp_headgear`에서 `eafp_korean_general_headgear`는 `index = 203`이다. 남성 칸은 `male_headgear_korean_eafp_04`를 쓰고 `boy`와 `girl`은 `empty`가 든 `female`을 가리킨다.

```txt
# 출처: mod/gfx/portraits/accessories/eafp_headgear.txt
male_headgear_korean_eafp_04 = {
	set_tags = "cap1"
	entity = { required_tags = ""					shared_pose_entity = head		entity = "male_headgear_korean_eafp_04_entity" }
}
```

전립은 모자와 머리 모양을 한 후보에서 지정한다. `game/common/genes/02_genes_accessories_hairstyles.txt`의 `east_asian_hairstyles` 남성 칸에 `male_hair_european_04`가 있다. `mod/gfx/models/portraits/attachments/male_headgear/korean_lia/04/male_headgear_korean_eafp_04.asset`은 이 전립의 `male_headgear_korean_eafp_04_entity`를 정의한다.

```txt
# 출처: mod/gfx/portraits/portrait_modifiers/eafp_headgear.txt
eafp_headgear = {
	usage = game
	selection_behavior = weighted_random
# (생략)
	eafp_korean_general_headgear = { # 추가
		dna_modifiers = {
			accessory = {
				mode = add
				gene = eafp_headgear
				template = eafp_korean_general_headgear
				range = { 0 1 } # For the randomness to work correctly
			}
			accessory = { mode = replace gene = hairstyles template = east_asian_hairstyles accessory = male_hair_european_04 }
		}

		weight = {
			base = 0
			modifier = {
				add = 10000
				eafp_joseon_general_clothes_trigger = yes
			}
		}
	}
}
```

바닐라 모자와 모드 모자는 서로 다른 유전자를 쓴다. 같은 대상에게 바닐라 모자를 비우는 후보도 확인한다. 아래는 `weight`에서 장군과 관련된 부분만 남겼다.

```txt
# 출처: mod/gfx/portraits/portrait_modifiers/eafp_portrait_override.txt
eafp_headgear_override = {
	usage = game
	selection_behavior = weighted_random

	eafp_headgear_override = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = headgear
				template = no_headgear
				value = 0
			}
		}
		weight = {
			base = 0
# (생략)
			modifier = { # eafp_korean_general_headgear
				add = 10000
				eafp_joseon_general_clothes_trigger = yes
			}
		}
	}
}
```

## 새 모자의 빈 틀

이미 있는 모자를 다른 인물에게 씌울 때는 마지막 착용 후보에서 기존 `gene`과 `template`을 쓴다. 새 물건이 필요하다면 아래 조각을 각 파일에 나눠 넣는다. `my_`는 빈칸 표시다. 실제 새 키는 모드의 `eafp_` 이름을 쓰고 이미 등록된 모델과 인물은 원래 키를 쓴다.

1. `mod/gfx/portraits/accessories/eafp_headgear.txt`의 최상위에 둔다. 아래는 `cap1` 머리에 맞춘 모자다. `my_headgear_01_entity`는 사용할 모델의 `.asset`에 있는 이름으로 바꾼다. 머리카락을 가리는 모양은 `game/gfx/portraits/accessories/headgear.txt`의 `male_headgear_arabic_common_01`과 `no_hair` 분기를 대조한다.

```txt
# 견본
my_headgear_01 = {
	set_tags = "cap1"
	entity = { required_tags = "" shared_pose_entity = head entity = "my_headgear_01_entity" }
}
```

2. `mod/common/genes/eafp_genes_accessories_headgear.txt`의 기존 `special_genes` 안에서 `accessory_genes`의 `eafp_headgear`에 추가한다. `209`는 이 유전자의 `208`과 `211` 사이에 비어 있던 번호다. 추가할 때 다시 중복을 확인한다.

```txt
# 견본
			my_headgear = {
				index = 209
				male = {
					1 = my_headgear_01
				}
				female = {
					1 = empty
				}
				boy = female
				girl = female
			}
```

3. `mod/gfx/portraits/portrait_modifiers/eafp_headgear.txt`의 `eafp_headgear` 그룹에 넣는다. 한 인물을 고르는 조건은 `game/gfx/portraits/portrait_modifiers/01_headgear.txt`의 `historical_lenin_headgear`에서 가져온 형식이다. `mod/documentation/triggers.log`의 `has_template` 설명에 따라 `my_character_template`을 그 인물을 만들 때 쓴 `common/character_templates`의 키로 바꾼다. 머리카락이 모자를 뚫고 나오면 전립 발췌의 `mode = replace` 줄을 같은 `dna_modifiers` 안에 넣어 `male_hair_european_04`로 바꿀 수 있다. `game/gfx/portraits/accessories/hairstyles.txt`의 머리 모양 53개 중 17개에만 `cap1` 행이 있다.

```txt
# 견본
	my_character_headgear = {
		dna_modifiers = {
			accessory = {
				mode = add
				gene = eafp_headgear
				template = my_headgear
				range = { 0 1 }
			}
		}
		weight = {
			base = 0
			modifier = {
				add = 90000
				scope:character ?= {
					has_template = my_character_template
				}
			}
		}
	}
```

대상이 기존 양반 갓 후보에도 드는지 확인한다. 새 모자만 쓰게 하려면 기존 후보의 제외 조건과 `eafp_headgear_override`의 적용 범위를 맞춘다. 다른 인물의 모자까지 사라지지 않도록 양쪽 조건에 걸리지 않는 인물도 비교한다.
