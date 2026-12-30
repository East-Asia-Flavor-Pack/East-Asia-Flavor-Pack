# Victoria 3 1.15.3 저널 필드 집계

`game/`은 바닐라 설치본의 `game` 폴더다. 4개 폴더의 `*.txt`를 모두 읽고 주석과 따옴표 안의 중괄호를 제외했다. 들여쓰기 대신 중괄호 깊이로 각 정의 바로 아래의 대입만 세었다. `outcome`은 내부를 한 번 더 나눠 셌다. 따라서 버튼 안의 `possible`은 저널의 `possible`에 섞이지 않는다.

- **대입 횟수**에는 같은 정의 안의 반복도 넣었다. **쓴 정의 수**는 한 정의에서 몇 번을 쓰든 하나로 센다. 결말 표에서는 결말 하나가 정의 하나다.
- **첫 등장 최빈 위치**는 각 정의에서 처음 나온 위치를 1부터 세어 가장 잦은 자리를 적었다. 동률은 모두 적고 괄호에 각 자리의 빈도를 표시했다. 순서 표는 반복한 필드도 생략하지 않았다. 이 수치로 실행 우선순위를 추정하지 않는다.

## 저널

`game/common/journal_entries/`의 184개 파일 중 `journal_entries.md`는 문법 대조에만 썼다. 나머지 183개에는 서로 다른 저널 449개가 있다. `99_test_je.txt`와 `99_test_global_je.txt`도 포함했다. `je_`로 시작하지 않는 `central_america_falls_apart`, `ragamuffin_war`, `ragamuffin_war_minors`, `slave_owner_paranoia`도 셌다.

전체 순서는 344종이다. 아래는 빈도 상위 5종이다.

| 정의 수 | 생략 없이 적은 직속 필드 순서 |
| ---: | --- |
| 16 | `icon group dlc activation_description is_shown_when_inactive possible immediate outcome on_monthly_pulse can_deactivate current_value goal_add_value progressbar weight should_be_pinned_by_default_uninvolved_or_context` |
| 15 | `icon group dlc activation_description immediate outcome outcome weight` |
| 13 | `should_be_pinned_by_default_uninvolved_or_context icon group activation_description outcome weight transferable` |
| 6 | `icon group dlc activation_description is_shown_when_inactive possible immediate outcome outcome weight should_be_pinned_by_default_uninvolved_or_context` |
| 6 | `icon group dlc activation_description scripted_button possible immediate on_monthly_pulse outcome outcome weight should_be_pinned_by_default_uninvolved_or_context` |

`icon` 442건 중 363건은 탭 하나로 들여썼다. 최다 순서 16건은 모두 `game/common/journal_entries/05_prestige_goods.txt`에서 나왔다. 다른 주제를 쓸 때는 해당 저널과 비슷한 원본을 우선한다. 첫 필드가 `icon`인 저널은 340개, 마지막이 `should_be_pinned_by_default_uninvolved_or_context`인 저널은 230개다.

| 직속 필드 | 대입 횟수 | 쓴 정의 수 | 첫 등장 최빈 위치 (정의 수) |
| --- | ---: | ---: | --- |
| `outcome` | 927 | 447 | 8 (80) |
| `activation_description` | 449 | 449 | 4 (197) |
| `group` | 449 | 449 | 2 (327) |
| `icon` | 442 | 442 | 1 (340) |
| `weight` | 416 | 416 | 11 (56) |
| `should_be_pinned_by_default_uninvolved_or_context` | 406 | 394 | 1 (61) |
| `immediate` | 311 | 311 | 7 (76) |
| `scripted_button` | 289 | 106 | 5 (32) |
| `dlc` | 197 | 197 | 3 (154) |
| `on_monthly_pulse` | 183 | 183 | 9 (29) |
| `possible` | 180 | 180 | 6 (64) |
| `is_shown_when_inactive` | 165 | 165 | 5 (55) |
| `transferable` | 139 | 139 | 7 (29) |
| `current_value` | 93 | 93 | 11 (29) |
| `goal_add_value` | 91 | 91 | 12 (29) |
| `timeout` | 88 | 88 | 6, 9 (12) |
| `is_shown_in_lobby` | 85 | 85 | 5 (35) |
| `status_desc` | 76 | 76 | 8 (17) |
| `scripted_progress_bar` | 73 | 53 | 5 (10) |
| `on_weekly_pulse` | 72 | 72 | 11 (8) |
| `progressbar` | 67 | 66 | 13 (22) |
| `can_revolution_inherit` | 42 | 42 | 11 (5) |
| `modifiers_while_active` | 38 | 37 | 8 (7) |
| `is_progressing` | 37 | 37 | 7 (7) |
| `on_yearly_pulse` | 33 | 33 | 8 (6) |
| `should_be_pinned_by_default_involved` | 30 | 30 | 17, 19 (3) |
| `how_tutorial` | 24 | 24 | 1 (22) |
| `should_be_involved` | 24 | 24 | 7 (6) |
| `should_show_when_not_involved` | 24 | 24 | 8 (5) |
| `can_deactivate` | 21 | 21 | 10 (16) |
| `why_tutorial` | 16 | 16 | 2 (14) |
| `map_color` | 15 | 15 | 13, 14 (3) |
| `map_tooltip` | 15 | 15 | 16 (4) |
| `map_color_second` | 11 | 11 | 14, 15 (3) |
| `immediate_all_involved` | 10 | 10 | 9, 10 (2) |
| `widget` | 10 | 5 | 7 (2) |
| `should_update_on_player_command` | 8 | 8 | 9, 10, 15 (2) |
| `context` | 4 | 4 | 5 (2) |
| `on_become_involved_after_activation` | 4 | 4 | 10, 12, 15, 16 (1) |
| `scaling_modifiers_while_active` | 3 | 2 | 9, 13 (1) |
| `event_outcome_activated_effect_desc` | 2 | 1 | 10 (1) |
| `progress_desc` | 2 | 2 | 7, 22 (1) |
| `display_progressbar_as_months` | 1 | 1 | 15 (1) |
| `highlight` | 1 | 1 | 4 (1) |
| `on_no_longer_involved` | 1 | 1 | 16 (1) |
| `reason` | 1 | 1 | 11 (1) |
| `disable_evaluation` | 0 | 0 | 문서에만 있음 |
| `event_outcome_activated_desc` | 0 | 0 | 문서에만 있음 |

- `is_shown_when_inactive`와 `possible`을 모두 둔 저널은 165개, `possible`만 둔 것은 15개, 둘 다 생략한 것은 269개다. 이는 필드 유무를 센 값이다. 실제 활성 횟수는 호출부와 조건에 달려 있다.
- `activation_description`, `is_shown_in_lobby`, `should_update_on_player_command`, `display_progressbar_as_months`, `should_be_pinned_by_default_involved`는 문법 문서에 해당 이름의 필드 예시가 없다. 마지막 항목은 관여국의 기본 고정 여부라는 설명만 있다. 두 고정 필드에 `yes`를 쓴 횟수는 각각 관여국 28건, 비관여국 또는 국가 저널 363건이다.
- `complete`, `on_complete`, `fail`, `on_fail`, `invalid`, `on_invalid`, `on_timeout`은 각각 0건이다. 문서에서 교체된 예전 이름으로 언급한다. `timeout`은 일수 필드로 남았다.
- `game/common/journal_entries/00_establish_colonial_administration.txt`의 `je_colonial_administration`과 `game/common/journal_entries/06_spain_provisional_government.txt`의 `je_spain_glorious_revolution_dummy`에는 `outcome`이 없다.

## 결말

449개 저널 중 447개가 `outcome`을 총 927회 선언했다.

전체 순서는 35종이다. 공동 5위까지 6종을 실었다.

| 정의 수 | 생략 없이 적은 직속 필드 순서 |
| ---: | --- |
| 503 | `header effect_header color conclusion_desc trigger effect` |
| 168 | `flags conclusion_desc trigger effect` |
| 83 | `header effect_header color conclusion_desc trigger effect event_outcome_desc` |
| 72 | `header effect_header flags conclusion_desc effect` |
| 16 | `header effect_header color conclusion_desc trigger effect event_outcome_effect_desc` |
| 16 | `header effect_header color conclusion_desc trigger effect event_outcome_effect_desc event_outcome_effect_desc` |

마지막 순서는 `game/common/journal_entries/05_national_awakening_monument.txt`의 `je_kaiserforum`에서 볼 수 있다. 같은 완료 결말 안에서 `kaiserforum.5.a`와 `kaiserforum.5.b`의 효과를 따로 설명한다.

| 직속 필드 | 대입 횟수 | 쓴 정의 수 | 첫 등장 최빈 위치 (정의 수) |
| --- | ---: | ---: | --- |
| `conclusion_desc` | 927 | 927 | 4 (747) |
| `effect` | 916 | 916 | 6 (649) |
| `trigger` | 837 | 837 | 5 (656) |
| `effect_header` | 757 | 757 | 2 (757) |
| `header` | 757 | 757 | 1 (757) |
| `color` | 669 | 669 | 3 (660) |
| `flags` | 271 | 271 | 1 (170) |
| `event_outcome_effect_desc` | 103 | 53 | 7 (41) |
| `event_outcome_desc` | 98 | 98 | 7 (86) |
| `effect_all_involved` | 34 | 34 | 7 (13) |

| `flags` 안의 조합 | 결말 수 |
| --- | ---: |
| 필드 생략 | 656 |
| `hidden invalid_outcome` | 170 |
| `timeout` | 90 |
| `historical` | 11 |
| `fails_subgoal`을 포함한 경우 | 0 (문서에만 있음) |

기한을 둔 저널 88개에는 모두 만료 결말이 하나씩 있다. 만료 결말을 두고 저널 직속 `timeout`을 생략한 예외는 `game/common/journal_entries/00_scramble_for_africa.txt`의 `je_scramble_for_africa`와 `game/common/journal_entries/01_paris_commune.txt`의 `je_the_paris_commune_display`다. 전자는 `timeout = 7300`을 주석으로 남겼다. 후자와 같은 파일의 `timeout = 730`은 별도 저널 `je_paris_commune` 소속이다.

## 버튼

`game/common/scripted_buttons/`의 54개 스크립트에 정의 269개가 있다. 39개 파일은 `06_reconquista_buttons.txt`처럼 두 자리 숫자와 밑줄로 시작한다. 나머지 15개는 `caudillo_buttons.txt`처럼 주제명으로 시작한다. 문법은 `game/common/scripted_buttons/scripted_buttons.md`에서 확인한다.

전체 순서는 40종이다. 아래는 빈도 상위 3종이다.

| 정의 수 | 생략 없이 적은 직속 필드 순서 |
| ---: | --- |
| 67 | `name desc visible possible selected effect ai_chance` |
| 37 | `name desc visible possible effect ai_chance` |
| 18 | `name desc autocomplete ai_chance visible possible selected effect` |

| 직속 필드 | 대입 횟수 | 쓴 정의 수 | 첫 등장 최빈 위치 (정의 수) |
| --- | ---: | ---: | --- |
| `effect` | 269 | 269 | 6 (130) |
| `name` | 269 | 269 | 1 (269) |
| `desc` | 267 | 267 | 2 (267) |
| `visible` | 266 | 266 | 3 (202) |
| `ai_chance` | 263 | 249 | 7 (84) |
| `possible` | 257 | 257 | 4 (137) |
| `selected` | 132 | 131 | 5 (77) |
| `cooldown` | 58 | 58 | 4 (33) |
| `autocomplete` | 21 | 21 | 3 (21) |
| `cost` | 9 | 9 | 5 (9) |
| `icon` | 9 | 9 | 4 (9) |
| `short_desc` | 9 | 9 | 3 (9) |
| `tags` | 1 | 1 | 9 (1) |

## 진행 막대

`game/common/scripted_progress_bars/`의 21개 스크립트에 정의 61개가 있다. 파일 이름은 모두 `00_victoria_progress_bars.txt`처럼 두 자리 숫자와 밑줄로 시작한다. `game/common/scripted_progress_bars/scripted_progress_bars.md`의 `color`는 막대 직속에서 쓰지 않았다. 결말의 `color`와 구분한다.

전체 순서는 22종이다. 아래는 빈도 상위 3종이다.

| 정의 수 | 생략 없이 적은 직속 필드 순서 |
| ---: | --- |
| 11 | `name desc default monthly_progress start_value min_value max_value` |
| 8 | `name desc default_green monthly_progress start_value min_value max_value` |
| 8 | `name desc default_green start_value min_value max_value` |

| 직속 필드 | 대입 횟수 | 쓴 정의 수 | 첫 등장 최빈 위치 (정의 수) |
| --- | ---: | ---: | --- |
| `desc` | 61 | 61 | 2 (61) |
| `max_value` | 61 | 61 | 7 (29) |
| `min_value` | 61 | 61 | 6 (29) |
| `name` | 61 | 61 | 1 (61) |
| `start_value` | 61 | 61 | 5 (29) |
| `monthly_progress` | 48 | 48 | 4 (25) |
| `default_green` | 19 | 19 | 3 (17) |
| `progress_texture` | 16 | 16 | 4 (13) |
| `glow_line_texture` | 15 | 15 | 7 (11) |
| `glow_texture` | 15 | 15 | 6 (11) |
| `default` | 14 | 14 | 3 (12) |
| `second_desc` | 14 | 14 | 3 (14) |
| `default_bad` | 13 | 13 | 3 (13) |
| `background_texture` | 12 | 12 | 5 (12) |
| `marker` | 12 | 12 | 8 (11) |
| `is_inverted` | 5 | 5 | 4 (4) |
| `left_icon` | 5 | 5 | 9 (4) |
| `right_icon` | 5 | 5 | 10 (4) |
| `weekly_progress` | 2 | 2 | 4, 12 (1) |
| `yearly_progress` | 1 | 1 | 11 (1) |
| `color` | 0 | 0 | 문서에만 있음 |

## 그룹

`game/common/journal_entry_groups/00_journal_entries.txt`의 정의 31개는 모두 `je_group_`으로 시작한다. 파일 첫머리의 주석에서 `themed` 기본값과 삽화 표시 방식을 확인한다. 아래는 가장 흔한 순서로 쓴 국가 그룹이다.

```txt
# 출처: game/common/journal_entry_groups/00_journal_entries.txt
je_group_qing = {
	context = country
	updates_strategic_region_stances = yes
	illustration = "gfx/interface/illustrations/journal/je_group_illu_qing.dds"
	themed = yes
}
```

전체 순서는 4종이다. 아래는 모든 순서다.

| 정의 수 | 생략 없이 적은 직속 필드 순서 |
| ---: | --- |
| 14 | `context updates_strategic_region_stances illustration themed` |
| 8 | `context illustration themed` |
| 5 | `context illustration` |
| 4 | `context updates_strategic_region_stances illustration` |

| 직속 필드 | 대입 횟수 | 쓴 정의 수 | 첫 등장 최빈 위치 (정의 수) |
| --- | ---: | ---: | --- |
| `context` | 31 | 31 | 1 (31) |
| `illustration` | 31 | 31 | 3 (18) |
| `themed` | 22 | 22 | 4 (14) |
| `updates_strategic_region_stances` | 18 | 18 | 2 (18) |
