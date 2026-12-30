---
name: victoria-3-balance-qa
description: Victoria 3 동아시아 플레이버 팩에서 저널 보상, 이벤트 선택지, 법률, 생산 방식과 회사의 수치가 적절한지 점검할 때 쓴다. victoria-3-balance-qa는 common/static_modifiers와 실제 부여 경로를 대조해 바닐라 범위와 중앙값을 구하고 기간, 감쇠, 중첩, 국가 규모와 AI 접근성을 검토한다. balance QA, modifier stacking, reward duration, A/B test.
---

# 보상과 불이익의 균형 검토

`game/`은 바닐라 `D:\SteamLibrary\steamapps\common\Victoria 3\game`, `mod/`는 이 저장소 뿌리다. 아래 수치는 1.15.3에서 확인했다.

수치를 정하거나 조정안을 검토할 때 **대상, 조건, 크기, 기간**부터 적는다.

- 수정 범위와 저장 형식은 [모딩 스킬](../victoria-3-modding/SKILL.md)을 따른다. 정적 보정치 구현은 `victoria-3-core-scripting`, 저널과 이벤트의 연결은 `victoria-3-journal`과 `victoria-3-event`가 맡는다.
- 표시 문구는 [현지화 스킬](../victoria-3-text-writing/SKILL.md)에 맡긴다. 오류나 미발동 원인 확인은 `victoria-3-runtime-qa`에 넘긴다.
- 실행과 자료 수집은 `victoria-3-harness-ops`, 관전 결과 집계는 `victoria-3-observer-analysis`에 맡긴다. 여기서는 비교 조건과 합격 기준을 정한다.

## 1. 정의와 부여 위치 짝짓기

`mod/common/static_modifiers/`에서 보정치 이름을 찾아 호출부까지 읽는다. `709169ca` 기준으로 `mod/common/modifiers/`에는 추적 중인 파일이 없다. 정의는 해당 기능의 기존 파일에 둔다. 모드 전용 새 이름에는 `eafp_`를 붙이고 이미 쓰이는 이름은 유지한다.

저장소 뿌리에서 저널 키와 보정치 이름을 함께 찾는다. 다른 기능이라면 두 검색어, 커밋, 경로를 바꾼다.

```powershell
$name = 'je_korean_fading_power_modifier'
Get-ChildItem -Path 'common','events' -Recurse -File -Filter '*.txt' |
    Select-String -SimpleMatch -CaseSensitive -Encoding UTF8 -Pattern $name,'je_korean_fading_power' -Context 3,5
git show --format='%h %s' 709169ca -- common/static_modifiers/eafp_korea_rework_modi.txt
```

1. `mod/documentation/modifiers.log`에서 효과 키의 `Mask`와 설명을 읽는다. 부여 대상은 `mod/documentation/effects.log`의 `add_modifier` 지원 범위와 실제 호출부에서 확인한다. `game/common/modifier_type_definitions/modifier_types.md`에 따르면 키의 가장 긴 일치 접두사가 전달 범주를 정한다. 국가가 받은 효과도 `state_` 항목은 주까지 전달될 수 있다.
2. `game/common/journal_entries/journal_entries.md`의 `outcome`에서 `effect`를 확인한다. 국가가 정해지지 않은 저널은 참가국별 `effect_all_involved`도 본다. `event_outcome_effect_desc`와 `mod/documentation/effects.log`의 `show_as_tooltip`은 표시용이므로 횟수에서 뺀다. `hidden_effect` 안의 실제 지급은 센다. `trigger_event`가 있으면 선택지까지 확인한다.
3. `name`으로 정의를 찾고 같은 대상의 `has_modifier`, `remove_modifier`와 다시 부르는 경로를 확인한다. `mod/documentation/triggers.log`의 `has_modifier`는 보유 여부만 알려 준다. 호출 횟수, 동시에 유효한 수, 실제 수혜자 수를 따로 센다.

### 바닐라 견본과 빈 틀

`game/common/static_modifiers/00_ep2_04_modifiers.txt`의 아래 정의는 `icon`, 정치적 힘, 찬성 순이다. `game/common/journal_entries/07_zaibatsu.txt`의 `je_zaibatsu` 실패 결말은 기업가에게 이 보정치를 준다. 반대 결말의 `modifier_zaibatsu_cemented`는 같은 기간에 두 값이 각각 0.3과 3이다. 두 결말을 합산하지 않는다.

```txt
# 출처: game/common/static_modifiers/00_ep2_04_modifiers.txt
modifier_zaibatsu_curtailed = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_gear_negative.dds
	interest_group_pol_str_mult = -0.3
	interest_group_approval_add = -3
}
```

```txt
# 출처: game/common/journal_entries/07_zaibatsu.txt
			ig:ig_industrialists ?= {
				add_modifier = {
					name = modifier_zaibatsu_curtailed
					days = very_long_modifier_time
					is_decaying = yes
				}
			}
```

정의와 결말의 `effect` 안에 들어갈 부분을 따로 적는다. `my_`는 견본용 접두사다. 실제로 추가할 때는 정의 이름, `add_modifier`의 `name`, 현지화 키를 같은 `eafp_` 이름으로 맞춘다. 0을 비교할 값으로 바꾸고 대상과 기간도 맞춘다.

```txt
# 견본
my_industrialists_modifier = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_gear_negative.dds
	interest_group_pol_str_mult = 0
	interest_group_approval_add = 0
}
```

```txt
# 견본
			ig:ig_industrialists ?= {
				add_modifier = {
					name = my_industrialists_modifier
					days = very_long_modifier_time
					is_decaying = yes
				}
			}
```

## 2. 비교할 표본 고르기

[바닐라 범위 표와 PowerShell 명령](references/vanilla-ranges.md)으로 같은 키의 양수·음수·0을 나눠 센다. `country_authority_add`는 권위, `country_authority_cost_add`는 권위 비용이다. 부호가 같아도 혜택의 방향이 다르다. `interest_group_pol_str_mult`와 지주를 지정한 `interest_group_ig_landowners_pol_str_mult`도 따로 센다. [만결과 사대부제](references/vanilla-ranges.md#만결과-사대부제의-비교-단위)처럼 같은 커밋의 변경도 비교 단위가 다르면 분리한다.

1. 같은 효과 키, 부여 대상, 부호를 맞춘다. 법률 유지 중, 저널 진행 중, 완료 보상, 이벤트 선택지를 따로 본다. 자료가 없으면 0건이라고 적고 비교 조건을 한 가지씩 넓힌다.
2. 기간, 감쇠, 배율, 반복 여부, 동시 효과와 포기한 보상을 대조한다. 조건이 비슷하면 중앙값을 첫 후보로 삼는다.
3. 파일, 키, 집계 단위, 제외 사유, 건수와 최소·중앙·최대를 남긴다. 가까운 사례와 후보 값이 다른 이유를 적는다. 한 연쇄에 표본이 몰리면 그 연쇄를 뺀 결과도 본다.

| 먼저 열 파일과 키 | 비교할 때 구별할 것 |
|---|---|
| `game/common/static_modifiers/00_code_static_modifiers.txt`의 `base_values`, `game/common/laws/00_distribution_of_power.txt`의 `law_autocracy` | 기본 권위 100과 법률 `modifier`의 권위 200은 서로 다른 출처다. 법률을 바꾸면 새 법률의 값에서 종전 값을 빼서 비교한다. |
| `game/common/buildings/07_government.txt`의 `building_university`, `game/common/production_methods/07_government.txt`의 `pm_scholastic_education` | `state_modifiers`의 `workforce_scaled` 아래 자격 0.1은 고용에 따라 달라진다. `game/common/production_methods/production_methods.md`에서 이 배율은 0부터 건물 레벨까지다. `level_scaled`는 레벨, `unscaled`는 고정이다. |
| `game/common/company_types/00_companies_china.txt`의 `company_kaiping_mining` | `country_tech_spread_mult = 0.1`은 `prosperity_modifier`에 있다. AI의 설립 후보 조건은 `game/common/company_types/companies.md`의 `ai_will_do`에서 본다. 번영 유지 기간은 [활성화·해제 기준](references/vanilla-ranges.md#번영과-권세)을 보고 잰다. |
| `game/common/journal_entries/08_tsarpoints.txt`의 `je_tsarpoints_master`, `game/common/static_modifiers/00_ip5_02_modifiers.txt`의 `modifier_tsarpoints` | `tsarpoints_var`가 초기값 5이면 권위와 위신은 각 2 × 5다. `scaling_modifiers_while_active`는 저널이 갱신될 때 값을 다시 평가한다. 갱신 횟수만큼 보상을 더하면 과대평가한다. |

## 3. 겹치는 효과와 기간 계산하기

**표시와 계산을 구분한다.** `game/common/modifier_type_definitions/00_modifier_types.txt`에서 `country_authority_add`는 소수 한 자리, `country_authority_mult`는 `percent=yes`다. `modifier_types.md`에 따르면 이 설정은 표시할 때만 100을 곱한다. `game/common/modifier_type_definitions/01_building_modifier_types.txt`의 `building_throughput_add`도 백분율로 표시된다. 접미사만 보고 단위를 정하면 0.1과 10을 뒤바꾸기 쉽다.

**계산식은** `game/common/script_values/script_values.md`에 따라 적힌 순서대로 읽는다.

- `game/common/script_values/ip4_je_values.txt`의 `country_coup_resistance`는 정통성을 10으로 나눈 값에 `1 + modifier:country_coup_resistance_add`를 더한다. 그 결과에 `1 + modifier:country_coup_resistance_mult`를 곱한다. 예를 들어 정통성 50, 더할 값 2, 비율 0.25라면 `(5 + 1 + 2) × 1.25 = 10`이다.
- `game/common/script_values/01_power_bloc_values.txt`의 `power_bloc_mandate_progress_per_great_power_member`는 `_add` 값에 `1 + _mult`를 곱하되 곱할 값의 하한이 0이다. 이 하한을 다른 키에 옮겨 쓰지 않는다.
- 여러 출처가 같은 키에 주는 값을 엔진이 합치는 일반식은 확인하지 못했다. 예컨대 0.1과 0.2를 함께 받은 경우에는 기준값, 각 효과만 있을 때, 둘 다 있을 때를 비교한다. 기준값이 100이라면 비율을 더한 130과 차례로 곱한 132를 구별할 수 있다. 표시 반올림이나 상한 때문에 차이가 안 보이면 판정을 보류한다.

**기간은 효과를 주는 곳에서 읽는다.** `game/common/script_values/event_values.txt`에서 `short_modifier_time`은 913일, `normal_modifier_time`은 1,825일, `long_modifier_time`은 3,650일, `very_long_modifier_time`은 7,300일이다. `game/events/oil_rush_events.txt`의 `oil_rush.2.a`는 이름이 `state_oil_rush_forever`여도 3,650일이다. `game/common/journal_entries/00_turtle_island.txt`의 `je_unite_the_nations`는 `turtle_island_state_of_nations`에 `months = -1`을 쓰고 영구라고 주석을 달았다. 기간이나 감쇠를 생략했을 때의 기본 동작은 `add_modifier` 문서에서 확인하지 못했다. 원래 단위와 생략 여부를 기록하고 만료 표시와 중간값을 본다.

`game/localization/english/concepts_l_english.yml`의 `concept_timed_modifier_desc`와 `concept_decay_desc`에 따르면 기간제 효과는 만료되면 사라진다. 감쇠 효과는 초기값에서 0까지 선형으로 줄어든다. 중도 제거와 재부여가 없다면 감쇠하는 계수의 기간 평균은 초기값의 절반이다. 최종 정치력은 별도로 잰다.

**반복 지급은 만료일을 대조한다.** 첫 효과가 끝나기 전에 다시 받으면 두 번째 지급 전후의 수치와 만료일을 기록한다. `game/common/scripted_effects/00_spanish_flu_effects.txt`의 `add_plague_modifier_effect`는 기존 `plague_modifier`를 제거한 뒤 6개월짜리로 다시 준다. `plague_level`이 2이면 `multiplier = 2`다. 제거 없이 다시 주는 경우는 따로 시험한다.

`mod/common/scripted_buttons/eafp_dowager_cixi_buttons.txt`의 `reduce_cixi_power_authority_button`은 재사용을 6개월간 막는다. `mod/common/static_modifiers/eafp_chi_modifiers.txt`의 `reduce_cixi_power_authority_country`는 권위 비용을 100 늘린다. 기간은 `very_short_modifier_time`으로 365일이다. 다른 조건이 계속 맞으면 기존 비용이 남았을 때 다시 눌러 비용이 합산되는지, 기간이 갱신되는지 본다. 배율 1.5는 인물 쪽 `reduce_cixi_power_character`에만 붙는다.

## 4. 규모와 AI 접근성 확인하기

- **국가 규모에 따른 부담을 본다.** `game/events/1848.txt`의 `1848.12.b`는 `game/common/static_modifiers/agitators_1_modifiers.txt`의 `government_food_dole`에 `money_amount_multiplier_small`을 적용한다. 지출 원값은 1이며 기간은 913일이다. `game/common/script_values/event_values.txt`의 주석은 GDP의 0.025%라고 적었지만 실제 식은 `max(100, round(root.gdp / 100000 × 0.15) × 100)`이다. GDP 10만이면 배율 100, 1천만이면 1,500이다. 두 나라에서 지출액과 기존 예산 대비 비율을 함께 본다. 하한이 걸리는 작은 나라의 부담이 가려질 수 있다.
- **플레이어 전용 경로를 가려낸다.** `game/common/scripted_buttons/00_wild_je_buttons.txt`의 `je_montenegrin_tur_raid_back`은 `visible`과 `possible` 안에 `is_player = yes`가 있어 AI가 이 버튼을 쓸 수 없다. 3장의 `reduce_cixi_power_authority_button`은 `ai_chance`에 `value = 0`만 있어 AI의 선택 가중치가 0이다. 반면 `game/common/journal_entries/07_zaibatsu.txt`의 `immediate`에는 `is_player = no`일 때 `ai_zaibatsu_curtail`과 `ai_zaibatsu_cement` 중 하나를 정하는 분기가 있다.
- **선택 기회와 실제 수혜를 나눈다.** `game/events/hawaii_events.txt`의 `hawaii_events.2.b`는 `ai_chance`의 `base = 50`에 기업가 찬성이 -5 미만일 때와 권세가 있을 때 각각 -25를 더한다. 50을 선택 확률 50%로 보고하지 않는다. `game/common/ai_strategies/03_political_strategies.txt`의 `ai_strategy_meiji_restoration`은 기업가를 `pro_interest_groups`, 지주를 `anti_interest_groups`에 둔다. 전략별로 기회·선택·수혜 횟수를 나눠 센다. `modifier_types.md`의 `ai_value`는 일부 유형에만 쓰인다. 0만으로 접근 불가를 판정하지 않는다.

## 5. 실제 조정 검토 예시 — 사라지는 권세

1. 커밋 `709169ca`에서 `mod/common/static_modifiers/eafp_korea_rework_modi.txt`의 `je_korean_fading_power_modifier`는 `interest_group_pol_str_mult`가 -0.5에서 -0.25로 바뀌었다. `game/localization/korean/concepts_l_korean.yml`의 `concept_political_strength`는 ‘정치적 힘’이다. `concept_clout_desc`의 ‘정치력’은 전체 정치적 힘에서 해당 집단이 차지하는 비중이다. 계수 차이 0.25를 정치력 25%p 증가로 환산할 수 없다.
2. `mod/common/journal_entries/eafp_korean_journal.txt`의 `je_korean_fading_power`에서 `possible`은 `c:KOR`와 `country_has_monarchy_law`를 요구한다. `game/common/scripted_triggers/00_ep2_victoria_scripted_triggers.txt`의 군주제 조건은 `law_monarchy`와 `law_social_monarchy`를 허용한다. 여기에 `eafp_var_sam_all_clear`가 있거나 `je_sedo_politics`가 없으면 된다. 완료할 때는 군주제를 유지하면서 두 조건을 모두 만족해야 한다. 이때 지주에게 3,650일간 감쇠하는 불이익을 준다. 군주의 소속을 기업가로 설정한다. `mod/events/eafp_kor_events/eafp_kor_mainline.txt`의 `eafp_kor_mainline.999.oa`는 `show_as_tooltip`으로 같은 내용을 보여 준다. 이 경로의 실제 지급은 완료당 한 번이다.
3. 저널 결말끼리 먼저 비교한다. 1장의 실패 결말에서 기업가에게 주는 `modifier_zaibatsu_curtailed`는 -0.3에서 시작해 7,300일에 걸쳐 감쇠한다. 기간을 맞추려고 [이벤트 선택지](references/vanilla-ranges.md#부여-경로별-비교)로 넓혔다. 한 집단에만 주는 3,650일 감쇠 불이익은 6건으로 -0.45부터 -0.1까지이고 중앙값은 -0.225다. 여러 집단에 주는 `red_scare.1`의 두 선택지를 포함하면 8건이다. 범위는 -0.45부터 -0.05까지, 중앙값은 -0.2다. 여기서 `mon_state_formation.7`의 4건을 빼면 나머지 4건의 중앙값은 -0.15다. 종전 값은 두 범위보다 강했고 새 값은 두 범위 안이다. `modifier_surgical_reprisal`은 같은 -0.25지만 기간은 절반이다. 이 표본만으로 지주 약화 속도가 적절하다고 판정할 수 없다.
4. 시험 예시로 완료 직전 조선 세이브를 쓴다. 군주 소속 변경은 양쪽에 유지한다. 지주에게 붙은 해당 항목의 예상값은 부여 시 기존 -50%, 변경 -25%, 1,825일 뒤 각각 -25%와 -12.5%다. 앞서 본 `00_modifier_types.txt`에서 이 키는 `percent=yes`, `decimals=0`이다. 정수 표시를 감안해 이론값과의 차이를 1%p까지 허용한다. 3,650일이 지나면 항목이 사라져야 한다. 완화가 목표라면 첫 갱신 때 지주 정치력의 하락 폭이 줄었는지와 [권세](references/vanilla-ranges.md#번영과-권세) 유지 여부도 본다. `game/common/defines/00_defines.txt`에서 `POWERFUL_IG_THRESHOLD`는 0.20, `POWERFUL_IG_CUTOFF`는 0.18이다. 경계 근처에서는 직전 상태도 적는다.

## 6. 판정과 인계

계수의 범위, 명시한 기간, 부여 지점 수와 명시된 계산식은 원문과 재집계로 판정한다. 표본 수와 최소·중앙·최대가 재현되고 단위와 비교 조건이 맞아야 한다. 여러 효과가 겹친 뒤의 실효값, 재부여, 고용 변화, AI 선택률과 장기 결과는 실행 증거가 필요하다.

- 버전, DLC와 모드 순서를 고정한다. 같은 세이브와 날짜에서 수치 하나만 바꿔 대조한다. 소국과 대국에서 각각 비교한다. 플레이어 조작과 AI 관전 결과는 분리한다.
- 실행 전에 가설, 기준일, 종료일, 반복 수, 지표와 허용 범위를 적는다. AI 시험이라면 기회가 있었던 국가 중 기한 안에 보상을 얻은 비율의 상한을 정한다. 기회가 0건이면 판정을 보류한다.
- 불러온 직후 명세가 비면 `game/localization/korean/interfaces_l_korean.yml`의 `NO_MODIFIER_DATA_COLLECTED`를 확인한다. 양쪽 모두 명세가 보이는 같은 날짜에 다시 읽는다. 명세 누락을 효과 0으로 세지 않는다.
- 실행 결과는 사전 기준 안이면 합격, 벗어나면 재조정으로 기록한다. 자료가 없거나 비교 조건이 갈리면 미확인 항목과 다음 시험을 남긴다. 수치가 의도대로 적용됐는지와 장기 결과가 목표에 맞는지를 따로 판정한다.

```text
검토 대상과 목적  [파일, 키, 대상, 변경 전후 값과 단위]
실제 지급 경로    [조건, 출처, 기간, 배율, 감쇠, 반복·제거, 동시 효과, AI 접근]
바닐라 비교       [버전, 파일과 키, 포함·제외 기준, 건수, 최소 / 중앙 / 최대]
정적 판정         [가까운 사례와 차이, 계산 근거, 확인하지 못한 동작]
시험 조건         [세이브, 국가 규모, 날짜, 고정 조건, 바꾼 한 가지, 횟수]
사전 합격 기준    [지표, 분모, 허용 범위, 관찰일]
실측과 최종 판정  [변경 전후, 증거 위치, 합격 / 재조정 / 보류, 남은 시험]
```
