---
name: victoria-3-core-scripting
description: Victoria 3의 공용 스크립트를 작성하거나 오류를 추적할 때 쓴다. Jomini scope, trigger, effect, variable, list와 common/scripted_effects, common/scripted_triggers, common/script_values, common/on_actions, common/static_modifiers의 정의와 호출을 바닐라와 대조한다.
---

# Victoria 3 공용 스크립트

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

여러 곳에서 쓰는 조건·효과·계산식, 실행 시점, 대상과 값의 수명을 다룬다. 저널 고유 필드는 `victoria-3-journal`, 이벤트 구조와 호출은 `victoria-3-event`, 표시 문안은 [현지화 스킬](../victoria-3-text-writing/SKILL.md)에 맡긴다.

## 호출하는 곳에서 시작하기

1. [기존 기능 재사용 규칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)과 [기본 문법](../victoria-3-modding/references/scripting-patterns.md#general-jomini-script)을 읽는다. 같은 호출부를 매달 실행해도 사용처는 한 곳이다. 한 번 쓰는 판정·효과는 그 자리에 둔다.
2. 모드에서 실행을 시작하는 키와 모든 호출부를 찾는다. 각 호출부의 시작 스코프, 안쪽에서 바뀐 대상, 읽고 쓰는 변수의 소유자를 짝지어 본다. 현재 상태로 계산할 수 없는 과거 선택처럼 보관할 이유가 있을 때만 변수를 더한다.
3. 아래 명령을 `mod/`에서 실행한다. `rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다. 찾는 키로 바꿀 때도 제목 앞의 `##`, `###`와 줄 끝을 맞춘다. 본문 속 다른 명령의 예문을 정의로 오인하기 쉽다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
rg -n -A 7 '^## (has_law|activate_law|any_scope_state|every_scope_state)$' documentation/triggers.log documentation/effects.log
rg -n -A 4 '^### (root|this|prev|from|scope|capital|owner)$' documentation/event_targets.log
rg -n -A 3 '^state_mortality_mult:' documentation/modifiers.log
rg -n -A 2 '^on_monthly_pulse_country(_turkey)?:' documentation/on_actions.log
rg -n -g '*.txt' '\b(rcw_ensure_law|state_has_decree_variant)\b' common events "$game/common" "$game/events"
```

- `mod/documentation/triggers.log`에서 `has_law`는 국가가 시행 중인 법을 판정한다. `mod/documentation/effects.log`에서 `activate_law`는 국가의 법을 바꾼다. `Supported Scopes`는 명령을 쓰는 곳이다. `Supported Targets`는 순회라면 안쪽 대상, `activate_law`라면 인수인 `law_type`이다. `Traits`와 `Value Type`도 확인한다.
- `mod/documentation/event_targets.log`의 `Input Scopes`와 `Output Scopes`를 점마다 잇는다. 국가의 `capital`은 주이고 그 주의 `owner`는 국가다. `Supported Scopes: none`만 보고 빈 대상에도 변수를 쓸 수 있다고 판단하지 않는다. [실제 오류와 대조 방법](references/diagnostics.md)을 참고한다.
- 정의를 새로 쓸 때는 [바닐라 발췌와 빈 틀](references/examples.md)에서 해당 폴더와 호출부를 함께 연다. 예시의 `my_`를 모드 고유 이름 `eafp_`로 바꾼다. `.txt`는 탭으로 들여쓰고 UTF-8 BOM과 CRLF로 저장한다.

## 스코프가 바뀌는 곳

`ROOT`는 현재 실행의 시작 대상, `THIS`는 지금 대상, `PREV`는 직전 스코프다. `game/common/scripted_effects/00_ai_decree_effects.txt`의 `ai_assemble_decree_state_maps`는 국가에서 시작한다. `ordered_scope_state` 안에서는 주를 본다. 그 안에서 `ROOT = { … }`로 국가에 돌아오면 `key = prev`가 가리키는 것은 방금 보던 주다. `if`의 중괄호 수로 이전 대상을 세지 않는다.

`event_targets.log`에는 `ROOT`, `THIS`, `PREV`에 대응하는 항목이 있지만 `FROM`에 해당하는 `from`은 없다. `triggers.log`의 `exists` 예문에는 `from.owner`가 나오지만 이 설치본의 일반 스코프로 확인하지 못했다. `game/common/scripted_effects/05_tsarpoints_scripted_effects.txt`의 `tsarpoints_replace_decree`에서 `from = $FROM$`은 매개변수를 받는 필드다. 발신국이 필요하면 호출부가 실제로 저장하거나 넘긴 이름을 찾는다.

- **대상을 보관할 때** `save_scope_as`로 저장한 대상은 끊기지 않은 이벤트 연쇄에서 `scope:` 뒤에 이름을 붙여 다시 읽는다. `game/common/scripted_effects/00_chris_scripted_effects.txt`의 `reapply_raiding_state_modifier`는 이웃 주에 `save_scope_as = raid_target`을 쓰고 `value = scope:raid_target`으로 읽는다.
- **잠깐 쓸 때** `save_temporary_scope_as`로 저장한 대상은 같은 효과 안에서만 쓴다. 트리거에서 저장했다면 그 판정 안에서만 쓴다. 같은 파일의 `generate_ottoman_side_list`는 `every_country`의 후보를 `potential_tur_ally`로, 안쪽 `any_in_global_list`의 대상을 `balkan_league_member`로 저장한다. 안쪽에서는 바깥 후보를 `scope:potential_tur_ally`로 찾는다.
- **대상이 없을 수 있을 때** `exists = c:TUR`로 존재 자체를 판정한다. 위 효과는 `c:TUR ?= { … }`로 해당 국가가 있을 때 안으로 들어가 `target = THIS`로 목록에 넣는다. `c:TUR ?= THIS`는 왼쪽 국가와 현재 대상을 비교한다. `?=`로 오른쪽 변수의 존재나 양변의 형식까지 보장할 수 없다. 오른쪽도 사라질 수 있으면 먼저 그 대상을 검사한다.

## 조건과 효과 나누기

`game/common/scripted_effects/05_russian_civil_war_scripted_effects.txt`의 `rcw_ensure_law`를 기준으로 읽는다. `if`의 `limit` 안에는 `NOT = { has_law = law_type:$LAW$ }`가 온다. 조건이 맞으면 `limit` 밖에서 `activate_law = law_type:$LAW$`를 실행한다. 호출부 `rcw_apply_camp_government`는 `LAW = law_council_republic`을 넘긴다. 이미 본문에 붙은 `law_type:`까지 넘기면 접두어가 겹친다.

| 판정 | 읽는 법과 바닐라 예 |
| --- | --- |
| `AND`, `OR`, `NOT` | 차례로 모두 참, 하나 이상 참, 안쪽 판정의 부정이다. `game/common/scripted_triggers/00_ip4_victoria_scripted_triggers.txt`의 `country_should_exclusively_focus_on_modernization`은 `OR`의 한 갈래를 농노제 조건과 `NOT`으로 묶은 `AND`로 쓴다. |
| `NOR` | 하나도 참이 없어야 한다. `game/common/scripted_triggers/00_victoria_scripted_triggers.txt`의 `ideology_jingoist_leader_valid_trigger`는 전원 주민과 군부를 모두 제외한다. |
| `NAND` | 전부 참일 때만 거짓이다. 같은 파일의 `ideology_despotic_utopian_valid_trigger`는 소시민이면서 소유국이 `mass_propaganda`를 연구한 조합을 거른다. |
| 비교 | `triggers.log`의 `age`는 인물에서 `<`, `<=`, `=`, `!=`, `>`, `>=`를 받는다. `game/common/scripted_triggers/05_russian_civil_war_triggers.txt`의 `rcw_leader_available`는 `is_historical = no`인 인물에 한해 `age <= 70`으로 70세까지 허용한다. `is_ai`처럼 `Traits: yes/no`인 판정은 `yes`나 `no`로 쓴다. |

효과는 `if`와 뒤따르는 `else_if` 중 `limit`을 처음 충족한 갈래를 실행한다. 어느 조건도 맞지 않을 때는 `else`를 실행한다. `game/common/scripted_effects/00_rlit_scripted_effects.txt`의 `rlit_update_prestige_tiers`는 180, 100, 50, 20 순서로 검사한다. 높은 점수도 낮은 문턱을 넘으므로 순서를 바꾸면 선택되는 등급이 달라진다. 조건 안에서 분기할 때는 `game/common/scripted_triggers/00_strike_triggers.txt`의 `strike_goal_complete_trigger`처럼 `trigger_if`, `trigger_else_if`, `trigger_else`를 쓴다.

`switch`는 `triggers.log`와 `effects.log`에 모두 있다. `trigger`에 비교할 항목을 놓고 값별 블록과 선택적인 `fallback`을 둔다. 안에는 그 자리에 맞는 트리거나 효과를 쓴다. `game/common/trigger_localization/00_trigger_localization.txt`의 `switch`는 표시 문구 정의다. 바닐라 `game/common/`과 `game/events/`의 `.txt`에서 실행 예는 확인하지 못했다. 실제 분기 형태는 `mod/common/scripted_effects/eafp_concessions_effects.txt`의 `eafp_concession_rebuild_owner_levels`에서 `trigger = scope:eafp_rebuild_remaining`과 숫자별 효과를 본다.

## 순회할 범위와 횟수 정하기

`any_state`와 `every_state`는 전 세계를 본다. 한 국가에 속한 주만 다룰 때는 국가에서 `any_scope_state`나 `every_scope_state`를 쓴다. 안쪽 스코프는 주다.

- `any_`는 안에 조건을 바로 쓴다. 기본은 한 대상이 충족하면 멈춘다. `game/common/scripted_triggers/00_scripted_triggers.txt`의 `spoils_of_war_complete_alb`는 발칸 전략 지역에서 조건에 맞는 주를 `count >= 4`로 센다. `count = all`은 전원 충족이다. `game/common/scripted_triggers/00_strike_triggers.txt`의 `strike_goal_complete_trigger`가 그 예다. `game/common/scripted_triggers/00_rlit_scripted_triggers.txt`의 `rlit_university_pm`은 `filter`로 대학만 고른 뒤 `percent > 0.5`로 해당 생산 방식을 쓰는 대학이 절반을 넘는지 본다.
- `every_`는 `limit`을 통과한 대상마다 실행한다. `game/common/scripted_effects/05_russian_civil_war_scripted_effects.txt`의 `rcw_mark_faction_connected`는 `while`의 `limit`에서 새로 연결할 주가 있는지 검사한다. `every_scope_state`에서 그 주들에 표식을 붙여 다음 반복에서는 이미 연결한 주를 제외한다. `effects.log`의 `while`에는 `count = 3`처럼 횟수를 정하는 형식도 있다. 기본 상한은 1,000회다.
- `random_`은 후보 중 하나를 뽑는다. `game/common/scripted_effects/00_victoria_on_actions_effects.txt`의 `on_monthly_pulse_country_create_petrograd_effect`는 `random_scope_state`의 `limit`으로 `state_region = s:STATE_INGRIA`를 지정한다. `game/common/scripted_effects/00_scripted_effects.txt`의 `rebind_prestige_good_company` 주석에 따르면 `random_company`에 후보가 없으면 `scope:relevant_company`가 비어 있다.
- `ordered_`는 `order_by`로 정렬한다. `ai_assemble_decree_state_maps`는 `min = 0`, `max = 5`로 상위 다섯 주까지 처리한다. `game/common/scripted_effects/05_russian_civil_war_scripted_effects.txt`의 `rcw_release_separatists`는 `order_by = state_population` 다음 `position = 0`으로 첫 주를 고른다. `check_range_bounds = no`는 후보가 범위보다 적을 때 오류 기록을 억제한다. 빈 목록에 대상이 생기지는 않는다.

## 값과 목록의 수명 정하기

[변수와 목록의 저장·조회·정리 예](references/state.md)는 여러 대상에 걸쳐 값을 쓰거나 기간, 빈 목록, 재실행을 다룰 때 읽는다.

- 대상에 남길 값은 `set_variable`로 저장하고 같은 대상의 `has_variable`을 확인한 뒤 `var:`로 읽는다. `game/common/scripted_triggers/00_ip5_daniel_triggers.txt`의 `ai_russia_is_intransigent_on_poland`는 이 순서로 `var:ai_russia_poland_threshold_var >= 60`을 검사한다. 없어진 변수와 숫자 0을 구분한다.
- 이번 계산의 순번은 `ai_assemble_decree_state_maps`의 `local_var:ai_decree_map_rank`처럼 지역 변수로 둔다. 여러 국가가 같은 값을 볼 때는 `game/common/on_actions/00_on_actions_yearly.txt`의 `ryukyu_rivalry_coin_toss`처럼 전역 변수 하나에 기간을 둔다.
- `game/common/script_values/script_values.md`의 `Execution order`처럼 위에서 아래로 계산한다. `add = 5`, `multiply = 4`, `max = 10`, `add = 5`의 결과는 15다. `max`는 상한, `min`은 하한, `value`는 그 자리에서 값을 다시 정한다. `game/common/script_values/politics_values.txt`의 `electoral_confidence_band`는 국가의 `electoral_confidence`에 10을 곱한 뒤 `floor = yes`로 내린다. 상수는 `bolstering_base_value = 10`처럼 쓴다. 수식은 평가할 때마다 다시 계산한다.

## 정적 보정치와 툴팁 연결하기

`game/common/static_modifiers/02_event_modifiers.txt`의 `plague_modifier`는 `icon` 다음 `state_mortality_mult = 0.5`를 둔다. `mod/documentation/modifiers.log`의 `Mask: state`는 효과가 닿는 범주를 뜻한다. 보정치를 붙일 수 있는 대상은 `mod/documentation/effects.log`의 `add_modifier` 아래 `Supported Scopes`에서 확인한다.

`game/common/modifier_type_definitions/modifier_types.md`에 따르면 가장 길게 일치하는 접두어가 효과의 전달 범주를 정한다. `game/events/japan_events/ep2_tenpo_events.txt`의 `tenpo_events.7.a`는 국가에 `modifier_takashima_school`을 붙인다. 이 보정치에 포함된 `state_conscription_rate_mult`는 그 나라의 모든 주에 전달된다. 정의는 `game/common/static_modifiers/00_ep2_02_modifiers.txt`에서 확인한다.

`game/common/scripted_modifiers/scripted_modifiers.md`의 `is_accepted_culture_and_religion`은 조건에 따라 `factor = 0.20`을 주는 예다. `remove_modifier`와 `has_modifier`가 찾는 정의는 `common/static_modifiers`에 있다.

`game/common/scripted_effects/00_spanish_flu_effects.txt`의 `add_plague_modifier_effect`는 주에서 기존 보정치를 지우고 다시 붙인다. `add_modifier` 안의 `name = plague_modifier`는 정의 이름, `months = 6`은 기간, `multiplier = 2`는 강도다. 2단계에서도 기간은 6개월이다. [다른 기간과 생략 사례](references/examples.md#정적-보정치)를 참고한다.

- 트리거의 `custom_tooltip`은 `text`로 안쪽 조건의 설명을 바꾼다. `strike_goal_complete_trigger`에서는 `je_is_not_on_strike_tt`를 보여 주면서 `state_has_strike_modifier_trigger = no`를 판정한다. 자동 조건 문구의 인칭과 부정형은 `game/common/trigger_localization/trigger_localization.md`의 `Structure`를 본다.
- 효과의 `custom_tooltip`은 문구만 지정하거나 `text` 아래에서 실제 효과를 실행할 수 있다. `game/common/scripted_effects/00_rlit_scripted_effects.txt`의 `rlit_censorship_down_major`는 `text` 아래에서 `change_variable`을 실행한다. `hidden_effect`는 실행하면서 설명을 감춘다. `add_plague_modifier_effect`의 기존 보정치 제거가 그 예다.
- `show_as_tooltip`은 표시만 한다. `game/common/scripted_effects/00_victoria_ep2_scripted_effects.txt`의 `transition_off_of_monarchy_law_effects`는 `deactivate_law`를 그 안에, 실제로 실행할 `activate_law`를 밖에 둔다.

## 실행 시점과 중복 정의 확인하기

`game/common/on_actions/_on_actions.md`의 `MODDING INFO`에 따르면 같은 `on_action`을 여러 파일에서 열 수 있다. 기존 항목의 `on_actions` 목록에 새 이름을 더하고 그 자식에 `trigger`와 `effect`를 둔다. 같은 이름에 `trigger` 두 개나 `effect` 두 개를 선언하면 충돌한다. `mod/common/on_actions/eafp_dai_succession_on_actions.txt`의 `on_monthly_pulse_country`와 `eafp_dai_succession_calendar`를 본다.

`mod/documentation/on_actions.log`에서 `on_monthly_pulse`는 루트가 없고 `on_monthly_pulse_country`는 국가다. 후자의 자식 `on_monthly_pulse_country_turkey`는 `From Code: No`, `Expected Scope: none`으로 나온다. 부모의 호출과 `game/common/on_actions/ip5_on_actions.txt` 첫 주석을 보면 국가를 물려받는다. 같은 `on_action`의 `effect`와 `events`는 별도 연쇄다. 효과가 먼저 끝난다는 보장이 없고 여기서 저장한 스코프나 지역 변수도 동시 호출된 이벤트에 넘어가지 않는다.

매일·매주 평가하는 위치에서 전 세계를 순회하거나 국가마다 같은 전체 순회를 반복하면 검사 횟수가 늘어난다. 먼저 실행 주기와 후보를 줄인다. `game/common/on_actions/00_code_on_actions.txt`의 `on_monthly_pulse`는 `je_grunderzeit`의 시작 조건을 판정하기 전에 DLC와 국가 목록을 검사한다. 이어 `game/common/scripted_effects/00_victoria_on_actions_effects.txt`의 `on_monthly_pulse_grunderzeit_effect`가 독일 연방 목록 안에서만 `percent >= 0.75`를 판정한다.

기존 정의를 바꿀 때는 [같은 경로, 같은 키와 INJECT·REPLACE·REPLACE_OR_CREATE 사례](references/diagnostics.md#같은-이름을-다시-쓸-때)를 읽는다. `on_actions`의 추가 방식을 다른 종류의 정의에 그대로 적용하지 않는다.

## 끝내기 전

1. 처음의 검색을 바꾼 키로 다시 실행한다. 호출부마다 인수 이름이 맞고 의도한 정의만 남아야 한다. 부모 목록에 같은 자식을 두 번 연결하지 않았는지도 본다.
2. [오류 기록 검색](references/diagnostics.md)으로 해당 키와 호출 경로에서 새 오류가 없는지 확인한다. `victoria-3-runtime-qa`로 조건의 참·거짓, 대상 없음, 만료 전후를 각각 재현한다. 대상과 횟수, 수치, 툴팁이 의도에 맞아야 한다. 실행하지 못했다면 원문 대조와 실행 확인을 구분해 남긴다.
