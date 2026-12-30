---
name: victoria-3-character-outfit
description: Victoria 3 동아시아 플레이버 팩에서 인물과 주민의 옷, 모자·머리 장식·안경·훈장·손 소품을 추가하거나 착용 조건과 색상을 고칠 때 쓴다. 두 벌이 겹치거나 살·머리카락이 뚫고 나올 때, 소품이 손에서 뜨거나 이벤트 초상의 소품 동작이 어긋날 때도 쓴다. character outfit, clothes, character accessory, headgear, props, common/genes, gfx/portraits/accessories, accessory_variations, portrait_modifiers, portrait_animations, gfx/models/portraits/attachments의 .mesh와 .asset 연결, 부착점과 태그를 함께 확인한다.
---

# 빅토리아 3 인물 복장과 액세서리

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

아래 순서는 옷, 모자, 소품에 공통이다. 하려는 일에 맞는 자료를 함께 연다.

| 하려는 일 | 함께 열 자료 |
| --- | --- |
| 기존 옷을 조합하거나 입을 사람만 바꾼다 | [착용 후보와 조건 사례](references/clothes-candidates.md) |
| 같은 옷의 색이나 무늬를 바꾼다 | [무늬와 팔레트](references/patterns.md) |
| 새 옷을 등록한다 | [두 벌의 원문 발췌](references/outfit-chains.md)와 [새 의상의 빈 틀](references/new-outfit.md) |
| 모자를 씌우거나 머리카락 관통을 고친다 | [갓·전립과 모자의 빈 틀](references/headgear.md) |
| 왕관·안경·훈장·머리 장식이 어느 파일에 있는지 찾는다 | [장식과 소품의 위치](references/accessory-map.md) |
| 손에 든 물건, 자세, 이벤트 초상을 고친다 | [군도와 등채, 소품의 빈 틀](references/hand-props.md) |

메시와 텍스처 제작, Blender 착용 검사, 렌더 검증은 [3D 모델링](../victoria-3-3d-modeling/SKILL.md)에 맡긴다. 여기서는 `.mesh`와 DDS가 준비된 뒤의 등록, 착용 조건, 동작 연결을 다룬다. 편집의 공통 규칙은 [모드 작업 지침](../victoria-3-modding/SKILL.md), 문안은 [현지화 지침](../victoria-3-text-writing/SKILL.md)을 따른다.

## 연결 순서와 파일

착용 후보가 유전자 템플릿을 고르고, 템플릿의 성별 칸이 액세서리 키를 고른다. 액세서리는 `.asset`의 `entity`를, `entity`는 `pdxmesh`를 부른다. 안 보이거나 엉뚱한 것이 보이면 이 순서대로 이름을 맞춘다.

| 단계 | 옷 | 모자·머리 모양 | 안경·훈장·손 소품 |
| --- | --- | --- | --- |
| 착용 후보 `gfx/portraits/portrait_modifiers/` | `01_clothes.txt`의 `clothes`, 모드 `eafp_clothes.txt` | `01_headgear.txt`의 `headgear`, `01_hairstyles.txt`, 모드 `eafp_headgear.txt` | `01_accessories.txt`의 `accessories`, `01_animation_props.txt`의 `animations_props`, 모드 `eafp_accessories.txt` |
| 유전자 `common/genes/` | `97_genes_accessories_clothes.txt`, 모드 `eafp_genes_accessories_clothes.txt` | `98_genes_accessories_headgear.txt`, `02_genes_accessories_hairstyles.txt`, 모드 `eafp_genes_accessories_headgear.txt` | `04_genes_accessories_misc.txt`의 `props`, 97번 파일의 `medals`, 모드 `eafp_genes_korean_flavor.txt` |
| 액세서리 `gfx/portraits/accessories/` | `clothes.txt`, 모드 `eafp_clothes.txt` | `headgear.txt`, `hairstyles.txt`, 모드 `eafp_headgear.txt` | `props.txt`, 훈장은 `clothes.txt`, 모드 `eafp_korean_acc.txt` |
| 부착점 | `shared_pose_entity = torso` | `shared_pose_entity = head` | 물건마다 `head`, `torso`, 손의 `node` 중 하나 |

모델은 모두 `gfx/models/portraits/attachments/` 아래에 있다. 모드에서는 기존 파일의 해당 후보를 먼저 고치고, 새로 넣는 키에는 `eafp_`를 붙인다. 바닐라 물건을 그대로 쓰면 유전자와 액세서리를 다시 등록할 필요가 없다.

## 1. 누가 착용하는지 정하기

**어떤 후보를 고를지**는 `weight`가, **그 후보 안에서 무엇을 착용할지**는 `dna_modifiers`가 정한다. 다음 후보 하나에 두 가지가 모두 들어 있다.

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

1. **선택 그룹의 기본값을 읽는다.** 바닐라의 `clothes`, `headgear`, `accessories`와 모드의 대응 그룹은 `usage = game`과 `selection_behavior = weighted_random`을 쓴다. 기본값은 그룹마다 다르다. `clothes`는 `fallback = default_clothes`, `headgear`는 `fallback = no_headgear`를 명시하고 `accessories`의 `fallback` 줄은 주석이다. 모드의 `eafp_clothes`와 `eafp_headgear`에는 `fallback`이 없다. 다른 그룹의 기본값을 그대로 전제하지 않는다. 동작이 부르는 `animations_props`는 `usage = none`이다.
2. **조건을 `weight`에 쓴다.** `base = 0`에서 시작해 `modifier` 안에 `add`와 대상 조건을 둔다. 인물 조건은 `scope:character`, 주민 조건은 `scope:pop`까지 들어가 확인한다. `korean_clothes_trigger` 같은 조건의 뜻은 `game/common/scripted_triggers/00_clothes_triggers.txt`에 있다. 특정 인물은 `has_template`으로 고르며 값은 `common/character_templates`의 키다. 표시 이름이나 DNA 이름을 넣으면 맞지 않는다.
3. **가산점만 믿지 않는다.** 90000이나 10000은 확률을 높이는 가중치일 뿐 착용을 보장하지 않는다. 한 가지로 고정하려면 같은 그룹에서 그 인물에게 양의 가중치를 주는 다른 후보를 찾아 조건에서 뺀다. `mod/common/scripted_triggers/eafp_korea_clothes_triggers.txt`의 `eafp_joseon_general_clothes_trigger`는 `eafp_joseon_high_official_clothes_trigger = no`로 단령을 입을 장군을 제외한다.
4. **물건을 좁힌다.** `accessory` 블록에 `mode`, `gene`, `template`을 이 순서로 쓰고 다음 중 하나를 더한다. 이 값들은 템플릿 목록 안의 선택이며 착용 확률이 아니다.
   - 안쪽 `accessory`는 목록의 키 하나를 지목한다. 한 가지로 고정할 때 쓴다.
   - `range = { 0 1 }`은 목록 전체다. 일부만 고르는 `range`는 목록의 순서나 비중이 바뀌면 다시 확인한다.
   - `value`는 한 지점을 고른다. 목록이 하나뿐인 군도(`value = 1.0`)나 대원수복(`value = 0`)에 쓴다.
5. **`mode`를 구분한다.** 옷, 모자, 소품을 더할 때는 `mode = add`다. 전립처럼 머리 모양을 바꿔 끼울 때는 `hairstyles`에 `mode = replace`를 쓴다.

## 2. 유전자 목록과 번호 확인하기

- **템플릿의 숫자는 두 가지다.** `index`는 템플릿 번호이고, 목록의 `1 = empty`에서 왼쪽 수는 후보 비중이다. `japanese_shogun_outfits`의 남성 목록은 검은 옷에 3, 흰색·금색 옷에 1을 준다. 번호는 같은 유전자 안에서 겹치지 않아야 한다.
- **성별·나이 칸은 `male`, `female`, `boy`, `girl`이다.** `boy = male`은 남성 목록을 다시 쓴다는 뜻이고 `children_common_outfits`처럼 아이 목록을 따로 적기도 한다. 칸이 비었거나 `empty`인지도 본다. 대상 성별을 바꾸면 모든 `accessory` 블록의 목록을 다시 확인한다.
- **빈 값의 이름과 번호가 다르다.** `outfits`의 `no_outfit`, `coats`의 `no_coat`, `headgear`의 `no_headgear`는 `index = 1`이고 `props`의 `no_prop`은 `index = 0`이다. 모두 남성 칸이 `empty`이고 나머지 칸도 이를 쓴다.
- **빈 번호는 추가 직전에 센다.** 바닐라 `outfits`는 64개가 0부터 63을 쓰며 `indian_high_outfits`의 32가 14보다 앞에 있다. 줄 순서로 짐작하지 않는다. 모드의 `eafp_outfits`는 100~106, `eafp_headgear`는 200~208과 211·212, `eafp_korean_props`는 1·2를 쓴다. 기존 번호는 보존한다.
- **유전자의 바깥 블록이 다르다.** `outfits`와 `headgear`, 모드 유전자는 `special_genes` 안의 `accessory_genes`에 있다. `props`와 `hairstyles`는 최상위 `accessory_genes`에 있다. `outfits`, `headgear`, `props`는 `inheritable = no`다. `game/common/genes/genes.md`는 색상과 데칼 위주의 불완전한 예라 이 구조를 확인하는 데 쓰지 않는다.

## 3. 준비된 모델 등록하기

바닐라 갓과 군도는 액세서리 `<키>`에 `<키>_entity`, `<키>_mesh`, `<키>Shape`를 맞추고 텍스처에는 `_diffuse.dds`, `_normal.dds`, `_properties.dds`를 붙인다. 새 모델도 이 형식을 따른다.

1. **메시를 등록한다.** `.asset`의 `pdxmesh`에 `name`, `file`, `blend_shape`, `meshsettings`를 차례로 쓴다. `file`은 기본 `.mesh`이고 `blend_shape`마다 `id`와 체형 메시 파일인 `type`을 짝짓는다. 체형 메시는 기본 메시와 면 구성, UV 좌표가 같아야 한다.
2. **메시 안의 이름과 재질을 맞춘다.** `meshsettings`의 `name`은 메시 안의 `Shape` 이름이다. `index` 뒤로 `texture_diffuse`, `texture_normal`, `texture_specular`에 DDS 세 장을 넣고 `shader`와 `shader_file`을 적는다. `texture_specular`에는 `_properties.dds`가 들어간다. 이 `index`는 유전자 번호가 아니라 재질 번호다.
3. **셰이더를 고른다.** 색이 기본 텍스처에 있으면 `portrait_attachment`, 무늬와 팔레트를 쓰면 `portrait_attachment_pattern`이다. 자수나 옷자락처럼 알파로 오려 내는 부분이 있으면 각각의 `_alpha_to_coverage`판을 쓴다.
4. **엔티티를 연결한다.** `entity`의 `pdxmesh`에 앞의 메시 이름을 넣고, `attribute`로 몸의 속성과 `blend_shape`의 `id`를 잇는다. 무늬를 쓰면 그 뒤에 `game_data`를 둔다.
   - 옷은 `body_bs_fat`, `body_bs_gaunt`, `body_bs_infant`, `body_bs_old`, `body_bs_thick`, `body_bs_thin` 여섯 줄이다.
   - 갓처럼 얼굴에 따라 변하는 모자는 `head_bs_fat_head`와 `head_bs_gaunt_head` 두 줄이다.
   - 군도·등채 같은 손 소품은 `attribute`를 생략한다.
5. **액세서리 키를 만든다.** 필요하면 `set_tags`를 쓰고, `entity` 블록에 `required_tags = ""`, 부착점, 안쪽 `entity`를 차례로 넣는다. 유전자 목록에는 바깥 키를, 안쪽 `entity`에는 `.asset`의 이름을 쓴다.
6. **부착점을 정한다.** 몸이나 머리의 자세를 따라가면 `shared_pose_entity`, 손에 들면 `node = "bn_l_prop"`(왼손)이나 `node = "bn_r_prop"`(오른손)이다. 물건 이름으로 손을 짐작하지 않는다. 같은 `prop_large_sack_entity`도 `prop_large_sack`은 오른손, `female_prop_large_sack`은 왼손에 붙는다.
7. **유전자 템플릿과 착용 후보에 연결한다.** `gene`에는 부모 키, `template`에는 그 아래 템플릿 키를 넣는다.

## 4. 겹침과 관통 막기

- **모드 물건을 입히면 바닐라 물건을 비운다.** 두 쪽은 유전자와 선택 그룹이 달라 함께 나온다. `mod/gfx/portraits/portrait_modifiers/eafp_portrait_override.txt`의 `eafp_clothes_override`는 `outfits`를 `no_outfit`으로, `eafp_headgear_override`는 `headgear`를 `no_headgear`로 비운다. 착용과 해제에 같은 조건을 쓴다. 새 조합이 바닐라 `outfits` 자체를 쓰면 그 칸은 비우지 않는다.
- **따로 입힌 부분도 확인한다.** `outfits`를 비워도 `coats`, `civilian_coats`, `waistcoats`, `shirt`, `legwear`, `top_layer`, `belts`는 남을 수 있다. `mod/gfx/portraits/portrait_modifiers/eafp_clothes.txt`의 `eafp_korean_seonbi_clothes`처럼 겹치는 칸만 비운다. 군복에 달린 `epaulettes`, `aiguillettes`, `sashes`, `medals`까지 비운 예는 `eafp_korean_daewonsu_clothes`다.
- **살이 옷을 뚫으면 몸을 줄이는 태그를 본다.** 옷의 `set_tags`에 `shrink_arms`, `shrink_legs`, `shrink_chest`, `shrink_belly` 중 덮는 부위를 적는다. `male_outfit_korean_common_01`은 다리를 빼고 셋만, `male_outfit_korean_dallyeong`은 넷을 모두 쓴다. 태그에 대응하는 변형은 `game/common/genes/99_genes_special.txt`의 `gene_shrink_body`와 `game/gfx/portraits/portrait_modifiers/01_shrink_body.txt`의 `shrink_body`에 있다.
- **머리카락이 모자를 뚫으면 머리 모양의 태그를 본다.** 모자가 `set_tags`로 준 태그를 머리카락의 `required_tags`가 받아 모자용 모델로 바꾼다. 모자에 `cap1`을 더해도 실제로 선택된 머리 모양에 `cap1` 행이 없으면 달라지지 않는다. 그때는 머리 모양을 `male_hair_european_04`로 바꿔 끼운다. [태그의 원문과 예외](references/headgear.md#모자의-태그와-머리카락의-분기)를 확인한다.

## 5. 손 소품과 이벤트 초상 연결하기

1. **화면이 요청하는 동작 그룹을 찾는다.** GUI의 `GetAnimatedPortrait`와 `GetPortrait`는 대개 세 번째 인수로 `game/gfx/portraits/portrait_animations/animations.txt`의 그룹을 고른다. 시작 화면의 북마크 초상처럼 이 인수가 없는 호출도 있다. 전투는 `commander_vs_left`와 `commander_vs_right`, 두 인물 이벤트 창 `event_window_2char`는 양쪽 모두 `idle`을 요청한다.
2. **한 후보에 자세와 소품을 함께 둔다.** 해당 그룹의 성별 칸에서 후보의 `animation`에 `head`와 `torso` 자세를 주고, 같은 후보의 `portrait_modifier`에 소품 그룹과 후보를 적는다. 군도는 `animations_props = saber_attachment`, 모드의 등채는 `eafp_animation_props = eafp_deungchae_attachment`다. 손을 편 자세에 붙이면 손잡이가 손 밖에 남는다.
3. **모드에서는 `INJECT:`로 확장한다.** `mod/gfx/portraits/portrait_animations/zz_eafp_*.txt`처럼 대상 이름을 붙인 파일에서 `INJECT:idle`을 열고 `eafp_`로 시작하는 후보를 넣는다.
4. **다른 화면에 번지는지 본다.** `idle`은 이벤트 밖에서도 쓰인다. 이벤트 본문에서 동작을 직접 고정하는 문법은 확인하지 못했다. 전용 창의 초상 호출은 [GUI 패널](../victoria-3-gui-panel/SKILL.md), 창과 인물의 연결은 [이벤트 스크립트](../victoria-3-event/SKILL.md)에서 확인한다.

## 증상별 점검과 합격 기준

| 증상 | 먼저 확인할 곳 |
| --- | --- |
| 기본 옷이나 맨머리로 돌아간다 | 그룹의 `fallback`과 `no_headgear` 같은 빈 후보의 가중치를 대상 후보와 대조한다. `scope:pop`과 `scope:character`, 인물 템플릿, DLC, 나이, 직책 변경 전후를 따로 본다. |
| 통째로 안 보인다 | 해제 조건만 참인지 본다. 그다음 `gene`과 `template`, 성별 칸, 액세서리 바깥 키, 안쪽 `entity`, `pdxmesh`, 파일 이름과 내부 `Shape`를 차례로 맞춘다. |
| 장식 일부만 사라지거나 투명하다 | `meshsettings`의 `index`별 재질을 본다. `texture_diffuse`의 알파와 `shader`를 짝지어 확인한다. `mod/gfx/models/portraits/attachments/male_outfits/korean/daeryebok_1900/male_outfit_korean_daeryebok_1900.asset`은 자수 외곽에 `portrait_attachment_alpha_to_coverage`를 쓴다. 근거는 `mod/docs/art/Daeryebok/README.md`에 있다. |
| 색이나 무늬가 그대로다 | 일반 셰이더인지, 모드가 같은 경로의 `.asset`을 덮었는지 본다. [무늬와 팔레트](references/patterns.md)를 연다. |
| 살이 뚫고 나오거나 두 벌이 겹친다 | 4절의 태그, 체형별 `attribute`, 바닐라 칸 해제를 본다. |
| 머리카락이 모자를 뚫거나 모자가 둘이다 | 선택된 머리 모양의 태그 분기와 `eafp_headgear_override`의 조건을 본다. |
| 소품이 뜨거나 이벤트에서만 없다 | 화면이 요청한 그룹, 후보의 `weight`, `portrait_modifier`, 부착 노드와 `torso` 자세의 조합을 본다. |

저장소 뿌리에서 고친 키로 바꿔 검색한다. 등채라면 `eafp_deungchae_attachment|eafp_gene_deungchae|eafp_prop_deungchae`를 넣는다. `rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
rg -n 'eafp_korean_dallyeong_outfits|male_outfit_korean_dallyeong|eafp_joseon_high_official_clothes_trigger' common/genes common/scripted_triggers gfx/portraits gfx/models/portraits/attachments -g '*.txt' -g '*.asset'
rg -n 'eafp_outfits\s*=|index\s*=' common/genes/eafp_genes_accessories_clothes.txt
Get-ChildItem -File 'gfx/models/portraits/attachments/male_outfits/korean/dallyeong'
```

- **파일**: 후보, 템플릿, 액세서리, 모델의 정의와 참조가 이어지고 대상 칸이 비어 있지 않으며 번호가 겹치지 않는다. 단령 폴더에는 기본 메시 하나, 체형 메시 여섯 개, DDS 세 장과 `.asset` 하나가 있다.
- **모델**: 새 모델이나 자세는 [3D 모델링](../victoria-3-3d-modeling/SKILL.md)의 착용 검사를 통과해야 한다.
- **게임**: [런타임 QA](../victoria-3-runtime-qa/SKILL.md)와 [로그 확인 방법](../victoria-3-modding/references/validation.md)에 따라 대상과 비대상, 아이와 성인, 겸직이나 정권 교체 전후를 비교한다. 소품은 평상시, 전투의 양쪽, 이벤트 창을 모두 본다. 대상만 의도한 차림을 하고 원래 옷이나 모자와 겹치지 않아야 한다. `error.log`와 `game.log`에 고친 키와 관련된 오류가 새로 생기지 않아야 한다.
- 실행하지 못한 화면과 로그 결과는 미확인으로 남긴다.
