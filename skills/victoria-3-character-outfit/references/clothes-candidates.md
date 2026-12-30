# 기존 옷의 조합과 착용 조건 사례

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다. 후보와 `weight`를 읽는 방법은 [본문 1절](../SKILL.md#1-누가-착용하는지-정하기)에 있다.

## 기존 옷으로 새 조합 만들기

1. 본문에 옮긴 `historical_debendranath_tagore_clothes`의 두 `accessory` 블록을 `game/common/genes/97_genes_accessories_clothes.txt`에서 찾는다. `outfits`의 `arabic_outfits`는 남성복이 네 벌이라 하나를 `accessory`로 지목했다. `legwear`의 `european_legwear`는 남성 목록이 `male_legwear_european_01` 한 벌이고 여성 목록은 `empty`다.
2. `mod/gfx/portraits/portrait_modifiers/eafp_clothes.txt`의 기존 후보를 고친다. 새 조합이 따로 필요하면 `eafp_clothes` 안에 고유한 후보를 넣는다. [빈 틀 5단계의 착용 후보](new-outfit.md#5-새-옷을-입히고-기존-옷을-비우기)에서 `gene`과 `template`을 바닐라 키로 바꾸고 해당 목록의 옷이나 범위를 지정한다.
3. 바닐라 `outfits`를 비울지 정한다. 겉옷과 하의를 조합한 `eafp_chinese_warlord_ruler_clothes_early`는 `coats`와 `legwear` 등을 쓰고 `eafp_clothes_override`에서 원래 `outfits`를 비운다. `outfits` 자체를 쓰는 `eafp_chinese_rebel_dynasty_ruler_clothes`는 그 칸을 비우지 않는다.

## 특정 인물에게 한 벌을 고정하기

- 타고르의 `has_template`에는 `game/common/character_templates/country_bic.txt`의 `BIC_debendranath_tagore`가 들어간다. `mod/documentation/triggers.log`의 `has_template`는 그 틀로 생성된 인물을 검사한다. DNA 이름인 `dna_debendranath_tagore`를 넣으면 키가 맞지 않는다.
- 옷 한 벌을 `accessory`로 지목하는 모드 예는 `mod/docs/art/Seonbi/README.md`의 심의다. `eafp_korean_daewonsu_clothes`는 목록이 한 벌뿐이라 `value = 0`으로 대원수복을 입힌다. 같은 값을 쓰는 `eafp_clothes_override`가 옷을 비우는 이유는 `no_outfit`의 목록이 `empty`를 가리키기 때문이다.
- `default_clothes`는 `weight`의 `base = 1`로 `outfits`의 `peasant_outfits`를 쓴다. `fallback`으로 지정된 후보이면서 가중치도 갖는다.
- DNA 파일만 읽으면 착용 후보의 분기를 놓친다. `game/common/dna_data/dna_data.md`는 `dna` 문자열과 `portrait_info` 안의 `genes` 형식을 설명한다. `game/common/dna_data/00_aizawa_seishisai.txt`의 `outfits`에는 `japanese_common_outfits`가 적혀 있다. 같은 인물의 `aizawa_seishisai_clothes`는 `has_dlc_feature = ep2_cosmetics`와 `has_template = JAP_aizawa_seishisai`를 검사해 `ep2_character_outfits`를 지정한다.

## 문화·직책·신분·나이별 조건

아래 후보는 모두 `game/gfx/portraits/portrait_modifiers/01_clothes.txt`에 있다. `korean_clothes_trigger`는 `scope:character`의 `culture = cu:korean`을, `korean_clothes_pop_trigger`는 `scope:pop`의 같은 문화 조건을 검사한다. 국가 태그로 두 조건을 대신하면 다른 나라에 사는 한국 문화 인물이 빠진다.

| 후보 | 가중치가 붙는 조건과 옷 |
| --- | --- |
| `korean_pop_clothes` | 한국 문화 주민이 `poor_clothes_pop_trigger`, `middle_clothes_pop_trigger`, `soldier_clothes_pop_trigger`, `clergy_clothes_pop_trigger` 중 하나에 해당하면 500을 더한다. `korean_low_outfits`를 쓴다. |
| `korean_clothes` | 한국 문화 인물은 자국 통치자가 아닐 때 100을 더한다. 한국 문화 주민은 `upper_clothes_pop_trigger`에 해당하는 귀족·자본가·학자 또는 `officers`일 때 100을 더한다. 둘 다 `korean_common_outfits`를 쓴다. |
| `korean_agitator_clothes` | 한국 문화 인물이고 `agitator_character_trigger`의 `has_role_of_type = agitator`가 맞으면 100을 더한다. `korean_common_outfits`를 쓴다. |
| `korean_imperial_clothes` | 한국 문화 자국 통치자가 미성년이거나 소유국의 `KOR_korean_empire_declared` 검사가 거짓이면 100을 더한다. 한국 문화의 10세 이상 `KOR_empress_myeongseong`에는 별도로 1000을 더한다. `korean_imperial_outfits`에는 남성복 한 벌과 여성복 두 벌이 있다. |
| `korean_empire_military_clothes` | 한국 문화 성인이고 소유국에 `KOR_korean_empire_declared`가 있어야 한다. 여기에 `military_clothes_trigger`(장군·제독), `monarchy_clothes_trigger`, 군부 소속이면서 `politician_clothes_trigger` 또는 `junta_clothes_trigger`인 경우 중 하나가 맞으면 10000을 더한다. `coats`의 `korean_empire_uniform_coats` 외에 하의 등도 함께 쓴다. |
| `child_common_east_clothes` | `european_clothes_trigger = no`이고 14세 미만이며 문화가 `heritage_group_east_asian` 등 여섯 계통 중 하나면 25000을 더한다. `children_common_outfits`의 `range = { 0 0.3 }`을 쓴다. |

한 인물에게 여러 후보가 겹칠 수 있다. 명성황후는 표의 `korean_imperial_clothes` 외에 `empress_myeongseong`도 확인한다. 두 번째 후보는 `ep1_cosmetics`와 인물 템플릿이 맞으면 90000을 더하고 `range = { 0.5 1 }`을 쓴다.

## 성별과 나이에 따른 몸

- `native_american_male_ruler_clothes`와 `native_american_female_ruler_clothes`는 `scope:character`의 `is_female = no`와 `yes`로 후보를 나눈다. 남성 쪽은 세 문화를 더 제외하고 하의도 지정한다.
- 아이 옷의 14세 분기는 `game/common/defines/00_defines.txt`의 `ADULT_AGE = 16`과 다르다. 14세와 15세는 미성년이지만 `child_common_east_clothes`의 가중치를 받지 않는다.
- `korean_common_outfits`는 `boy = male`, `girl = female`로 어른 목록을 다시 쓴다.
- 옷이 몸에 맞지 않으면 `game/gfx/portraits/portraitsettings.txt`의 `torso`를 대조한다. `male`, `boy`, `adolescent_boy`는 `male_body_entity`를, `female`, `girl`, `adolescent_girl`, `infant`는 `female_body_entity`를 쓴다.
- 여성복의 파일 구성은 `game/gfx/models/portraits/attachments/female_outfits/korean/female_outfit_korean_common_01/female_outfit_korean_common_01.asset`에서 볼 수 있다.
