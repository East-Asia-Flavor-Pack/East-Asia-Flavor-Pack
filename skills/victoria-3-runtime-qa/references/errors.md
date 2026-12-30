# 로그에서 오류를 분류하는 법

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 저장소 뿌리다. `logs/`는 해당 실행의 사용자 폴더 아래에 있다.

## 파일별 용도와 검색

일반 사용자 폴더는 `%USERPROFILE%\Documents\Paradox Interactive\Victoria 3`이다. 격리 실행이라면 그 실행의 폴더로 바꾼다. 아래는 실제 1.15.3 로그에서 확인한 내용이다.

| 파일 | 읽을 단서와 한계 |
| --- | --- |
| `system.log`, `code_revisions.log` | `Exe Git Version`과 `game_branch: release/1.15.3`처럼 기록된 빌드를 대조한다. 활성 모드 목록은 별도로 남긴다. |
| `error.log`, `game.log` | 두 파일 모두 `Script system error!`가 있다. `Error:`부터 `Script location:`과 다음 줄의 호출부까지 읽는다. `game.2.log`의 `NAMESPACE`와 `Events loaded events/eafp_debug.txt`는 파일을 읽었다는 증거다. 이벤트가 실제로 떴는지는 따로 확인한다. |
| `gui.log`, `warning.log` | 앞 파일에서 폰트 로드와 GUI 형식·템플릿 중복 등록을 찾는다. 뒤 파일에는 현지화 키와 전역 이름의 충돌 경고가 있다. 실제 글꼴과 배치는 화면에서 본다. |
| `debug.log`, `dedicated_server.log` | 앞 파일의 종료·전환 기록과 GUI 오류를 확인한다. 뒤 파일의 `Processing Tick`, `Pause Toggled!`로 날짜 진행과 정지를 대조한다. 같은 게임 날짜가 다른 시각에 반복될 수 있다. |
| `custom_automated_stats.log`, `event_scopes.log` | 앞 파일은 제목 화면 등으로 진입하는 데 걸린 시간을 기록했다. 뒤 파일은 `journal_entry` 등 스코프별 기능 목록이다. 두 파일로 선택지 실행을 입증할 수 없다. |

표본의 `graphics.log`, `ai.log`, `checksum.log`, `database_conflicts.log` 등은 비어 있었다. 빈 파일로 결함이 없다고 판정하지 않는다. `error.1.log` 끝과 `error.log` 처음에 모두 `01:41:04`가 찍혔다. 번호 하나를 실행 한 번으로 세지 말고 수정 시각과 앞뒤 내용을 대조한다. 이전 구간이 사라졌으면 해당 구간은 미확인이다.

`error.log`와 `game.log`에는 `tutorial.cpp`의 `Adding second journal entry type je_tutorial_expand_basic_building`이 반복된다. 해당 키는 `game/common/journal_entries/00_tutorial.txt`에 있다. `debug*.log`에는 `Adding effect after PostInitAndValidate`와 `Adding trigger after PostInitAndValidate`가 반복된다. 바닐라 단독 실행과 대조하지 않은 표본이므로 이 기록만으로 이번 변경이 원인이라고 단정하지 않는다.

첫 검색은 자주 보이는 문구와 일치하는 줄 수를 파일별로 센다. 이 수에는 같은 오류의 반복과 여러 로그에 겹쳐 실린 기록이 들어갈 수 있다. 두 번째 검색은 파일마다 처음 일치하는 곳만 보여 준다. 아래 두 검색어를 시험 대상 키와 파일명으로 바꾼다. 해당 구간 원문에서 호출 경로가 끝나는 빈 줄까지 읽는다.

```powershell
$logs = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Victoria 3\logs'
Get-ChildItem -LiteralPath $logs -File | Sort-Object LastWriteTime | Format-Table Name, Length, LastWriteTime
$files = Get-ChildItem -LiteralPath $logs -File -Filter '*.log' | Where-Object { $_.Name -match '^(error|game|gui|warning|debug)(\.\d+)?\.log$' }
$pattern = 'Script system error!|Data error in loc string|already registered|returned nullptr'
$files | ForEach-Object {
	$count = (Select-String -LiteralPath $_.FullName -Encoding UTF8 -Pattern $pattern | Measure-Object).Count
	[pscustomobject]@{ File = $_.Name; MatchingLines = $count }
} | Format-Table -AutoSize
Select-String -LiteralPath $files.FullName -Encoding UTF8 -SimpleMatch 'eafp_formosa_quoted_price','eafp_mongolia_map_sgui.txt' -List -Context 2,4
```

## 실제 오류 줄과 첫 조사 위치

아래는 이전 실행의 로그 발췌다. 숫자는 원문에 찍힌 당시 위치다. 지금 파일에서 같은 번호의 줄이 다른 내용이면 **키와 호출부**로 다시 찾는다. 대조 실행 전에는 어느 쪽이 원인인지 단정하지 않는다.

### 바닐라 파일이 가리키는 스코프 오류

```text
# 출처: logs/game.4.log
[22:43:34][jomini_script_system.cpp:247]: Script system error!
  Error: has_journal_entry trigger [ Wrong scope for trigger: character, expected country ]
  Script location: common/scripted_triggers/00_ai_triggers.txt:1351
events/india_events/jail.txt:59
```

`game/events/india_events/jail.txt`의 `jail.1`에서 선택지 `jail.1.a`의 `ai_wants_radicals`를 찾는다. `game/common/scripted_triggers/00_ai_triggers.txt`의 이 트리거는 `has_journal_entry = je_divided_monarchists`를 검사한다. `mod/documentation/triggers.log`가 요구하는 스코프는 국가인데 실행 시점에는 인물이었다.

같은 `game.4.log`에 `NAMESPACE`로 `eafp_debug`도 기록됐다. 이 자료로는 모드를 뺀 상태에서 같은 오류가 난다고 확정할 수 없다. 바닐라에서 같은 상호작용과 선택지 평가를 재현해 비교한다. 그 평가가 일어나지 않았다면 바닐라 쪽은 미확인이다.

### 바닐라의 인구 생성이 모드의 소유권 변경과 겹친 경우

```text
# 출처: logs/game.2.log
[00:23:42][jomini_script_system.cpp:247]: Script system error!
  Error: Event target link 'region_state' returned an invalid object
  Script location: common/history/pops/09_central_asia.txt:520

[00:23:42][jomini_script_system.cpp:247]: Script system error!
  Error: create_pop effect [ Scoped object is not valid. Type: 주 NULL_STATE (x000000) ]
  Script location: common/history/pops/09_central_asia.txt:521
```

`game/common/history/pops/09_central_asia.txt`의 `s:STATE_JETISY`에서 `region_state:CHI`를 찾지 못한 뒤 `create_pop`이 유효한 주를 받지 못했다. `mod/documentation/event_targets.log`의 `region_state`와 `mod/documentation/effects.log`의 `create_pop`으로 두 오류의 관계를 확인한다.

`game/common/history/states/00_states.txt`는 이 주를 `c:CHI`에 만들고 `mod/common/history/states/chi_states.txt`는 `set_state_owner = c:XIN`을 쓴다. `mod/common/history/pops/99_chi.txt`에는 이 주의 `region_state:XIN` 아래에 `create_pop`이 세 번 있다. 모드를 켠 새 게임과 바닐라 새 게임에서 초기 소유국, 실제로 생긴 인구와 오류 순서를 비교한다. `CHI` 쪽 오류만으로 주 전체의 인구가 누락됐다고 판정하지 않는다.

### 국가 정의와 실제 국가를 혼동한 경우

```text
# 출처: logs/game.log
[01:18:08][jomini_script_system.cpp:247]: Script system error!
  Error: has_war_with trigger [ Wrong scope for trigger: country_definition, expected country ]
  Script location: common/dynamic_country_names/eafp_china.txt:197
```

`mod/common/dynamic_country_names/eafp_china.txt`의 `ROC`에서 `dyn_c_chi_revolutionary_alliance`를 고르는 조건이다. `mod/documentation/triggers.log`의 `has_war_with`는 현재 대상과 비교 대상이 모두 국가여야 한다. `exists = scope:actor`로 존재를 검사한 뒤에도 현재 스코프는 그대로다. 전쟁 여부를 어느 나라에서 검사하는지 확인한다.

### 국가가 없거나 저널의 소유국을 읽지 못한 경우

```text
# 출처: logs/error.log
[01:41:04][jomini_script_system.cpp:247]: Script system error!
  Error: is_subject_of trigger [ Invalid Country! ]
  Script location: common/scripted_guis/eafp_mongolia_map_sgui.txt:13

[01:41:04][jomini_script_system.cpp:247]: Script system error!
  Error: Invalid right side during comparison 'owner'
  Script location: common/journal_entries/eafp_mongolia_steppe_empire.txt:40
```

- `mod/common/scripted_guis/eafp_mongolia_map_sgui.txt`의 `eafp_map_mgl_subject_status`는 `is_subject_of = scope:journal_entry.owner`를 평가한다. `mod/localization/korean/eafp_mongolia_steppe_empire_l_korean.yml`의 `eafp_map_mgl_subject`가 넘기는 주 소유국과 `AddScope`의 저널을 각각 확인한다.
- 두 번째 오류는 `mod/common/journal_entries/eafp_mongolia_steppe_empire.txt`의 `je_eafp_mgl_empire_hexi`에서 찾는다. `map_tooltip` 안 `this = scope:journal_entry.owner`의 오른쪽 값을 확인한다. 주 소유국이 있어도 저널 소유국을 읽을 수 있는지는 따로 봐야 한다.
- 같은 `Invalid Country!`가 `mod/common/journal_entries/eafp_chinese_rule.txt`에서 나오면 `je_chinese_rule`의 `outcome`에서 참조한 `c:CHI`를 확인한다. 문구만으로 위 지도 오류와 합치지 않는다.

### 넘겨받은 값이 비었거나 형식이 다른 경우

```text
# 출처: logs/game.log
[01:14:47][jomini_script_system.cpp:247]: Script system error!
  Error: Undefined event target 'eafp_formosa_quoted_price'
  Script location: common/scripted_triggers/eafp_formosa_triggers.txt:95
common/scripted_buttons/eafp_japan_buttons.txt:330
common/scripted_triggers/eafp_jap_triggers.txt:441
```

같은 호출 경로에 `Event target link 'scope' returned an unset scope`와 `Invalid left side during comparison 'scope'`도 있다. `mod/common/scripted_triggers/eafp_formosa_triggers.txt`의 `eafp_formosa_can_pay`가 임시 가격을 저장하고 읽는 곳을 비교한다. 현재 `mod/common/scripted_buttons/eafp_japan_buttons.txt`의 `eafp_formosa_negotiate`가 검사하는 `eafp_formosa_can_offer`는 `mod/common/scripted_triggers/eafp_jap_triggers.txt`에서 `eafp_formosa_purchase_funded`를 직접 부른다. `eafp_formosa_can_pay`를 부르는 `mod/events/eafp_jap_events/eafp_formosa_expedition_events.txt`의 `formosa_expedition_events.4.a`와 구분해 재현한다.

```text
# 출처: logs/game.log
[01:18:10][jomini_script_system.cpp:247]: Script system error!
  Error: change_variable effect [ Variable not of the 'value' scope type. Type: empty ]
  Script location: events/eafp_chi_events/eafp_chinese_westernization_events.txt:38
```

`mod/events/eafp_chi_events/eafp_chinese_westernization_events.txt`의 `chinese_westernization.1.a`가 `china_warlord_explosion`에 0.25를 더한다. `mod/documentation/effects.log`의 `change_variable`은 수치를 다룬다. 해당 국가에서 최초 대입보다 먼저 더했는지, 다른 분기에서 값이 지워졌는지 조사한다.

### 제거할 보정치가 없었던 경우

```text
# 출처: logs/game.5.log
[21:28:31][jomini_script_system.cpp:247]: Script system error!
  Error: remove_modifier effect [ Timed modifier dai_raging_rebellion_modifier in scope object 국가 대남 (160) not found. Make sure the modifier is in the same scope as this effect is being run on. ]
  Script location: common/journal_entries/eafp_vietnam_journal.txt:147
```

`mod/documentation/effects.log`의 `remove_modifier`는 현재 대상의 기간제 보정치를 지운다. 당시 그 나라에 보정치를 직접 부여했는지, 이미 만료·제거됐는지 본다. 지금 `mod/common/journal_entries/eafp_vietnam_journal.txt`의 `je_khmer_issue`에는 이 키가 `modifiers_while_active`에 있다. `game/common/journal_entries/journal_entries.md`에 따르면 저널에 붙어 국가에 효과를 준다. 국가에 직접 걸린 기간제 보정치와 구분한다.

### 같은 저널을 다시 추가한 경우

```text
# 출처: logs/error.1.log
[01:35:03][journal_entry_manager.cpp:372]: 코칸트 already has a journal entry of type je_eafp_mgl_echoes_of_chinggis
```

해당 나라에 같은 유형의 저널이 이미 있다. `mod/common/scripted_effects/eafp_mongolia_effects.txt`의 `eafp_mgl_invite_steppe_league_candidates`에서 초대 변수와 `add_journal_entry`를 확인한다. `mod/common/journal_entries/eafp_mongolia_journal_entries.txt`의 `je_eafp_mgl_echoes_of_chinggis`가 이미 활성인지도 본다. 같은 키의 정의가 두 파일에 있다는 뜻으로 해석하지 않는다.

### 현지화 키 누락과 값 치환 실패

```text
# 출처: logs/game.2.log
[01:14:32][jomini_script_system.cpp:247]: Script system error!
  Error: custom_tooltip trigger [ Unknown loc key eafp_formosa_owner_controls_tt ]
  Script location: common/scripted_triggers/eafp_formosa_triggers.txt:60
```

당시 툴팁 키를 찾지 못했다. `mod/common/scripted_triggers/eafp_formosa_triggers.txt`의 `eafp_formosa_can_negotiate`가 참조하는 이 키는 현재 `mod/localization/korean/eafp_japan_l_korean.yml`에 있다. 같은 키를 다시 만들기 전에 실행한 버전과 언어, 실제로 읽힌 파일을 대조한다.

```text
# 출처: logs/error.1.log
[01:32:46][pdx_data_localize.cpp:151]: Data error in loc string 'TRIGGER_IS_SUPPORTING_UNIFICATION_CANDIDATE_NOT'
[01:32:46][pdx_data_callstack.cpp:52]: Promote 'COUNTRY' returned nullptr, in 'COUNTRY.GetName'
[01:32:46][pdx_data_localize_helper.cpp:286]: FetchData failed for 'COUNTRY.GetName'
[01:32:46][pdx_data_callstack.cpp:52]: Promote 'TARGET_COUNTRY' returned nullptr, in 'TARGET_COUNTRY.GetName'
[01:32:46][pdx_data_localize_helper.cpp:286]: FetchData failed for 'TARGET_COUNTRY.GetName'
```

`game/localization/korean/triggers_l_korean.yml`의 해당 키는 두 나라의 이름을 읽는다. 툴팁을 띄운 시점에 두 국가가 전달됐는지 조사한다. 키를 추가해도 비어 있는 대상은 채워지지 않는다.

### GUI 등록과 화면 안의 자식 찾기

```text
# 출처: logs/gui.log
[00:06:03][pdx_gui_factory.cpp:1445]: gui/block_windows.gui:990 - Template 'fullscreen_hide' already registered at 'gui/00_com_fullscreen_hide.gui:4'
```

`game/gui/block_windows.gui`의 `fullscreen_hide`와 로그가 가리킨 다른 등록 위치를 대조한다. 실제 활성 모드 중 어느 파일이 같은 이름을 제공하는지 확인한다. 이 한 줄로는 어느 모드가 화면을 깨뜨렸는지 알 수 없다.

```text
# 출처: logs/error.log
[01:55:18][pdx_data_callstack.cpp:52]: Promote 'FindChild' returned nullptr, in 'PdxGuiWidget.FindChild('interest_group_top').TriggerAnimation('show')'
```

`show` 동작을 걸 자식 위젯을 찾지 못했다. `game/gui/outliner_ongoing_types.gui`와 `game/gui/politics_panel_types.gui` 양쪽에 같은 호출이 있다. 두 화면을 따로 열어 재현한 뒤 호출 시점의 부모와 자식 이름, 모드에서 바뀐 계층을 확인한다.

### 미사용 경고를 해석할 때

```text
# 출처: logs/error.log
[01:52:32][jomini_effect.cpp:1140]: Flag 'eafp_kor_royal_hwi_uk' is set but is never used. Note that use in localization doesn't count due to technical limitations. Use in unused scripted triggers and effects also does not count
```

이 검사에는 현지화에서 읽은 횟수가 포함되지 않는다. `mod/common/scripted_effects/eafp_kor_royal_names.txt`의 `eafp_kor_assign_royal_name`이 `eafp_kor_royal_name`에 이 값을 저장한다. `mod/localization/korean/eafp_kor_royal_names_l_korean.yml`의 `eafp_kor_royal_lineage_record`는 `GetFlagName` 결과에 `_record`를 붙인다. `eafp_kor_royal_hwi_uk_record`가 ‘휘 이욱(昱)’으로 표시되는지 확인한 뒤 판정한다.
