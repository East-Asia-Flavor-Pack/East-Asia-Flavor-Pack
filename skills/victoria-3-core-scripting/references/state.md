# 변수와 목록의 수명

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 저장소 뿌리다.

먼저 값을 누가 쓰고 언제 읽는지 적는다. 같은 국가에서 다음 달에 다시 읽는 수치, 이번 순회의 순번, 여러 국가가 공유할 사건 기록은 저장하는 곳이 다르다.

## 변수의 소유자와 정리 시점

아래 표의 효과는 `mod/documentation/effects.log`, 존재 판정은 `mod/documentation/triggers.log`, 읽을 때 쓰는 접두어는 `mod/documentation/event_targets.log`의 제목으로 찾는다. `set_local_variable`과 `set_global_variable` 항목에도 본문 예문은 `set_variable`로 적혀 있다. 실제로 쓸 이름은 제목과 아래 바닐라 호출을 맞춰 본다.

| 소유자 | 저장과 수치 변경 | 확인과 읽기 | 제거 |
| --- | --- | --- | --- |
| 현재 대상 | `set_variable`, `change_variable` | `has_variable`, `var:` | `remove_variable` |
| 현재 실행 안에서 공유 | `set_local_variable`, `change_local_variable` | `has_local_variable`, `local_var:` | `remove_local_variable` |
| 전역 | `set_global_variable`, `change_global_variable` | `has_global_variable`, `global_var:` | `remove_global_variable` |

- **일반 변수**는 대상에 남는다. `game/common/scripted_effects/05_russia_scripted_effects.txt`의 `congress_poland_ai_refresh_russia_stance_effect`가 `ai_russia_poland_threshold_var`에 수치를 넣는다. `game/common/scripted_triggers/00_ip5_daniel_triggers.txt`의 `ai_russia_is_intransigent_on_poland`가 존재와 수치를 검사한다. 앞 파일의 `congress_poland_je_cleanup_effect`는 `c:RUS ?= { … }` 안에서 지운다. 다른 국가에서 같은 이름을 읽어도 러시아에 저장한 값은 얻지 못한다.
- **지역 변수**는 같은 계산에서 스코프를 바꿔 가며 쓸 수 있다. `game/common/scripted_effects/00_ai_decree_effects.txt`의 `ai_assemble_decree_state_maps`는 `ai_decree_map_rank`를 0에서 시작한다. 주를 정렬한 뒤 `ROOT`에서 `local_var:ai_decree_map_rank`를 읽고 1을 더한다. 다음 정렬 전에는 다시 0으로 만든다. `game/common/on_actions/_on_actions.md`의 `effect` 설명처럼 별도 연쇄로 넘어갈 값은 지역 변수에 의존하지 않는다.
- **전역 변수**는 국가별로 구분되지 않는다. `game/common/on_actions/00_code_on_actions.txt`의 `on_monthly_pulse`는 `exists = global_var:krakatoa_temperature_drop`과 회복률의 존재를 검사한 뒤 `change_global_variable`로 회복률을 뺀다. `game/common/scripted_effects/00_chris_scripted_effects.txt`의 `reapply_raiding_state_modifier`는 `mon_raid_state`에 주를 저장하고 `end_raiding_cleanup`에서 지운다. 여러 국가가 서로 다른 값을 보존해야 한다면 한 전역 이름에 번갈아 쓰지 않는다.

## 값과 기간

`effects.log`의 `set_variable`에 따르면 `set_variable = my_flag`는 `set_variable = { name = my_flag value = yes }`와 같다. `has_variable`은 변수가 설정됐는지를 본다. 저장한 값이 참인지를 묻는 조건과 구별한다. 수치는 `name`과 `value`로 초기화한 뒤 바꾼다. `change_variable`에는 `name` 다음에 `add`, `subtract`, `multiply`, `divide`, `modulo`, `min`, `max` 중 필요한 연산을 둔다. `game/common/scripted_effects/00_spanish_flu_effects.txt`의 `randomize_plague_level_effect`는 `plague_level`을 1로 두고 `add`로 조정한다.

| 바닐라 파일과 키 | 무엇을 얼마 동안 남기는가 |
| --- | --- |
| `game/common/on_actions/00_code_on_actions.txt`의 `on_country_released_as_company_subject` | `scope:target`에서 `set_variable = { name = newly_released_country days = 90 }` |
| 같은 파일의 `on_election_campaign_end` | `c:BRZ ?= this`를 확인하고 `brz_election_done`에 `months = 3` |
| `game/common/scripted_effects/00_chris_scripted_effects.txt`의 `balkan_war_give_tech` | `root`에서 `balkan_got_tech_cooldown`에 `years = 5` |
| `game/common/on_actions/00_on_actions_yearly.txt`의 `ryukyu_rivalry_coin_toss` | 중국과 일본이 공유하는 `ryukyu_rivalry_training_incident`가 없을 때 `set_global_variable`로 `years = 5` |

기간이 지나면 처음부터 값이 없었던 경우와 함께 처리할지 정한다. 만료 뒤에도 수치 비교를 계속하면 조회 실패가 날 수 있다. 기간이 없는 값은 종료·취소 후 재진입할 때 이전 값이 남아도 되는지 확인한다.

## 목록을 만드는 방식과 읽는 방식 맞추기

`every_in_list`의 `list`와 `variable`은 서로 다른 저장 방식을 가리킨다. 목록 소유자와 순회 중인 항목도 구별한다.

1. **지금 모은 대상**은 `add_to_temporary_list`로 넣는다. `game/common/scripted_effects/05_russian_civil_war_scripted_effects.txt`의 `rcw_reserve_black_heartland`는 주를 모아 `list_size`로 수를 검사한 뒤 `every_in_list`에서 `list = rcw_black_heartland_states`로 읽는다. `game/common/script_values/russian_civil_war_values.txt`의 `rcw_min_faction_states`는 2다.
2. **대상에 보관하는 목록**에는 `add_to_variable_list` 안에서 `name`과 `target`을 준다. `game/common/scripted_effects/00_victoria_ep2_scripted_effects.txt`의 `iwakura_mission_save_learning`은 `ROOT`에서 `target = prev`로 직전의 법을 넣는다. `iwakura_calculate_world_politics_progressiveness`는 `every_in_list`의 `variable = iwakura_mission_law_learnings`로 순회한다. 안쪽 `ROOT`에서 `prev.type.progressiveness`를 더하고 항목 수도 센다.
3. **중복과 정리**는 `game/common/scripted_effects/00_victoria_ip3_scripted_effects.txt`의 `danubian_federation_integrate_culture`를 본다. `is_target_in_variable_list`로 중복을 거르며 `remove_list_variable`의 `name`과 `target`으로 다른 목록에서 해당 문화만 뺀다. 전체를 비우는 효과는 `clear_variable_list`다.
4. **공유하는 목록**은 `game/common/scripted_effects/00_chris_scripted_effects.txt`의 `generate_ottoman_side_list`처럼 `clear_global_variable_list`로 비우고 `add_to_global_variable_list`로 채운다. `any_in_global_list`에서 `variable = balkan_league_side_list`로 다른 명단도 검사한다. 지역 목록은 로그에 `add_to_local_variable_list`, `any_in_local_list`, `every_in_local_list`, `clear_local_variable_list`가 있다. 바닐라 실행 예는 확인하지 못했다. 사용할 때는 같은 실행 안에서 넣은 대상만 다시 읽히는지 시험한다.

`effects.log`의 `add_to_variable_list`는 항목 기간으로 `days`, `weeks`, `months`, `years`를 열거한다. 이 목록을 일반 변수나 보정치의 허용 단위로 확대하지 않는다.

`effects.log`에서 `add_to_list`는 끊기지 않은 이벤트 연쇄에서, `add_to_temporary_list`는 같은 효과 안에서 쓴다. 두 항목의 `NOTE`에 따르면 임시 목록에 `add_to_list`로 넣으면 목록 전체가 이벤트 연쇄에 남는다. 반대로 기존 연쇄의 목록에 `add_to_temporary_list`로 넣어도 그 목록의 수명은 짧아지지 않는다. 두 종류에 다른 이름을 쓴다.

`triggers.log`의 `add_to_temporary_list`는 그 판정 안에서만 유효하다. 문서는 `any_` 안에서 전부 수집하려면 `count = all`을 쓰고 조건을 모두 검사한 마지막 자리에 수집 명령을 두라고 설명한다. 한 건을 찾고 멈추는 기본 동작을 피하기 위해서다.

## 빈 목록과 분모 확인하기

`has_variable_list`는 목록이 설정됐는지를 검사한다. 필터를 통과한 항목이 있는지는 `game/common/amendments/00_amendments_content_04.txt`의 `amendment_reinstated_fueros`처럼 `any_in_list`에 `variable`과 대상 조건을 넣어 확인한다. `game/common/scripted_effects/00_victoria_on_actions_effects.txt`의 `on_monthly_pulse_grunderzeit_effect`는 `every_in_global_list`로 국가를 센다. `global_var:grunderzeit_german_countries != 0`을 확인한 뒤 그 수로 나눈다. 선택 뒤 저장한 스코프를 읽는다면 비어 있던 경우에 이전 결과를 잘못 쓰지 않는지도 시험한다.

`triggers.log`의 `list_size` 예문은 `value >= Y`, `variable_list_size` 예문은 `target >= Y`를 쓴다. 후자의 바닐라 실행 예는 확인하지 못했다. 필요한 것이 존재 여부라면 위의 `any_in_list` 예를 먼저 따른다.
