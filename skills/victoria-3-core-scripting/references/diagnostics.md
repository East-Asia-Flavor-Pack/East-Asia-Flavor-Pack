# 중복 정의와 오류 기록 대조

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 저장소 뿌리다.

## 같은 이름을 다시 쓸 때

두 파일의 상대 경로가 같은지, 경로는 다르고 키만 같은지 확인한다. 아래 명령은 `mod/`에서 실행한다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
$path = 'common/on_actions/00_code_on_actions.txt'
Test-Path -LiteralPath (Join-Path $game $path)
Test-Path -LiteralPath $path
rg -n -g '*.txt' '^((TRY_)?(INJECT|REPLACE)(_OR_CREATE)?:)?(on_monthly_pulse_country|country_is_valid_qing_treaty_partner|god_worshippers|com_is_active|state_buy_orders_groceries_add)\s*=' common "$game/common"
```

- `mod/docs/vanilla_1.15.2_compat.md`의 A1은 **상대 경로가 같아서** 모드 파일이 바닐라 파일 전체를 덮은 사례다. 해당 파일에서 유지할 다른 정의와 업데이트로 바뀐 부분도 대조한다. `mod/common/on_actions/00_code_on_actions_definition.txt`와 `game/common/on_actions/00_code_on_actions.txt`는 이름이 다르다.
- **같은 이름의 on_action**은 `game/common/on_actions/_on_actions.md`의 `MODDING INFO`를 적용한다. 기존 부모의 `on_actions` 목록에 자식을 더할 수 있다. 이미 있는 `effect`나 `trigger`를 같은 키에 한 벌 더 적으면 충돌한다. 기존 효과 자체를 바꾸는 작업이라면 현재 그 효과를 정의한 곳을 찾는다. [자식 등록 예](examples.md#on_action의-부모와-자식)와 구분한다.
- **정의 전체를 바꾸는 모드 예**로 `mod/common/scripted_triggers/eafp_russo_chinese_triggers.txt`의 `REPLACE:country_is_valid_qing_treaty_partner`가 있다. `game/common/scripted_triggers/00_ip5_victoria_scripted_triggers.txt`의 동일 키와 비교하면 문화 조건 등은 다시 쓰고 `var:china_warlord_explosion <= 3`을 `var:china_warlord_explosion_sum <= 0.75`로 바꿨다.
- **일부 필드만 지정하는 모드 예**는 `mod/common/static_modifiers/eafp_chi_modifiers.txt`의 `INJECT:god_worshippers`다. `game/common/static_modifiers/02_event_modifiers.txt`의 해당 키에는 `icon`과 `state_radicals_from_political_movements_mult`가 있다. 모드 쪽은 다른 필드 세 개만 쓴다. `mod/docs/vanilla_1.15.2_compat.md`의 `INJECT:ai_strategy_default` 사례에서는 같은 이름의 필드가 통째로 바뀌어 안쪽의 기존 수치가 사라졌다. 중첩 블록을 수정할 때는 유지할 하위 값도 대조한다.
- **`REPLACE_OR_CREATE:`**도 검색한다. `mod/common/`의 `.txt`에는 이 접두어가 붙은 정의가 14개 있다. `mod/common/scripted_triggers/00_eafp_clothes_compat_triggers.txt`의 `REPLACE_OR_CREATE:com_is_active`가 한 예다.

설치된 바닐라 `game/common/`과 `game/events/`의 `.txt`에서 위 세 접두어를 붙인 정의는 찾지 못했다. `game/../binaries/victoria3.exe`에서 `TRY_INJECT:`, `TRY_REPLACE:`, `INJECT_OR_CREATE:`는 이름만 확인했다. 실제 동작은 확인하지 못했다. 위 호환성 기록은 1.15.2 때의 관찰이다. 1.15.3에서 데이터 종류별 접두어 지원 범위와 접두어 없이 다른 파일에 같은 키를 쓴 경우의 일반적인 우선순위는 확인하지 못했다.

그 차이가 작업 결과를 바꾼다면 격리한 시험 모드에서 같은 종류의 키 하나로 확인한다. 원본에만 있는 값, 두 정의가 달리 적은 값, 추가한 값을 각각 구별한다. 접두어 없음, `INJECT:`, `REPLACE:`, `REPLACE_OR_CREATE:`를 따로 시험한다. 새 게임에서 세 값 가운데 실제로 남은 것과 `error.log`, `database_conflicts.log`의 기록을 함께 본다. 충돌 로그가 비었다는 사실만으로 병합 결과를 확정하지 않는다.

## 실제 로그에서 원인 좁히기

지금 실행한 게임의 로그 폴더가 다르면 `$logs`를 바꾼다. 첫 검색에는 수정한 파일의 상대 경로를 넣는다. `Script location` 앞의 오류와 뒤에 이어지는 호출부를 함께 본다. 두 번째 검색은 파일명을 모를 때 로그별로 처음 다섯 건을 훑는다. 전체 확인 때는 `-m 5`를 뺀다.

```powershell
$logs = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Victoria 3\logs'
rg -n -B 2 -A 1 -F 'Script location: common/on_actions/korea_code_on_actions.txt' "$logs/error.log" "$logs/game.log"
rg -n -m 5 -A 3 'Unknown (trigger|modifier) type|Wrong scope for|Invalid (left|right) side|different types|Failed to fetch variable|unset scope|is used but is never set' "$logs/error.log" "$logs/game.log"
```

아래 기록은 2026-12-30에 확인했다. 게임을 다시 켜면 로그 파일의 번호가 바뀔 수 있어 각 파일의 최종 수정일도 적었다.

다음은 `game/../engine-lab/late1870/campaign/logs/error.log`(2026-12-21)에 실제로 남은 문구다. 같은 폴더의 `code_revisions.log`에 `game_branch: release/1.15.3`이 찍혀 있다.

| 로그 일부 | 대조할 곳 |
| --- | --- |
| `has_journal_entry trigger [ Wrong scope for trigger: character, expected country ]` | `game/common/scripted_triggers/00_ai_triggers.txt`의 `ai_wants_radicals`가 인물에서 평가됐다. 기록에 이어지는 호출부 중 하나는 `game/events/india_events/jail.txt`의 `jail.1.a` 안 `ai_chance`다. `mod/documentation/triggers.log`의 `has_journal_entry`는 국가를 요구한다. 어느 국가를 검사하려는지 호출부에서 확인한다. |
| `add_loyalists_in_state effect [ Wrong scope for effect: none, expected state ]` | `game/events/movement_events.txt`의 `movement_events.6`에서 `scope:relevant_state`가 비어 있었다. `random_scope_state`에 편입 여부와 칙령 조건을 통과한 주가 있었는지, 사용 시점에도 그 주가 존재하는지 확인한다. |
| `Failed to fetch variable for 'springtime_timer_var' due to no variables in scope`, `Event target link 'var' returned an unset scope`, `Invalid left side during comparison 'var'` | `game/events/peoples_springtime.txt`의 `peoples_springtime.8`에서 `var:springtime_timer_var >= 12`를 읽을 때 이어진 오류다. 앞에는 `This scope doesn't support variables. Scope: empty`도 나온다. 소유자 자체가 비었는지부터 본 뒤 그 대상에서 초기화와 만료를 확인한다. |
| `Left side and right side during comparison were of different types (left was 'law', right was 'law_type')` | `game/common/scripted_triggers/00_ai_triggers.txt`의 `ai_has_reasons_to_not_oppose_law`가 `imposed_law ?= scope:law.type`으로 비교했다. `mod/documentation/event_targets.log`의 `imposed_law` 출력은 `law`이고 법의 `type`은 `law_type`이다. 같은 파일의 `ai_has_enact_weight_modifier_journal_entries`에는 두 법을 직접 비교하는 `scope:law = imposed_law`가 있다. |

사용자 문서의 `Paradox Interactive/Victoria 3` 아래에서도 다음 문구를 확인했다.

- `crashes/victoria3_01261117_224605/logs/error.log`(2026-12-17)의 `Unknown trigger type: is_ruler`는 트리거 이름을 인식하지 못한 기록이다. 이 문구만으로 효과를 잘못 넣었다고 판단할 수 없다. 이름을 두 문서 로그의 제목과 공용 정의에서 찾는다. `activate_law`처럼 효과로만 등록된 키가 `limit` 안에 있다면 판정은 `has_law`로 쓰고 변경은 효과 자리로 옮긴다.
- 같은 충돌 기록에는 `Unknown modifier type: state_buy_orders_groceries_add. It is either invalid, or a potential dynamic modifier type definition missing from the database.`가 남았다. 이 키는 `mod/documentation/modifiers.log`에 `Mask: state`로 나오지만 `game/common/modifier_type_definitions/`의 `.txt`에는 정의가 없다. 이름이 맞으면 모드의 유형 정의도 검색한다. 양쪽에 정의가 없으면 해당 유형을 모드에 추가한다. 커밋 `631e3c9d6`은 `mod/common/modifier_type_definitions/eafp_modifier_types.txt`에 `REPLACE_OR_CREATE:state_buy_orders_groceries_add`를 추가했다.
- `logs/error.log`(2026-12-30)에서 `Variable 'WCR_westernized_nation' is used but is never set.` 뒤에는 호출되지 않는 공용 트리거나 효과의 설정은 집계하지 않는다는 설명이 붙는다. 저장 코드가 검색돼도 실제로 그곳을 호출하는지 본다.
- `logs/game.4.log`(2026-12-29)에서 `Invalid right side during comparison 'var'`는 `mod/common/on_actions/korea_code_on_actions.txt`의 `korea_on_civil_war_won`을 가리킨다. 현재 식은 `ruler ?= var:eafp_kor_victory_pending`이다. 오른쪽 변수에 대상이 남아 있는지 별도로 검사한다.

## 로그가 조용해도 구별할 경우

잘못 고른 부등호, 빈 목록, 기간 만료에만 해당하는 고유 오류 문구는 위 로그에서 확인하지 못했다. 다음 세 경우는 결과를 직접 비교한다.

1. `game/common/scripted_triggers/05_russian_civil_war_triggers.txt`의 `rcw_leader_available`에서 `is_historical = no`인 인물로 시험한다. 다른 조건을 충족시킨 뒤 69세, 70세, 71세에서 `age <= 70`이 각각 참, 참, 거짓인지 본다. `game/common/trigger_localization/trigger_localization.md`의 비교표에 `> =`로 띄어 쓴 곳이 있다. 실제 `mod/documentation/triggers.log`의 `age`에는 `>=`로 붙어 있다.
2. 후보가 없을 때, 하나일 때, 전체가 필터에서 탈락할 때를 나눠 본다. 빈 경우에는 대상 전용 효과나 0으로 나누는 계산이 실행되지 않아야 한다.
3. 기간 변수를 설정하기 전, 유효할 때, 만료 뒤, 다시 설정한 뒤에 각각 존재 여부와 실행 횟수를 본다. 이전 회차의 표식 때문에 다시 실행할 수 없거나 같은 보상이 두 번 나가는지 확인한다.
