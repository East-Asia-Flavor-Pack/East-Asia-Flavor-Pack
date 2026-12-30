---
name: victoria-3-character-outfit
description: Victoria 3 동아시아 플레이버 팩에서 인물과 주민의 복장을 추가하거나 착용 조건·색상·겹침을 고칠 때 쓴다. character outfit, clothes, common/genes, gfx/portraits/accessories, accessory_variations, portrait_modifiers, gfx/models/portraits의 .mesh와 .asset을 함께 확인한다. 모자와 소품은 별도 스킬에서 다룬다.
---

# 빅토리아 3 인물 복장

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

- **기존 옷을 조합하거나 입을 사람만 바꿀 때**는 아래 타고르 예부터 본다. 모델 파일을 새로 만들 필요가 없다.
- **같은 옷의 무늬나 색을 바꿀 때**는 [아이자와 세이시사이의 두 엔티티](references/outfit-chains.md)와 아래 팔레트 설명을 읽는다.
- **새 메시를 등록할 때**는 같은 자료의 단령 발췌와 [새 의상 한 벌의 빈 틀](references/new-outfit.md)을 나란히 연다. 메시 제작 과정은 다루지 않는다.

모자·안경·훈장·손 소품과 그 동작은 `victoria-3-character-accessory`에 맡긴다. 공통 편집 규칙은 [모드 작업 지침](../victoria-3-modding/SKILL.md), 문안은 [현지화 지침](../victoria-3-text-writing/SKILL.md)을 따른다.

## 기존 옷으로 새 조합 만들기

`game/gfx/portraits/portrait_modifiers/01_clothes.txt`의 `historical_debendranath_tagore_clothes`는 한 후보의 `dna_modifiers` 안에 의상과 하의를 각각 넣는다.

```txt
# 출처: game/gfx/portraits/portrait_modifiers/01_clothes.txt
    historical_debendranath_tagore_clothes = {
        dna_modifiers = {
            accessory = {
                mode = add
                gene = outfits
                template = arabic_outfits
                accessory = male_outfit_arabic_common_01
            }
            accessory = {
                mode = add
                gene = legwear
                template = european_legwear
                range = { 0 1 }
            }
        }
        weight = {
            base = 0
            modifier = {
                add = 90000
                scope:character ?= {
                    has_template = BIC_debendranath_tagore
                }
            }
        }
    }
```

1. `game/common/genes/97_genes_accessories_clothes.txt`에서 `outfits`의 `arabic_outfits`와 `legwear`의 `european_legwear`를 찾는다. 타고르의 옷은 `arabic_outfits`의 남성복 네 벌 중 하나를 `accessory`로 지목했다. `european_legwear`의 남성 목록은 `male_legwear_european_01` 한 벌이고 여성 목록은 `empty`다. 대상 성별을 바꾸면 두 목록을 다시 확인한다.
2. `mod/gfx/portraits/portrait_modifiers/eafp_clothes.txt`의 기존 후보를 고친다. 새 조합이 따로 필요하면 `eafp_clothes` 안에 고유한 후보를 넣는다. `accessory` 블록마다 `mode = add`, `gene`, `template`, 선택할 옷 또는 범위를 이 순서로 적는다. 바닐라 키를 그대로 쓰면 유전자와 액세서리를 다시 등록할 필요가 없다. [빈 틀 5단계의 착용 후보](references/new-outfit.md#5-새-옷을-입히고-기존-옷을-비우기)에서 `gene`과 `template`을 바닐라 키로 바꾸고 위 예처럼 해당 목록의 옷이나 범위를 지정한다.
3. 겉옷과 하의를 조합한 모드 사례는 `eafp_chinese_warlord_ruler_clothes_early`다. `coats`와 `legwear` 등을 쓰고 `mod/gfx/portraits/portrait_modifiers/eafp_portrait_override.txt`의 `eafp_clothes_override`에서 원래 `outfits`를 비운다. 반대로 새 조합이 `outfits` 자체를 쓰면 같은 조건으로 그 칸을 비우지 않는다. `eafp_chinese_rebel_dynasty_ruler_clothes`가 이 경우다.

## 누가 어느 옷을 입는가

`game/gfx/portraits/portrait_modifiers/01_clothes.txt`의 `clothes`는 `usage = game`, `selection_behavior = weighted_random`, `fallback = default_clothes`를 명시한다. `default_clothes` 자체도 `weight`의 `base = 1`로 `outfits`의 `peasant_outfits`를 쓴다. 모드 `eafp_clothes`는 앞 두 필드만 쓴다. 생략한 `fallback`의 동작을 바닐라 그룹과 같다고 전제하지 않는다.

### 특정 인물에게 한 벌을 지정하기

**어떤 후보를 고를지**와 **그 후보 안에서 어떤 옷을 쓸지**를 따로 정한다.

1. `weight`에 `base = 0`을 쓰고 `modifier` 안에 `add`와 대상 조건을 둔다. 타고르의 `has_template`에는 `game/common/character_templates/country_bic.txt`의 `BIC_debendranath_tagore`가 들어간다. `mod/documentation/triggers.log`의 `has_template`는 그 틀로 생성된 인물을 검사한다. 표시 이름이나 `dna_debendranath_tagore`를 넣으면 키가 맞지 않는다.
2. `weighted_random`은 같은 그룹의 후보를 가중치에 따라 고른다. 타고르의 90000이나 모드의 10000은 가산점이다. 그 값만으로 착용을 보장할 수 없다. 모드에서 한 벌로 고정하려면 `eafp_clothes` 안에서 그 인물에게 양의 가중치를 주는 다른 후보를 찾는다. 그 후보의 조건에서 대상 인물을 뺀다. `mod/common/scripted_triggers/eafp_korea_clothes_triggers.txt`의 `eafp_joseon_general_clothes_trigger`는 `eafp_joseon_high_official_clothes_trigger = no`로 단령을 입을 장군을 제외한다.
3. `accessory` 블록 안에서 한 벌을 지목하려면 `range` 대신 `accessory`에 해당 성별 목록의 키를 쓴다. `mod/docs/art/Seonbi/README.md`의 심의 예가 이 방식이다. `range = { 0 1 }`은 전체 범위다. 일부만 고르는 `range`는 목록 순서와 비중이 바뀌면 다시 확인한다. `eafp_korean_daewonsu_clothes`는 `value = 0`으로 대원수복을 입힌다. 같은 값을 쓰는 `eafp_clothes_override`가 옷을 비우는 이유는 `no_outfit`의 목록이 `empty`를 가리키기 때문이다.
4. 다른 그룹이 같은 옷을 더하거나 비우는지도 본다. `eafp_outfits`로 전신복을 입힐 때는 단령처럼 착용과 `outfits` 해제에 같은 조건을 쓴다. 덧입은 옷이 남으면 `eafp_korean_seonbi_clothes`에서 `coats`, `civilian_coats`, `waistcoats`, `shirt`, `legwear`, `top_layer`, `belts`를 각각 비운 방식을 대조한다. 필요한 칸만 비운다.

`game/common/dna_data/dna_data.md`는 `dna` 문자열과 `portrait_info` 안의 `genes` 형식을 설명한다. `game/common/dna_data/00_aizawa_seishisai.txt`의 `outfits`에는 `japanese_common_outfits`가 적혀 있다. 같은 인물의 `aizawa_seishisai_clothes`는 `has_dlc_feature = ep2_cosmetics`와 `has_template = JAP_aizawa_seishisai`를 검사해 `ep2_character_outfits`를 지정한다. DNA 파일 하나만 읽으면 이 분기를 놓친다.

### 문화·직책·신분·나이별 조건

아래 후보는 모두 `game/gfx/portraits/portrait_modifiers/01_clothes.txt`에 있다. 조건 이름의 뜻은 `game/common/scripted_triggers/00_clothes_triggers.txt`에서 확인한다. `korean_clothes_trigger`는 `scope:character`의 `culture = cu:korean`을, `korean_clothes_pop_trigger`는 `scope:pop`의 같은 문화 조건을 검사한다. 국가 태그로 두 조건을 대신하면 다른 나라에 사는 한국 문화 인물이 빠진다.

| 후보 | 가중치가 붙는 조건과 옷 |
| --- | --- |
| `korean_pop_clothes` | 한국 문화 주민이 `poor_clothes_pop_trigger`, `middle_clothes_pop_trigger`, `soldier_clothes_pop_trigger`, `clergy_clothes_pop_trigger` 중 하나에 해당하면 500을 더한다. `korean_low_outfits`를 쓴다. |
| `korean_clothes` | 한국 문화 인물은 자국 통치자가 아닐 때 100을 더한다. 한국 문화 주민은 `upper_clothes_pop_trigger`에 해당하는 귀족·자본가·학자 또는 `officers`일 때 100을 더한다. 둘 다 `korean_common_outfits`를 쓴다. |
| `korean_agitator_clothes` | 한국 문화 인물이고 `agitator_character_trigger`의 `has_role_of_type = agitator`가 맞으면 100을 더한다. `korean_common_outfits`를 쓴다. |
| `korean_imperial_clothes` | 한국 문화 자국 통치자가 미성년이거나 소유국의 `KOR_korean_empire_declared` 검사가 거짓이면 100을 더한다. 한국 문화의 10세 이상 `KOR_empress_myeongseong`에는 별도로 1000을 더한다. `korean_imperial_outfits`에는 남성복 한 벌과 여성복 두 벌이 있다. |
| `korean_empire_military_clothes` | 한국 문화 성인이고 소유국에 `KOR_korean_empire_declared`가 있어야 한다. 여기에 `military_clothes_trigger`(장군·제독), `monarchy_clothes_trigger`, 군부 소속이면서 `politician_clothes_trigger` 또는 `junta_clothes_trigger`인 경우 중 하나가 맞으면 10000을 더한다. `coats`의 `korean_empire_uniform_coats` 외에 하의 등도 함께 쓴다. |
| `child_common_east_clothes` | `european_clothes_trigger = no`이고 14세 미만이며 문화가 `heritage_group_east_asian` 등 여섯 계통 중 하나면 25000을 더한다. `children_common_outfits`의 `range = { 0 0.3 }`을 쓴다. |

한 인물에게 여러 후보가 겹칠 수 있다. 명성황후는 표의 `korean_imperial_clothes` 외에 `empress_myeongseong`도 확인한다. 두 번째 후보는 `ep1_cosmetics`와 인물 템플릿이 맞으면 90000을 더하고 `range = { 0.5 1 }`을 쓴다.

`native_american_male_ruler_clothes`와 `native_american_female_ruler_clothes`는 `scope:character`의 `is_female = no`와 `yes`로 후보를 나눈다. 남성 쪽은 세 문화를 더 제외하고 하의도 지정한다. 아이 옷의 14세 분기는 `game/common/defines/00_defines.txt`의 `ADULT_AGE = 16`과 구분한다.

옷이 몸에 맞지 않으면 `game/gfx/portraits/portraitsettings.txt`의 `torso`도 대조한다. `male`과 `boy`는 `male_body_entity`, `female`과 `girl`은 `female_body_entity`를 쓴다. `adolescent_boy`는 `male_body_entity`, `adolescent_girl`과 `infant`는 `female_body_entity`를 쓴다. 여성복의 파일 구성은 `game/gfx/models/portraits/attachments/female_outfits/korean/female_outfit_korean_common_01/female_outfit_korean_common_01.asset`에서 볼 수 있다.

## 새 의상을 등록하는 순서

[두 벌의 원문 발췌](references/outfit-chains.md)에서 아래 이름이 양쪽 파일에 어떻게 쓰였는지 확인하고 [빈 틀](references/new-outfit.md)을 채운다.

1. **기본 메시와 체형별 메시를 등록한다.** `game/gfx/models/portraits/attachments/male_outfits/japanese/common_01/male_outfit_japanese_common_01.asset`에서 `pdxmesh`의 `name`, `file`, `blend_shape`, `meshsettings` 순서를 본다. `file`은 기본 `.mesh`다. `blend_shape`마다 `id`와 체형 메시 파일인 `type`을 짝짓는다. 이 예는 `fat`, `gaunt`, `infant`, `old`, `thick`, `thin` 여섯 가지다. `mod/docs/art/Dallyeong/README.md`의 단령도 기본 메시와 체형 메시의 면 구성과 UV 좌표를 맞췄다.
2. **메시 안의 이름과 재질을 맞춘다.** `meshsettings`의 `name`은 이 메시 안의 `male_outfit_japanese_common_01Shape`다. `index = 0` 뒤로 `texture_diffuse`, `texture_normal`, `texture_specular`에 각각 `_diffuse.dds`, `_normal.dds`, `_properties.dds`를 넣는다. 끝에 `shader`와 `shader_file`을 적는다. 이 `index`는 유전자 번호와 별개다.
3. **엔티티를 메시와 연결한다.** `entity`의 `name`을 정하고 `pdxmesh`에 앞의 메시 이름을 넣는다. `attribute`의 `name`은 `body_bs_fat` 같은 몸의 속성이다. `blend_shape`에는 앞서 등록한 `id`를 쓴다. 무늬를 쓰면 그 뒤에 `game_data`를 둔다.
4. **액세서리에 엔티티를 지정한다.** `game/gfx/portraits/accessories/clothes.txt`와 `mod/gfx/portraits/accessories/eafp_clothes.txt`에서 `set_tags` 다음의 `entity` 블록을 본다. 안쪽 `required_tags = ""`, `shared_pose_entity = torso` 뒤에 `entity`로 엔티티 이름을 넣는다. 바깥 키가 유전자 목록에 들어간다. `male_outfit_korean_common_01`은 팔·가슴·배만 줄이고 `male_outfit_korean_dallyeong`은 다리도 줄인다. `game/common/genes/99_genes_special.txt`의 `gene_shrink_body`와 `game/gfx/portraits/portrait_modifiers/01_shrink_body.txt`의 `shrink_body`에서 태그에 대응하는 변형을 확인한다.
5. **성별과 나이에 맞는 목록을 채운다.** `game/common/genes/genes.md`는 색상과 데칼 위주의 불완전한 예다. 옷은 `game/common/genes/97_genes_accessories_clothes.txt`처럼 `special_genes` 안의 `accessory_genes`에서 찾는다. `outfits`는 `inheritable = no` 뒤에 템플릿을 둔다. 템플릿은 `index`, `male`, `female`, `boy`, `girl` 순으로 대조한다. `korean_common_outfits`는 `boy = male`, `girl = female`로 목록을 재사용한다. `children_common_outfits`는 남녀 아이 목록을 따로 적었다. `japanese_shogun_outfits`의 남성 목록에서 검은 옷 앞의 3과 흰색·금색 옷 앞의 1은 선택 비중이다.
6. **번호를 확인하고 착용 후보에 연결한다.** 같은 유전자 안에서 새 템플릿의 이름과 `index`가 겹치지 않게 한다. 바닐라 `outfits`는 64개가 0부터 63을 쓴다. `indian_high_outfits`의 32는 14보다 앞에 있으므로 줄 순서로 빈 번호를 짐작하지 않는다. `outfits`의 `no_outfit`과 `coats`의 `no_coat`는 각각 1이다. `mod/common/genes/eafp_genes_accessories_clothes.txt`의 `eafp_outfits`는 7개가 100부터 106을 쓴다. 기존 번호를 보존하고 추가 직전에 사용 중인 번호를 다시 센다. 마지막으로 `dna_modifiers`의 `gene`에는 부모 키, `template`에는 그 아래 템플릿 키를 넣고 `weight`를 작성한다.

## 같은 메시의 색과 무늬 바꾸기

1. `game/gfx/portraits/accessory_variations/asian.txt`의 `male_outfit_japanese_common_01`과 `male_outfit_japanese_common_01_seishisai`를 대조한다. 기존 옷을 유지하려면 별도 `entity`에서 원래 `pdxmesh`, 체형 연결과 `pattern_mask`를 재사용한다. `game_data` 안의 `portrait_entity_user_data`, 그 안의 `portrait_accessory`에서 `variation`을 바꾼다. 새 엔티티를 고를 액세서리와 유전자 목록도 연결한다.
2. 기존 배색을 그대로 쓰면 그 `variation`의 `name`을 지정한다. 배색만 새로 조합하면 `mod/gfx/portraits/accessory_variations/my_clothes.txt`에 새 `variation`을 두고 원래 `pattern`을 유지한 채 `color_palette`의 `texture`를 바꾼다. 무늬도 바꾸려면 `pattern`의 `weight` 아래 `r`, `g`, `b`, `a`별로 `textures`에는 `pattern_textures` 이름, `layout`에는 `pattern_layout` 이름을 넣는다. 예를 들어 `generic_cotton_standard_fine_01`의 `colormask`, `normal`, `properties`와 `plain_fabric_layout`의 `scale`, `rotation`, `offset`을 확인한다.
3. `game/../jomini/gfx/FX/jomini/portrait.shader`에서 `MainCode PS_attachment`와 각 `Effect`를 확인한다. `portrait_attachment_pattern`과 `portrait_attachment_pattern_alpha_to_coverage`는 무늬를 적용한다. `portrait_attachment`는 무늬를 적용하지 않는다. `mod/gfx/models/portraits/attachments/male_outfits/korean/01_low/male_outfit_korean_01_low.asset`은 바닐라와 같은 경로에 `variation`을 남겨 두고 이 일반 셰이더를 쓴다. 색이 그대로라면 바닐라 원본과 모드 파일의 `shader`부터 비교한다.
4. `game/gfx/portraits/accessory_variations/example.txt` 주석은 팔레트 폭을 4로 설명한다. 설치본의 `game/../jomini/gfx/FX/jomini/portrait_accessory_variation.fxh`에서 `ApplyVariationPatterns`는 첫 UV로 옷의 부위 마스크를, 둘째 UV로 무늬를 읽는다. `ApplyPattern`의 팔레트 경로는 **16열**을 쓴다. 부위 마스크의 빨강·초록·파랑·알파에 각각 네 열씩 배정한다. 각 묶음은 무늬 `colormask`의 네 채널에 대응한다. 한 인스턴스에서 같은 난수로 행을 정하며 기본색에 무늬 색과 재질의 음영을 곱한다. 옷 한 벌을 지정해도 팔레트 행까지 고정되지는 않는다.

## 증상별 점검과 합격 기준

| 증상 | 먼저 확인할 곳 |
| --- | --- |
| 기본 옷으로 돌아간다 | `default_clothes`와 대상 후보의 `weight`를 대조한다. `scope:pop`과 `scope:character`, 인물 템플릿, DLC, 나이, 직책 변경 전후를 따로 확인한다. |
| 옷이 통째로 안 보인다 | 해제 조건만 참인지 본다. `gene`과 `template`, 성별 목록, 액세서리 바깥 키, 안쪽 엔티티, `pdxmesh`, 파일 이름과 내부 `Shape`를 차례로 맞춘다. |
| 자수나 옷자락이 투명하다 | `texture_diffuse`의 알파와 `shader`를 짝지어 확인한다. `mod/docs/art/Daeryebok/README.md`와 `mod/gfx/models/portraits/attachments/male_outfits/korean/daeryebok_1900/male_outfit_korean_daeryebok_1900.asset`은 자수 외곽에 `portrait_attachment_alpha_to_coverage`를 쓴다. |
| 살이 뚫고 나오거나 두 벌이 겹친다 | 살이 보이면 `shrink_arms` 등 해당 부위 태그와 체형별 `attribute`부터 본다. 옷이 겹치면 `no_outfit` 외에 별도 겉옷·하의가 남았는지 확인한다. |

저장소 뿌리에서 단령 예의 키를 작업한 이름으로 바꿔 실행한다.
`rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
rg -n 'eafp_korean_dallyeong_outfits|male_outfit_korean_dallyeong|eafp_joseon_high_official_clothes_trigger' common/genes common/scripted_triggers gfx/portraits gfx/models/portraits/attachments/male_outfits -g '*.txt' -g '*.asset'
rg -n 'eafp_outfits\s*=|index\s*=' common/genes/eafp_genes_accessories_clothes.txt
Get-ChildItem -File 'gfx/models/portraits/attachments/male_outfits/korean/dallyeong'
```

정의와 참조가 맞고 같은 유전자 안에 번호 중복이 없어야 한다. 단령 예에서는 기본 메시 하나, 체형 메시 여섯 개, DDS 세 장과 `.asset` 하나가 나온다. [로그 확인 방법](../victoria-3-modding/references/validation.md)과 `victoria-3-runtime-qa`에 따라 실제 초상화도 확인한다. 대상과 비대상, 아이와 성인, 겸직이나 정권 교체 전후를 비교한다. 대상만 의도한 옷을 입고 원래 옷과 겹치지 않으며 `error.log`와 `game.log`에 관련 오류가 새로 생기지 않아야 합격이다. 게임을 실행하지 않았으면 화면과 로그 결과는 미확인으로 남긴다.
