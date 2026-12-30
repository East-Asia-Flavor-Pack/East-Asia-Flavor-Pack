---
name: victoria-3-journal
description: Victoria 3 저널 항목과 그룹을 만들거나 고치고 활성 조건, 결말, 펄스, 버튼, 진행 막대가 작동하지 않는 원인을 찾을 때 쓴다. Journal entry 스크립트의 common/journal_entries, common/journal_entry_groups, common/scripted_buttons, common/scripted_progress_bars와 add_journal_entry 호출을 다룬다.
---

# Victoria 3 저널 스크립트

`game/`은 Victoria 3 1.15.3 설치본의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

저널을 **누가 어떤 경로로 열고 언제 닫는지** 호출부와 정의에서 함께 확인한다.

- 문안과 현지화 키는 `victoria-3-journal-text`, 저널 안 위젯은 `victoria-3-je-widget`, 이벤트 본문과 호출 연결은 `victoria-3-event`에 맡긴다.
- 공용 스코프·트리거·효과는 `victoria-3-core-scripting`, 기존 체계 재사용과 새 변수 판단은 [모딩 기본 규칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)을 따른다.
- 이 모드의 후속 지시가 [기존 문안 지침](../victoria-3-text-writing/SKILL.md)보다 우선한다. `reason`에는 완료·실패 조건과 효과를, 버튼 설명에는 조건·비용·수치·기간·결과를 넣지 않는다.

## 1. 원본과 호출부 찾기

| 먼저 열 파일 | 확인할 키와 용도 |
| --- | --- |
| `game/common/journal_entries/journal_entries.md` | `possible`, `can_deactivate`의 기본값과 `immediate`, `outcome`의 실행 조건 |
| `game/common/journal_entry_groups/00_journal_entries.txt` | `je_group_qing`, `je_group_global_international_situations`의 `context`와 `themed` |
| `game/common/scripted_buttons/scripted_buttons.md` | `cost`, `autocomplete`, `possible`, `effect` |
| `game/common/scripted_progress_bars/scripted_progress_bars.md` | `progress_condition`, `monthly_progress`, 표시 범위와 갱신 순서 |
| `game/common/journal_entries/03_korea.txt`와 `mod/common/journal_entries/eafp_03_korea.txt` | `je_donghak_movement`와 `REPLACE:je_donghak_movement`를 대조해 실제로 적용할 조건 찾기 |

모드 뿌리에서 아래 키를 바꿔 `type` 호출, `je:` 참조, `REPLACE:` 교체를 찾는다. 검색 결과에서 주석을 제외하고 읽는다.
`rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
rg -n -w 'je_donghak_movement' "$game/common" "$game/events" common events -g '*.txt'
rg -n -w 'je_korean_kings_health|eafp_scripted_button_health_walk|eafp_progress_bar_kings_health' common events -g '*.txt'
```

필드를 추가할 때 [사용 횟수와 선언 순서](references/fields.md)를 대조한다.

## 2. 파일과 그룹 정하기

`game/common/journal_entries/`의 스크립트 183개는 모두 `03_korea.txt`처럼 두 자리 숫자와 밑줄로 시작한다. 저널 키 449개 중 445개가 `je_`로 시작한다. 새 정의는 단계마다 탭 하나를 쓰고 UTF-8 BOM과 CRLF로 저장한다.

`mod/common/journal_entries/`의 같은 주제 파일부터 고친다. 교체할 때는 원래 키를 보존하고 모드 고유 키에는 `eafp_`를 넣는다. `mod/common/journal_entries/eafp_mongolia_steppe_empire.txt`의 `je_eafp_mgl_empire_hexi`와 `mod/common/journal_entry_groups/eafp_journal_entries.txt`의 `je_group_eafp_mgl_steppe_empire`가 한 쌍이다.

- **한 나라의 과제**에는 `context = country`인 기존 그룹을 고른다. 청은 `je_group_qing`, 일본 유신은 `je_group_meiji_restoration`, 일반 내정·외교는 `je_group_internal_affairs`·`je_group_foreign_affairs`가 있다. 저널의 `root`는 보유국이다.
- **공유 저널**은 `context = none`인 `je_group_global_international_situations` 등을 쓴다. 공통 판정에는 보유국 `root`가 없다. 그룹의 `context`는 저널별로 바꿀 수 있다. `game/common/journal_entries/00_player_objectives_great_game.txt`의 `je_great_game_control`이 그룹의 `country`를 `none`으로 덮는다.
- 새 그룹이 필요하면 `context`와 `illustration`을 정한다. `themed = yes`면 목록에서 삽화와 함께 묶는다. 기본값 `no`면 개별 항목으로 보인다. 상세 패널에는 두 경우 모두 그룹 삽화가 나온다.
- 첫머리는 `icon group activation_description` 167개, `icon group dlc activation_description` 147개다. `icon`을 생략하면 `game/common/defines/00_interfaces.txt`의 `JOURNAL_ENTRY_ICON_DEFAULT`를 쓴다. 기능 제한은 `has_dlc_feature`로 검사한다.
- 모드 신규 저널 107개는 모두 패널에 모드 배지를 표시하려고 `dlc = dlc_eafp`를 쓴다. `REPLACE:` 저널은 바닐라의 `dlc` 유무와 값을 유지한다(커밋 `72cea38e`).
- 문서에 없는 `activation_description`을 저널 449개가 모두 쓴다. 369개는 `always = yes`만 넣었다. `game/gui/custom_tooltip.gui`의 `JournalEntryType.GetActivationDesc(GetPlayer.Self)`가 활성 설명을 표시한다. 국가별 로비 표시 조건인 `is_shown_in_lobby`와 자동 활성 조건은 따로 확인한다.

## 3. 저널을 여는 세 경로

`game/common/defines/00_defines.txt`의 기본 갱신 간격은 일 단위다. `JOURNAL_ENTRY_UPDATE_INACTIVE = 14`, `JOURNAL_ENTRY_UPDATE_ACTIVE = 4`이므로 조건 충족 당일에 바로 열리거나 끝나지 않을 수 있다.

| 언제 쓰나 | 무엇이 작동하나 | 대조할 곳 |
| --- | --- | --- |
| 후보 표시 후 자동 활성 | `is_shown_when_inactive`는 비활성 상태의 표시 조건으로 기본값은 거짓이다. `possible`은 활성 조건으로 기본값은 참이다. 둘 다 참일 때 활성화한다. | 앞서 본 `je_donghak_movement`는 평등주의와 인권을 서로 다른 단계에서 검사한다. |
| 선택지나 효과가 시점·대상을 정할 때 | 국가에서 `add_journal_entry = { type = je_opium_wars target = scope:opium_wars_target_country }`를 실행한다. 위 두 조건은 건너뛴다. 필요한 제한은 호출부에서 검사한다. | `game/events/opium_wars_events.txt`의 `opium_wars.2.a`와 `game/common/journal_entries/00_opium_wars.txt`의 `je_opium_wars` |
| 새 게임부터 진행 중인 저널 | 역사 파일이 추가 효과를 호출한다. `immediate`가 읽을 값은 호출 전에 준비한다. | `game/common/history/countries/`의 `chi - china.txt`는 `COUNTRIES` 안 `c:CHI ?=`에서 `china_warlord_explosion`을 설정한 뒤 `je_warlord_china`를 준다. `game/common/history/global/00_global.txt`의 `GLOBAL`은 `add_contextless_journal_entry = je_uneasy_raj`를 쓴다. |

`mod/documentation/effects.log`의 `add_journal_entry`는 설명과 달리 지원 스코프를 `none`으로 표시한다. 국가 호출은 실제 역사·이벤트를 따른다. 공유 저널의 직접 추가에는 `add_contextless_journal_entry`를 쓴다. `mod/common/scripted_effects/eafp_boshin_war_effects.txt`의 `eafp_boshin_start`는 양측을 기록한 뒤 공유 저널을 한 번 연다.

비활성 국가 저널에서는 두 자동 활성 조건에 앞서 `disable_evaluation`을 검사한다. 참이면 효과 없이 해당 국가의 항목을 영구 제거한다. `has_inactive_journal_entry`도 거짓이 되며 이후 `add_journal_entry`로 다시 줄 수 있다. 비활성으로 돌아온 항목도 대상이다. 바닐라 사용례는 0건이다. 나중에 태그를 바꾸거나 국가를 형성해 자격을 얻을 수 있다면 이 필터를 쓰지 않는다.

### 활성 직후와 재활성

`immediate`는 자동으로 활성화될 때와 역사·이벤트에서 `add_journal_entry`로 추가할 때 실행한다. 비활성 표시만으로는 실행하지 않는다. `game/common/journal_entries/00_warlord_china.txt`의 `je_warlord_china`는 여기서 군주제 법을 `monarchy_scope`로 저장한다.

- `scope:journal_entry`는 저널 객체다. `scope:target`은 호출자가 선택적으로 넘긴 대상이다. 자동 경로까지 열어 두었다면 대상이 없을 때의 분기도 둔다. `mod/documentation/event_targets.log`의 `je`는 국가에서 저널로, `owner`는 저널에서 보유국으로 이어진다.
- `immediate`의 `save_scope_as`로 잡은 대상은 이 저널에서 부른 이벤트와 저널 문안이 참조할 수 있다. `game/common/journal_entries/05_prestige_goods.txt`의 `je_prestige_goods_clothes`는 `relevant_company`를 저장하고 결말과 월간 펄스에서 다시 읽는다. 사라질 수 있는 대상은 `exists`로 확인한다.
- `can_deactivate = yes`면 `possible`이 다시 거짓일 때 비활성으로 돌아갈 수 있다. 생략하거나 `no`면 이 이유로 복귀하지 않는다. 재활성 때 진행도 초기화나 보상이 반복되는지 본다.

### 공유 저널

공유 저널도 자동으로 열 수 있다. `game/common/journal_entries/01_ryukyu_rivalry.txt`의 `je_ryukyu_rivalry`는 `is_shown_when_inactive`에서 `ep2_content`를, `possible`에서 일본의 법과 류큐·청의 존재를 검사한다.

`should_be_involved`는 활성 시 관여국을, `should_show_when_not_involved`는 비관여국의 열람과 비활성 시 표시 대상을 정한다. 둘 다 개별 국가가 `root`다. 초기 관여국에는 `immediate_all_involved`, 나중에 들어온 나라에는 `on_become_involved_after_activation`, 이탈국에는 `on_no_longer_involved`를 쓴다. 관여국별 결말 효과는 `outcome` 안의 `effect_all_involved`에 넣는다. `game/common/journal_entries/99_test_global_je.txt`의 `je_global_test`는 저널에서 `add_involved_country`·`remove_involved_country`로 관여국을 바꾼다.

## 4. 결말을 서로 겹치지 않게 쓰기

1.15.3에서는 예전 종료 블록 대신 `outcome`을 쓴다. 필드 요약은 [모딩 참고표](../victoria-3-modding/references/scripting-patterns.md#journal-entries)에 있다. `game/common/journal_entries/00_opium_wars.txt`의 `je_opium_wars`에서 아래 네 가지를 한꺼번에 볼 수 있다.

| 예전 조건과 효과 | 지금 쓰는 판정과 처리 |
| --- | --- |
| `complete`, `on_complete` | 일반 `outcome`의 `trigger`와 `effect`. 표준 완료 머리말은 `je_standard_completion_header`·`je_standard_on_completion_header`다. |
| `fail`, `on_fail` | 별도 `outcome`의 `trigger`와 `effect`. 표준 실패 머리말은 `je_standard_failure_header`·`je_standard_on_failure_header`다. |
| `invalid`, `on_invalid` | 조용히 무효화하려면 `flags = { hidden invalid_outcome }`과 `trigger`를 둔다. 정리는 같은 결말의 `effect`에 쓴다. 무효 결말은 최대 하나다. |
| `timeout`, `on_timeout` | 저널 직속 `timeout`에 일수를 둔다. `flags = { timeout }`인 결말 하나를 두고 `trigger` 없이 `effect`를 쓴다. 일수가 0이거나 빠지면 만료하지 않는다. 만료를 성공으로 처리할 수도 있다. 표준 머리말은 `JOURNAL_ENTRY_TIMEOUT`·`JOURNAL_ENTRY_ON_TIMEOUT`, 결말 설명은 `JOURNAL_ENTRY_TIMEOUT_CONCLUSION_DESC`다. |

모든 결말에 `conclusion_desc`를 둔다. 숨기지 않은 결말에는 `header`와 `effect_header`도 필요하다. `color`는 선택 사항이다. 무효화 여부는 `flags`로 구별한다. `mod/common/journal_entries/eafp_boshin_war.txt`의 `JOURNAL_ENTRY_INVALIDATION_HEADER`는 화면에 보이는 일반 결말의 머리말이다.

**검사 순서**에 관해 `journal_entries.md`는 만료 외 결말의 `trigger`가 참이면 그 `effect`를 실행한다고 설명한다. 선언 순서는 화면 표시 순서다. 여러 조건이 동시에 참이거나 만료일에 다른 결말도 성립할 때의 우선순위는 확인하지 못했다.

완료를 우선하려면 `mod/common/journal_entries/eafp_00_warlord_china.txt`의 `REPLACE:je_warlord_china`처럼 실패 쪽 `hidden_trigger`에서 `NOT`으로 완료 조건을 제외한다. 완료 조건을 바꾸면 이 제외식도 고친다. 효과가 미리보기에서만 보이면 `event_outcome_effect_desc` 또는 `event_outcome_activated_effect_desc`에만 넣지 않았는지 본다. 두 블록의 효과는 설명용이다.

## 5. 펄스와 화면 연결

- `on_weekly_pulse`·`on_monthly_pulse`·`on_yearly_pulse`는 각각 주·월·년 첫날에 실행하는 `on_action`이다. 직접 바꿀 값은 `effect`에 넣는다. `game/common/journal_entries/00_acw_entries.txt`에서 `je_acw_countdown`은 월간 `effect`와 `random_events`, 연간 `random_events`를 쓴다. `je_acw_war`는 월간 `events`를 쓴다.
- `modifiers_while_active`의 보정치는 활성 중 보유국 또는 전체 관여국에 적용된다. `game/common/journal_entries/00_communism.txt`의 `je_state_and_revolution`은 `scaling_modifiers_while_active`의 `value`로 막대 값을 읽는다. 저널을 갱신할 때마다 이 배율을 다시 계산한다.
- `status_desc` 안의 `first_valid`에 우선할 `triggered_desc`부터 놓고 각각 `desc`와 `trigger`를 둔다. 같은 파일의 `je_communism_2`는 끝에 조건 없는 `desc`를 둔다. `status_desc` 자체가 없으면 저널 키 뒤에 `_status`를 붙인 문안을 찾는다. 공유 저널의 상태는 `root`가 없고 `reason`은 열람국이 기준이다.
- 바닐라에서 `should_be_pinned_by_default = yes`처럼 단일 필드로 쓴 예는 없다. 국가 저널과 공유 저널 비관여국에는 `should_be_pinned_by_default_uninvolved_or_context`, 관여국에는 `should_be_pinned_by_default_involved`를 쓴다. 둘 다 기본값은 `no`다. 문서는 관여국용 키 이름을 빠뜨렸다. `game/common/journal_entries/03_korea.txt`의 `je_korean_rebellion`에서 두 이름을 대조한다. 목표 추적기는 `weight`가 가장 높은 활성 저널을 보여 준다. 그룹 강조 표시 `highlight`의 기본값은 `no`다.
- 지도에서는 `root`가 주다. `map_color`는 바탕, `map_color_second`는 빗금, `map_tooltip`은 실행 효과 없이 이유를 표시한다. `mod/docs/journal_map_modes.md`와 `mod/common/journal_entries/eafp_00_warlord_china.txt`의 `map_color`·`map_tooltip`을 대조한다. 분할된 주나 조약항에서는 소유국과 저널 보유국을 구별한다.

### 버튼과 막대

저널에 `scripted_button = caudillo_decree_button`과 `scripted_progress_bar = je_caudillo_progress_bar`처럼 **정의 키**를 직접 적는다. 여러 개면 필드를 반복한다. 위의 `je_state_and_revolution`은 두 개씩 붙인다.

버튼은 `visible`로 노출하고 `possible`로 실행을 허용한다. `cost`는 표시용이다. 지불 가능 여부를 검사하고 `effect`에서 차감한다. 막대의 `weekly_progress`·`monthly_progress`·`yearly_progress`는 같은 주기의 저널 펄스보다 먼저 계산한다. 끝값이 결말 조건이라면 저널 스코프의 `scripted_bar_progress`도 검사한다. [버튼·막대 작성 순서와 발췌](references/examples.md)에서 자동 실행, 재사용, 증감과 기본 목표 막대의 차이를 확인한다.

## 6. 국가가 바뀌거나 사라질 때

`transferable`은 혁명이나 종속국 방출로 플레이 국가를 바꿀 때 저널이 따라갈지 정한다. 국가 변수까지 자동으로 옮겨 주지는 않는다. `can_revolution_inherit`는 승리한 혁명 정부의 상속 여부다. `transferable = yes`면 혁명 상속은 막힌다. `game/common/journal_entries/02_caudillo.txt`의 `je_caudillo`처럼 둘 다 `yes`여도 같다. 두 기본값은 확인하지 못했다. 생략한 경우와 직접 지정한 경우를 비교한다.

`exists`는 객체의 존재를, `is_country_alive`는 국가의 생존을 본다. 태그 변경 뒤에도 같은 당사자를 추적하려면 저장한 국가를 쓴다. [미국 내전과 보신전쟁의 판정](references/examples.md#국가-소멸과-태그-변경)을 대조한다. 보유국 소멸 시 결말 효과가 실행되는지는 확인하지 못했다. 다른 나라와 전역에 남는 상태도 점검한다.

## 7. 빈 틀과 완료 전 확인표

[첫 번째 발췌](references/examples.md)의 국가 저널에서 개별 내용을 비웠다. 직접 추가용이다. `my_journal_entry`는 `je_eafp_`로 시작하는 키로, `my_button`은 실제 버튼 키로, `always = no`는 완료 조건으로 바꾼다. 버튼이 없으면 그 줄을 뺀다.

```txt
# 견본
my_journal_entry = {
	icon = "gfx/interface/icons/event_icons/event_scales.dds"

	group = je_group_historical_content
	dlc = dlc_eafp

	activation_description = {
		always = yes
	}

	scripted_button = my_button

	immediate = {
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		color = "gold_positive"
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			always = no
		}
		effect = {
		}
	}

	weight = 6000

	should_be_pinned_by_default_uninvolved_or_context = yes
}
```

앞의 검색을 실제 키로 다시 실행한다. `mod/documentation/triggers.log`의 `has_journal_entry`는 활성, `has_inactive_journal_entry`는 비활성, `is_involved_in_journal_entry`는 관여 여부를 본다. 실행 검증은 `victoria-3-runtime-qa`로 넘기고 시험하지 않은 항목은 구분해 보고한다.

- [ ] 정의·교체·참조를 맞췄다. 연결된 버튼·막대·그룹에 누락이나 의도하지 않은 중복이 없다.
- [ ] 자동 경로의 미표시·표시만·활성을 구분했다. 직접 추가의 모든 호출과 대상 유무, 새 게임의 국가·전역 역사 경로를 확인했다. 의도한 순간에만 초기화가 일어난다.
- [ ] 비활성 복귀·재활성·영구 제거와 재추가를 구분했다. 공유 저널은 초기 관여·뒤늦은 참가·이탈·비관여 화면을 따로 확인했다.
- [ ] 각 버튼의 노출·실행·비용·재사용과 막대의 상하한을 확인했다. 주·월·년 경계에서 막대와 펄스가 같은 변화를 두 번 적용하지 않는다.
- [ ] 완료·실패·숨은 무효·만료·추가 결말을 각각 확인했다. 결말이 없는 상시 저널은 유지 조건을 확인했다. 각 경로에서 후속 사건과 정리가 의도한 횟수만 일어난다.
- [ ] 충돌 가능성이 있으면 같은 상태에서 두 조건을 동시에 만족시키고 선언 순서만 바꿔 비교한다. 만료 전날과 당일에도 검사한다. 기대한 결말 하나만 적용된다.
- [ ] 대상·보유국·관여국의 소멸, 태그 변경, 혁명 승리, 플레이 국가 변경 뒤에도 잘못된 나라에 보상·보정치·변수가 남지 않는다. `error.log`에 관련 키나 스코프 오류가 새로 생기지 않는다.
