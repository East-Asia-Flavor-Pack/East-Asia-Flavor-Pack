---
name: victoria-3-event
description: Victoria 3 동아시아 플레이버 팩의 events/*.txt 이벤트 스크립트를 만들거나 수정하고 발동 경로와 선택지를 점검할 때 쓰는 victoria-3-event 스킬. country_event, state_event, namespace, first_valid, event_image, option, trigger_event, on_actions, random_events를 다룬다.
---

# Victoria 3 이벤트 스크립트

`game/`은 설치된 바닐라 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

발동 시점과 대상, 그림, 선택지, 전후 효과를 고칠 때 쓴다. 문안은 [이벤트 문안](../victoria-3-event-text/SKILL.md)과 [기존 문안 지침](../victoria-3-text-writing/SKILL.md), 저널 자체는 [저널](../victoria-3-journal/SKILL.md), 공용 효과와 `on_actions` 정의는 [공통 스크립트](../victoria-3-core-scripting/SKILL.md)를 따른다.

## 먼저 호출부와 정의를 짝짓는다

1. `mod/common/journal_entries/eafp_kor_manchuria_management.txt`의 `je_eafp_manchurian_policy`는 `immediate`에서 `eafp_manchuria.1`, 완료 `outcome`의 `effect`에서 `eafp_manchuria.2`를 부른다. 두 정의는 `mod/events/eafp_kor_events/eafp_kor_manchuria_events.txt`에 있다.
2. 바닐라에서 **호출 시점과 대상이 같은** 사례를 고른다. 결단은 아래 `korea.1`, 반복 추첨은 `game/events/soi_events/00_ep1_korea_events.txt`의 `gg_korea.4`, 주에서 시작하는 사건은 `game/events/gold_rush.txt`의 `goldrush.1`을 본다. 호출 목록의 규칙은 `game/common/on_actions/_on_actions.md`의 `STRUCTURE`에서 확인한다.
3. [기존 체계 재사용 원칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)에 따라 기존 호출부를 고친다. 한 곳에서 쓰는 조건과 효과는 그 자리에 둔다.

### 파일과 번호

- 나라나 주제에 따라 `game/events/korea_events.txt`처럼 바로 놓거나 `game/events/japan_events/ep2_meiji_restoration.txt`처럼 하위 폴더에 묶는다. 바닐라 348개 중 221개가 `_events.txt`로 끝난다. `mod/events/`에서는 이웃 파일을 따라 이름을 짓고 UTF-8 BOM, CRLF, 탭 들여쓰기로 저장한다.
- 파일 위쪽에 `namespace = korea`처럼 선언하고 `korea.1 = {`처럼 이름과 숫자를 점으로 잇는다. 파일명과 이름이 달라도 된다. `game/events/gold_rush.txt`는 `namespace = goldrush`다. `game/events/rlit_cluster1_golden_age.txt`의 `rlit.001`처럼 앞에 0이 있는 기존 표기도 보존한다.
- 같은 이름을 쓰는 다른 파일까지 검색해 빈 번호를 고른다. `mod/events/eafp_kor_events/eafp_kor_mainline.txt`는 앞머리 주석에서 번호대를 나눈다. 새 모드 고유 이름은 `eafp_`로 시작한다. `mod/events/000_eafp_japan_overrides.txt`의 `ep2_meiji.1`처럼 원본을 덮어쓰는 작업은 기존 ID와 참조를 유지한다.

## 국가 이벤트 한 편

`game/common/decisions/korea_decisions.txt`의 `KOR_declare_korean_empire`가 `when_taken`에서 `trigger_event = { id = korea.1 popup = yes }`를 실행한다. 아래 `trigger` 안에는 주석만 있다. 결단의 노출 조건은 `is_shown`, 실행 조건은 `possible`에서 확인한다.

```txt
# 출처: game/events/korea_events.txt
namespace = korea

korea.1 = {
	type = country_event
	placement = root
	title = korea.1.t
	desc = korea.1.d
	flavor = korea.1.f

	duration = 3

	event_image = {
		video = "ep1_donghak_rebellion"
	}

	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"

	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		# triggered by decision
	}

	cooldown = { days = normal_modifier_time }

	immediate = {
		ruler = {
			save_scope_as = korea_emperor_scope
			set_temporary_event_immortality = { DURATION = 3 }
		}
		ig:ig_landowners ?= {
			save_scope_as = yangban_scope
		}
	}

	option = {
		name = korea.1.a
		default_option = yes
		set_variable = KOR_korean_empire_declared
		custom_tooltip = yangban_dissolution_tt
		custom_tooltip = KOR_korean_empire_tooltip
		add_modifier = {
			name = modifier_korean_empire
			days = long_modifier_time
		}
		hidden_effect = {
			ig:ig_landowners ?= {
				set_interest_group_name = ig_landowners
			}
		}
	}

	after = {
		revoke_temporary_event_immortality = { CHARACTER = scope:korea_emperor_scope }
	}
}
```

바닐라를 덮어쓸 때는 원본의 `dlc` 유무와 값을 유지한다. 배치는 [필드별 집계](references/fields.md)를 본다.

### 빈 틀

`my_event`를 모드 이름으로 바꾼다. 다른 파일에서 쓰던 이름도 새 파일에서는 첫 정의 앞에 `namespace`를 선언한다. 같은 파일에 이미 선언한 이름만 다시 적지 않는다.

새 모드 이벤트는 `dlc = dlc_eafp`를 맨 앞에 둔다. `gui_window`로 인물 창을 쓰면 `event_image`를 뺀다. 쓰지 않는 블록은 지운다.

```txt
# 견본
namespace = my_event

my_event.1 = {
	dlc = dlc_eafp
	type = country_event
	placement = root
	title = my_event.1.t
	desc = my_event.1.d
	flavor = my_event.1.f

	duration = 3

	event_image = {
		video = "ep1_donghak_rebellion"
	}

	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"

	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		# 발동 조건
	}

	immediate = {
		# 선택 전에 할 일
	}

	option = {
		name = my_event.1.a
		default_option = yes
		# 이 선택의 효과
	}

	after = {
		# 선택 뒤 공통으로 정리할 일
	}
}
```

## 대상과 표시를 정한다

**`type`은 호출할 때의 스코프에 맞춘다.** `country_event`는 국가, `state_event`는 주를 기준으로 작성한다. `goldrush.1`은 주에서 `has_building`을 검사하고 `owner` 안에서 국가 변수를 읽는다. `game/events/corn_laws_events.txt`의 `corn_laws.4`는 국가 이벤트지만 `placement = scope:bread_buying_state`로 표시할 주를 지정한다. `trigger`의 `any_scope_state`와 `immediate`의 `random_scope_state`가 같은 조건을 써서 그 주를 저장한다. 효과의 스코프는 `placement`와 따로 확인한다.

**인물 대상 이벤트와 인물 초상을 구분한다.** `type = character_event`는 바닐라 0건, 모드 5건이다. [모드의 인물 호출과 원본 덮어쓰기](references/fields.md#모드와-대조할-때)를 참고한다. `game/events/character_events.txt`의 `character_events.2`와 `character_events.3`은 모두 `country_event`다. `.2`는 `gui_window = event_window_1char_tabloid`와 `left_icon = scope:university_benefactor`를 쓴다. `.3`은 `gui_window = event_window_2char`에 `left_icon = scope:duel_participant_1`과 `right_icon = scope:duel_participant_2`를 둔다. `game/gui/eventwindow.gui`에서 두 창 모두 `blockoverride "event_content"`로 그림을 초상으로 대체한다. 바닐라 `gui_window` 189건처럼 `event_image`를 뺀다. 초상이 비면 `immediate`의 인물 선발 조건을 대조한다.

### 조건에 따라 설명을 바꿀 때

`ryukyu_rivalry.7`의 `first_valid`는 위에서부터 조건이 맞는 설명을 고른다. 류큐이면 `triggered_desc`의 `.d_ryukyu`, 그 밖에는 마지막 `desc`를 쓴다. 이벤트 발동 조건은 이벤트 바로 아래에 따로 둔다.

```txt
# 출처: game/events/japan_events/ryukyu_rivalry_events.txt
	title = ryukyu_rivalry.7.t
	desc = {
		first_valid = {
			triggered_desc = {
				trigger = { c:RYU = this }
				desc = ryukyu_rivalry.7.d_ryukyu
			}
			desc = ryukyu_rivalry.7.d
		}
	}
	flavor = ryukyu_rivalry.7.f
```

`game/events/soi_events/00_ep1_korea_events.txt`의 `gg_korea.4`는 `immediate`에서 저장한 `scope:petition_state`에 따라 `title`을 `gg_korea.4.ta`와 `gg_korea.4.tb`로 나눈다. 새 키는 위 틀처럼 ID에 `.t`, `.d`, `.f`, `.a`를 붙인다. `eafp_kor_mainline.1`처럼 이미 `.mt`, `.md`, `.mf`, `.oa`로 연결된 키는 유지한다.

### 그림·소리·아이콘을 고르는 순서

1. 비슷한 이벤트에서 `event_image`의 `video` 값을 찾는다. `korea.1`의 `ep1_donghak_rebellion`은 `game/gfx/media_aliases/media_aliases.txt`의 키다. 그 정의의 `video` 경로로 `game/dlc/dlc010_ep1/gfx/event_pictures/ep1_donghak_rebellion.bk2`를 확인한다. 기본 폴더에 없으면 DLC 폴더와 `fallback`도 살핀다. 이 키의 대체 영상은 `votp_barricade`이고 그 다음은 기본 게임의 `europenorthamerica_springtime_of_nations`다.
2. 생성 알림음은 `on_created_soundeffect`로 적고 `game/sound/GUIDs.txt`에서 `event:/SFX/UI/Alerts/event_appear`를 검색한다. 영상 별칭의 `audio`와 `character_events.3`의 `on_opened_soundeffect`는 별도 항목이다. `icon`은 `game/gfx/interface/icons/event_icons/`에서 실제 파일을 골라 `gfx/`부터 적는다.
3. 정지 그림은 **모드 사례**를 본다. 바닐라 `event_image` 안의 `texture`는 0건이다. `mod/events/eafp_dai_events/eafp_dai_opening_events.txt`의 `dai_opening.1`은 `event_image = { texture = "gfx/event_pictures/vietnam.dds" }`로 `mod/gfx/event_pictures/vietnam.dds`를 가리킨다. `game/gui/eventwindow.gui`의 `event_content`에서 `Event.HasTexture`와 `Event.HasVideo`를 각각 확인할 수 있다.

### DLC 표시와 조건

`game/events/soi_events/00_ep1_korea_events.txt`의 `korea_monarchy.1`은 `dlc = dlc010`을 적고 `trigger`에서 `has_dlc_feature = ep1_content`를 검사한다. `game/gui/eventwindow.gui`는 `Event.GetDLCName`과 `Event.GetDLCIcon`을 표시한다. 호스트의 기능 보유 여부는 `mod/documentation/triggers.log`의 `has_dlc_feature`로 확인한다. `dlc`만 보고 발동 조건을 추정하지 않는다.

`eafp_manchuria.1`의 `dlc` 값은 `mod/dlc/dlc_eafp/dlc_eafp.dlc`의 `localizable_name = dlc_eafp`와 같다. 특정 선택지만 기능을 요구하면 `game/events/india_events/mughal_events.txt`의 `mughal.6.c`처럼 그 `option`의 `trigger`에서 `has_dlc_feature = lobbies`와 대상의 존재를 함께 검사한다.

## 조건과 효과를 나눈다

- `game/events/acceptance_events.txt`의 `acceptance_events.1`은 이벤트 `trigger`에서 적합한 후계자를 찾고 `immediate`에서 `romeo`로 저장한다. `cancellation_trigger`는 `scope:romeo`가 사망했을 때 취소할 조건이다. `after`에서 임시 불사를 해제한다. 선택별 효과를 `immediate`에 넣으면 선택 전에 적용된다. 공통 정리를 한 `option`에만 두면 다른 선택에서 빠진다.
- `option`마다 `name`으로 키를 연결한다. `korea_monarchy.1.a`에는 `default_option = yes`와 `ai_chance`의 `base = 10`이 있다. `korea_monarchy.1.b`는 `trigger`에서 `medical_degrees` 연구를 요구하고 AI 가중치는 `base = 25`다. `acceptance_events.1.b`에서 `ai_chance` 안의 `modifier`는 AI 가중치를 조정한다. 바깥의 선택지 `trigger`는 선택 가능 조건이다.
- `game/common/defines/00_defines.txt`의 `NEvents`에는 `DEFAULT_MONTHS_VALID = -1`(무기한), `DEFAULT_GUI_WINDOW_TYPE = "event_window"`가 있다. `duration = 3`은 기한을 3개월로 정한다. `game/localization/english/interfaces_l_english.yml`의 `DEFAULT_EVENT_OPTION`은 기한이 지나면 기본 선택지가 자동 선택된다고 설명한다. `highlighted_option = yes`를 쓰면 `game/gui/eventwindow.gui`의 `EventOption.IsHighlightedOption`에 따라 강조 버튼이 보인다.
- `ryukyu_rivalry.7`은 `.a`와 `.b` 모두 기본이지만 류큐 여부에 따라 하나만 유효하다. 기한이 있으면 각 분기에서 유효한 기본 선택지 하나를 남긴다. 생략 사례는 [선택지 집계](references/fields.md#선택지-바로-아래)를 본다.
- `game/events/communism.txt`의 `communism.13`은 `type`, `hidden = yes`, `immediate`만 두고 창 없이 처리한다. `korea.1`의 `hidden_effect`는 안쪽 효과의 툴팁을 숨긴다. `show_as_tooltip`은 표시만 하고 효과를 실행하지 않는다. 두 효과의 설명은 `mod/documentation/effects.log`에서 확인한다.

## 어느 곳에서 부를지 고른다

### 저널이 진행 중이거나 끝날 때

`game/common/journal_entries/03_korea.txt`의 `je_donghak_movement`는 `immediate`에서 `trigger_event = { id = gg_korea.1 popup = yes }`로 시작한다. 진행 중에는 `on_monthly_pulse`의 `random_events`에 `100 = 0`과 `10 = gg_korea.4`를 둔다. 실패 `outcome`의 `effect`에서 `gg_korea.2`를 부른다. 같은 파일의 `je_gyojo_shinwon`은 완료 때 `gg_korea.5`, 시간 만료 때 `gg_korea.6`을 부른다. 이 네 직접 호출은 모두 `popup = yes`를 쓴다. 결말에서 확정한 사건을 월간 추첨에 다시 넣지 않는다.

`game/common/journal_entries/journal_entries.md`의 `immediate` 설명에 따르면 저널이 시작할 때 저장한 스코프는 저널이 부르는 이벤트에서 쓸 수 있다. 반면 `game/common/on_actions/_on_actions.md`의 `effect`는 같은 `on_action`의 이벤트와 별도로 실행된다. 그곳에 저장한 스코프가 목록의 이벤트로 넘어간다고 가정하면 참조가 빌 수 있다.

### 코드에서 부르는 펄스나 특정 행동에 연결할 때

`game/common/on_actions/00_code_on_actions.txt`에서 자원 발견 시 `on_resource_discovered`가 해당 주에서 `goldrush.1`을 부른다. 반년마다 `on_half_yearly_pulse_country`는 아래 묶음을 부른다. `mod/documentation/on_actions.log`의 `Expected Scope`에서 각각 `state`와 `country`를 확인한다.

```txt
# 출처: game/common/on_actions/00_on_actions_half_yearly.txt
korea_half_yearly_events = {
	events = {
		korea_monarchy.4
	}
	random_events = {
		chance_to_happen = 50
		50 = 0
		20 = korea_monarchy.1 # Hwan Yi's Death
		10 = korea_monarchy.2 # Gojong
		100 = korea_monarchy.3 # Myeongseong
	}
}
```

- `events`는 조건이 맞는 항목을 각각 실행한다. `mod/events/soi_events/00_ep1_korea_events.txt`에서는 위 네 이벤트의 `trigger`가 모두 `always = no`다.
- `random_events`는 최대 하나를 뽑는다. `chance_to_happen = 50`은 추첨을 평가할 확률 50%다. `50 = 0`이 뽑히면 이벤트가 뜨지 않는다. 왼쪽의 50, 20, 10, 100은 가중치다. `_on_actions.md`에 따르면 이벤트의 `weight_multiplier` 기본값은 1이다.
- 목록의 `delay`는 그 뒤 항목에 적용하고 새 `delay`가 앞 값을 대체한다. 위 국가 펄스에는 `korea_half_yearly_events` 앞에 `delay = { days = 14 }`가 있다. `_on_actions.md`의 `events` 설명은 지연 이벤트가 호출 시점과 지연이 끝날 때 모두 유효해야 한다고 명시한다.
- `_on_actions.md`의 `on yearly_pulse`에는 공백이 있다. `00_code_on_actions.txt`의 실제 키는 `on_yearly_pulse`다.

### 효과에서 바로 부르거나 예약할 때

`trigger_event`는 **현재 스코프**에 이벤트를 부른다. 발동 즉시 창을 열려면 `popup = yes`를 넣는다. 알림으로 두거나 `hidden = yes`이면 뺀다. `game/common/defines/00_defines.txt`의 `NUM_DAYS_TO_AUTO_OPEN_EVENT = 30`은 만료 30일 전 자동 열기를 뜻한다. 실제 화면 차이는 실행으로 확인하지 못했다.

`mod/documentation/effects.log`에 따라 `id`와 함께 `days`, `weeks`, `months`, `years` 중 하나에 정수를 준다. 모드에는 `years = { 3 5 }` 같은 [범위 지연 82건](references/fields.md#호출과-지연)도 있다. `03_korea.txt`의 `je_korean_rebellion`은 일본에 `trigger_event = { id = gg_korea.8 days = 7 popup = yes}`로 7일 뒤 사건을 예약한다.

`game/events/japan_events/ep2_meiji_restoration.txt`의 `ep2_meiji_pulse.11`은 `immediate`에서 일본을 `japan_scope`로 저장하고 선택지 `.a`에서 호출한다.

```txt
# 출처: game/events/japan_events/ep2_meiji_restoration.txt
	option = {
		name = ep2_meiji_pulse.11.a
		default_option = yes
		scope:japan_scope ?= {
			trigger_event = { id = ep2_meiji_pulse.2 days = 60 }
		}
	}
```

이 스코프 밖에서는 수신국이 바뀔 수 있다. `mod/events/000_eafp_japan_overrides.txt`의 같은 선택지는 이 호출을 주석 처리하고 `eafp_japan.4006`을 조건부로 예약한다.

### 한 번만 일어나야 할 때

1. 같은 대상에 한 번이면 바닐라 `korea_monarchy.4`처럼 `fire_only_once = yes`를 둔다. `game/events/gold_rush.txt`의 `goldrush.5` 주석은 이 제한이 해당 주에 적용된다고 밝힌다. 소유국에는 별도로 기간이 붙은 `goldrush_dream_fired`를 둔다. `cooldown`은 재발까지의 대기 기간이다.
2. 재실행을 막을 곳이 결단이면 `KOR_declare_korean_empire`처럼 `is_shown`에서 `korean_empire_taken`이 없는지 검사하고 `when_taken`에서 호출 직후 설정한다. `korea.1.a`가 설정하는 `KOR_korean_empire_declared`와 시점이 다르다.
3. 기존 상태만으로 이전 발동 여부를 알 수 없다면 `game/events/corn_laws_events.txt`의 `corn_laws.2`를 본다. 국가 `trigger`에서 `NOT = { has_variable = corn_law_opponent_event }`를 검사하고 `immediate`에서 같은 국가에 `set_variable = corn_law_opponent_event`를 실행한다.

## 마치기 전 확인

모드 뿌리에서 `$id`를 바꿔 실행한다. `rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다. 새 ID의 정의는 모드 1건, 바닐라 0건이어야 한다. 주석과 문안 키를 제외하고 실제 호출과 수신 스코프를 확인한다. 조건부 키와 다른 ID에서 빌린 키도 언어별로 대조한다.

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Victoria 3\game'
$id = 'eafp_manchuria.1'
$key = [regex]::Escape($id)
rg -n -g '*.txt' "^\s*$key\s*=\s*\{" events "$game\events"
rg -n -g '*.txt' "\b$key\b" common events "$game\common" "$game\events"
rg -n -F -g '*.yml' "$id." localization
```

발동하지 않으면 호출 조건과 `trigger`를 따로 본다. 알림만 뜨면 `popup` 유무에 따라 창이 열리는 시점을 비교한다. 결정 전에 대상이 사라지면 `cancellation_trigger`와 저장한 스코프를 점검한다. [실행 검증 지침](../victoria-3-runtime-qa/SKILL.md)과 [로그 확인 절차](../victoria-3-modding/references/validation.md#runtime-logs)를 따른다. 지정한 대상과 시점, 분기별 표시, 만료 시 선택, 선택 후 효과와 재발 여부가 설계와 맞고 관련 신규 오류가 없으면 통과다. 실행하지 않았다면 정적 검사 결과와 나눠 기록한다.
