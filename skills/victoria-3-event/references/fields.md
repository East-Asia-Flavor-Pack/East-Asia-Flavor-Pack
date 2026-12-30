# 바닐라 이벤트 필드 집계와 순서

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 모드 저장소 뿌리다. [이벤트 작성 절차로 돌아가기](../SKILL.md)

`game/events/` 아래 하위 폴더까지 `.txt` 348개를 읽었다. 따옴표 안의 문자열을 구별하고 `#` 주석을 제외했다. 중괄호 깊이로 파일 최상위의 `이름.번호` 정의와 그 안의 필드를 나눴다. `game/events/test_events.txt`의 `test.120`, `game/events/debug_events.txt`의 `debug.1`처럼 주석 밖에 있는 시험용 정의도 포함했다. `game/events/misc_regional_events.txt`에는 `namespace`만 있다.

**347개 파일에 이벤트 2,407개**가 있고 ID 문자열은 모두 다르다. `namespace`는 348개 파일에 총 392번 선언되며 서로 다른 이름은 380개다. 316개 파일은 하나씩 선언한다. `game/events/balkans_events/03_ip3_austria_events.txt`는 `austria_events`와 `kaiserforum`을 함께 선언한다.

여러 파일에서 공유하는 이름은 바닐라 7개, 모드 3개다. 바닐라 2,407건과 모드 707건 모두 해당 파일에서 이름을 먼저 선언했다. `game/events/rlit_cluster1_golden_age.txt`는 `rlit.001` 앞에, `game/events/rlit_cluster2_crossroads.txt`는 `rlit.016` 앞에 각각 `namespace = rlit`를 둔다.

## 이벤트 바로 아래

횟수는 해당 위치에 적힌 필드 수다. 빈 블록도 센다. 이벤트 수는 한 정의에서 같은 필드를 여러 번 써도 한 번만 센다. 선택지나 그림 안의 동명 필드는 아래에서 별도로 센다.

| 필드 | 횟수 | 이벤트 수 | 원본을 읽을 때 볼 것 |
| --- | ---: | ---: | --- |
| `type` | 2,396 | 2,396 | `country_event` 2,382건, `state_event` 14건, `type = character_event` 0건 |
| `placement` | 2,179 | 2,179 | `root` 959건, `ROOT` 591건, `scope:`로 시작하는 값 614건 |
| `title` | 2,349 | 2,349 | 블록 29건 |
| `desc` | 2,349 | 2,349 | 블록 145건 |
| `flavor` | 2,349 | 2,349 | 블록 56건 |
| `duration` | 2,352 | 2,352 | 3이 2,328건, 1이 16건, 4가 5건, 2가 2건, 9가 1건 |
| `dlc` | 838 | 795 | 단일 값 798건, 목록 40건 |
| `event_image` | 2,267 | 2,161 | 18개 이벤트가 그림 블록을 여럿 둔다 |
| `on_created_soundeffect` | 2,285 | 2,285 | 모두 `event:/SFX/UI/Alerts/event_appear` |
| `on_opened_soundeffect` | 171 | 171 | `game/events/character_events.txt`의 `character_events.3` 참조 |
| `icon` | 2,326 | 2,326 | `gfx/interface/icons/event_icons/event_newspaper.dds`를 명시한 것이 433건 |
| `gui_window` | 189 | 189 | `event_window_1char_tabloid` 168건, `event_window_2char` 7건. 189개 모두 `event_image`를 생략한다 |
| `left_icon` | 193 | 193 | `minor_left_icon` 5건은 별도 |
| `right_icon` | 9 | 9 | `minor_right_icon` 2건은 별도 |
| `category` | 358 | 358 | `enactment` 281건, `revolution` 77건 |
| `hidden` | 59 | 59 | 모두 `yes`이고 `immediate`가 있으며 `option`은 없다 |
| `fire_only_once` | 355 | 355 | 전부 `yes` |
| `cooldown` | 1,222 | 1,222 | `game/events/gold_rush.txt`의 `goldrush.1` 참조 |
| `trigger` | 2,172 | 2,172 | `korea.1`처럼 주석만 있거나 비어 있는 블록 612건 |
| `immediate` | 2,308 | 2,308 | 주석만 있거나 비어 있는 블록 161건 |
| `cancellation_trigger` | 1,122 | 1,120 | `game/events/agitators_events/coup_events.txt`의 `coup_pulse_events.8`에는 두 곳 |
| `option` | 5,179 | 2,348 | 1개인 이벤트 408건, 2개 1,267건, 3개 534건 |
| `after` | 921 | 921 | 선택지와 함께 있는 이벤트 918건 |
| `weight_multiplier` | 0 | 0 | `game/common/on_actions/_on_actions.md`의 `random_events` 설명에 기본값 1이 나온다 |

숨은 이벤트 59개 중 `title`·`desc`·`flavor`를 갖춘 것은 3개, `event_image`가 있는 것도 3개다. 둘을 함께 쓴 것은 `game/events/spanish_flu_events.txt`의 `plague.3` 하나다.

`type`을 생략한 11건 중 8건은 `game/events/debug_events.txt`의 `debug.19`부터 `debug.26`까지다. 나머지는 `game/events/tech_events/production_tech_events.txt`의 `production_tech_events.200`과 `production_tech_events.210`, `game/events/tech_events/society_tech_events.txt`의 `dan_society_tech_events.1`이다. `game/common/on_actions/00_on_actions_monthly.txt`의 `tech_monthly_events`는 이 세 기술 이벤트를 국가에서 부른다. 이 사례만으로 `type` 생략 시 기본 스코프를 확인하지 못했다. 생략 사례는 `mod/documentation/on_actions.log`에서 호출 스코프를 찾고 실행 시 효과를 받은 대상을 확인한다. 새 정의에는 `type`을 명시한다.

`dlc`의 목록 예는 `game/events/soi_events/00_ep1_afghanistan_events.txt`의 `gg_afghanistan.1`에 있는 `dlc = { dlc010 dlc019 }`다. `game/events/rlit_cluster1_golden_age.txt`의 `rlit.001`처럼 `dlc = dlc019`를 두 번 적은 이벤트가 43개다. 중복 선언을 새 정의에 옮기지 않는다. `has_dlc_feature`는 이벤트 내부 모든 깊이에서 총 236회(214개 이벤트)다. 이벤트 `trigger` 안에서 207회, `option` 안에서 23회, `after` 안에서 4회, `immediate` 안에서 2회다.

`game/common/defines/00_interfaces.txt`의 `SITUATION_EVENT_ICON_DEFAULT`는 지도와 아웃라이너용 기본 아이콘을 `gfx/interface/icons/event_icons/event_default.dds`로 지정한다. `game/events/character_events.txt`의 `character_events.3`은 `gui_window`, `left_icon`, `right_icon`, `on_created_soundeffect`, `on_opened_soundeffect`, `icon` 순이다. 이 사례의 `trigger`는 `is_busy = yes`인 인물을 두 명 이상 요구한다. `immediate`는 `is_busy = no`와 `is_immortal = no`를 요구한다. 발동 조건만으로 초상에 쓸 두 인물이 확보되지는 않는다.

## 설명 분기와 그림 블록

| 조사한 위치 | `first_valid` 횟수 | `triggered_desc` 횟수 |
| --- | ---: | ---: |
| `title` 안 | 29 | 60 |
| `desc` 안 | 145 | 332 |
| `flavor` 안 | 55 | 142 |
| 합계 | 229 | 534 |

`first_valid`는 174개 이벤트, `triggered_desc`는 175개 이벤트에서 나온다. `game/events/fascism_events.txt`의 `fascism_events.8`은 `flavor` 안에서 `random_valid` 4개에 `triggered_desc` 16개를 나누어 쓴다. 이 16개도 표에 포함했다.

`event_image` 바로 아래에는 `video` 2,267회, `texture` 0회, `trigger` 124회, `on_created_soundeffect` 35회가 있다. `game/events/neighbor_events.txt`의 `neighbor_events.1`은 종교에 따라 그림을 고르고 각 블록에 소리를 둔다. 이벤트 바로 아래의 선언까지 합치면 `on_created_soundeffect`는 2,320회다.

## 선택지 바로 아래

| 필드 | 횟수 | 선택지 수 | 이벤트 수 |
| --- | ---: | ---: | ---: |
| `name` | 5,186 | 5,178 | 2,348 |
| `default_option` | 2,398 | 2,398 | 2,280 |
| `trigger` | 968 | 968 | 574 |
| `ai_chance` | 1,617 | 1,617 | 726 |
| `highlighted_option` | 254 | 254 | 190 |
| `show_as_unavailable` | 60 | 60 | 37 |

`game/events/balkans_events/serbia_events.txt`의 `serbian_throne.2.b`는 `trigger`에서 `authority >= 120`을 검사하고 그 뒤에 `show_as_unavailable = { always = yes }`를 둔다.

`game/events/iberia_events/carlist_war_events.txt`의 `carlist_war.1`처럼 `name` 안에 `trigger`와 `text`를 넣어 이름을 나눌 수 있다. 다섯 선택지가 `name`을 여러 번 쓰고 `test.120`의 첫 선택지에는 `name`이 없다. 보정치나 변수 안의 `name`은 세지 않았다.

`default_option`과 `highlighted_option`의 값은 각각 모두 `yes`다. 두 필드를 함께 쓴 선택지는 33개다. 선택지가 있는 이벤트 중 기본 선택지를 한 번 표시한 것이 2,189개, 여러 번 표시한 것이 91개, 표시하지 않은 것이 68개다. `ai_chance`는 1,554개가 `base`로 시작하고 63개가 `factor`로 시작한다.

기본 표시를 생략한 68개는 전부 선택지가 하나다. 이때 만료 시 자동으로 고르는 규칙은 확인하지 못했다. `game/events/expedition_events/antarctic_expedition_events.txt`의 `cold.102`는 `trigger`에서 `has_role_of_type = admiral`과 `is_busy = no`를 만족하는 인물을 찾는다. 이 조건을 충족한 저장에서 `cold.101.a`를 직접 선택해 `cold.102`가 뜨는지 확인한다. 같은 저장을 다시 불러 `cold.101`의 기한을 넘긴 결과와 비교한다.

## 필드 순서를 맞출 때

아래는 파일에 적힌 순서다. 실행 순서나 문법상 필수 순서로 해석하지 않는다.

- 첫 다섯 필드가 `type`, `placement`, `title`, `desc`, `flavor`인 정의가 1,339개다. `game/events/korea_events.txt`의 `korea.1`이 이 순서다. `title`이 `desc`보다 앞선 것은 두 필드가 있는 2,349개 전부다.
- `duration`과 `event_image`를 함께 쓴 2,161개 중 기간이 먼저인 것은 1,114개다. `game/events/africa_colonial_events.txt`의 `africa_colonial_events.4`는 그림, 생성음, 아이콘, 기간, 재발 대기 기간, `trigger`, `immediate`, `option` 순이다. `event_image`와 이벤트 바로 아래의 `on_created_soundeffect`가 함께 있는 2,097개 중 그림이 먼저인 것은 2,079개다.
- `dlc`가 있는 795개는 모두 `type` 뒤에 첫 `dlc`를 둔다. 모드에서는 `mod/events/` 아래 `.txt` 48개의 이벤트 707개 중 `dlc = dlc_eafp`를 쓴 620개가 모두 이 필드를 맨 앞에 둔다. 기존 모드 파일은 이 배치를 유지한다.
- `trigger`와 `immediate`를 함께 둔 2,129개 중 `trigger`가 먼저인 것이 2,108개다. `cancellation_trigger`와 `immediate`가 함께 있는 1,086개에서는 첫 취소 조건이 먼저인 것이 611개, 나중인 것이 475개다. `after`와 선택지를 함께 둔 918개 중 마지막 선택지 뒤에 `after`가 나오는 것은 707개다. `game/events/corn_laws_events.txt`의 `corn_laws.2`는 선택지 앞에 `after`가 있다.
- 선택지 5,179개 중 5,101개는 `name`으로 시작한다. 2,209개는 바로 다음이 `default_option`이다. `game/events/soi_events/00_ep1_korea_events.txt`에서 `korea_monarchy.1.a`는 이름, 기본 표시, AI 가중치, 효과 순이고 `korea_monarchy.1.b`는 이름, 선택 조건, AI 가중치, 효과 순이다.

## 호출과 지연

`game/common/`과 `game/events/` 아래 `.txt`에서 `trigger_event` 블록 1,214건 중 614건이 `popup = yes`를 쓴다. `game/common/journal_entries/03_korea.txt`의 `je_donghak_movement`처럼 즉시 여는 사례와 `je_korean_rebellion`처럼 지연과 함께 쓰는 사례가 있다.

`mod/common/`과 `mod/events/` 아래 `.txt`에서 범위를 지정한 `trigger_event`는 일 단위 69건, 월 단위 9건, 연 단위 4건이다. 이 중 `years = { 3 5 }`는 아래 `chi_flavor.4` 한 건이다.

## 모드와 대조할 때

`mod/events/`의 `.txt` 48개에 정의된 이벤트는 707개다. `country_event` 688개, `state_event` 12개, `type = character_event` 5개다. `mod/events/eafp_debug.txt`의 `eafp_debug.1`과 `eafp_debug.2`는 `type`을 생략했다. 그림 블록 안의 `video`는 530회, `texture`는 112회다.

- **인물 대상 호출**은 `mod/common/character_interactions/eafp_jap_character_interactions.txt`의 `eafp_oversee_daimyo_domains`다. `effect`에서 부르는 `mod/events/eafp_jap_events/eafp_japan.txt`의 `eafp_japan.11`은 `type = character_event`다. `immediate`에서 국가 변수는 `owner` 안에 설정한다.
- **인물 대상 지연 호출**은 `mod/events/eafp_chi_events/eafp_chi_flavor.txt`의 `chi_flavor.4`다. 군주를 `qing_palace_ruler`로 저장하고 조건이 맞으면 그 인물에게 `chi_flavor.3`을 `years = { 3 5 }`로 예약한다. 이 범위 표기는 모드 사례다. `mod/documentation/effects.log`의 `trigger_event` 항목은 정수 지연을 설명한다.
- **같은 ID를 고칠 때**는 두 원본을 대조한다. `mod/events/soi_events/00_ep1_korea_events.txt`의 `korea_monarchy.1`부터 `korea_monarchy.4`까지는 모두 `hidden = yes`이고 `trigger`에 `always = no`가 있다. 바닐라 반기 펄스 목록만 보고 모드에서 발동한다고 판단하면 안 된다.
- `mod/events/000_eafp_japan_overrides.txt`의 `ep2_meiji_pulse.11.a`는 바닐라의 60일 뒤 `ep2_meiji_pulse.2` 호출을 주석 처리했다. 대신 배상 관련 변수를 검사한 뒤 조건이 맞으면 `mod/events/eafp_jap_events/eafp_japan.txt`의 `eafp_japan.4006`을 10일 뒤로 예약한다. 주석을 되살리면 기존 절차와 별도로 사건을 예약하게 된다.
