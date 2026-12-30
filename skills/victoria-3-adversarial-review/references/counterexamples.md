# 변경된 경로에 맞춰 고르는 반례

`game/`은 설치한 Victoria 3 1.15.3의 `game` 폴더이고 `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

아래 사례는 비교 기준이다. 수정된 옛 버그를 현재의 결함으로 세지 않는다. 결과가 예상과 다르면 [본문의 판정 기준](../SKILL.md#결함으로-인정하는-기준)에 따라 먼저 반박한다.

## 대상과 소유자

### 1. 대상이 비었다

`game/common/journal_entries/journal_entries.md`의 `scope:target` 설명을 보고 저널을 추가할 때 넘긴 값부터 확인한다. `mod/events/eafp_chi_events/eafp_first_opium_war_events.txt`의 `first_opium_war.112.a`는 `je_first_opium_war`에 `target = c:CHI`를 넘긴다. 처음부터 비었다고 가정하지 말고 도중에 그 대상이 사라질 수 있는지 본다.

`mod/common/journal_entries/eafp_first_opium_war.txt`의 `je_first_opium_war`에서 승리와 패배에는 모두 `exists = scope:target`이 있다. 대상이 없는데 승패 사건을 예약하거나 대상 부재로 무효화된 직후에도 `opium_wars_aggressor`가 남으면 결함이다. 패배 대조군에서는 5일 뒤 영국에 예약된 `first_opium_war.156`이 발동할 때까지 청이 존속해야 한다. 이 사건은 `trigger`에서 `exists = c:CHI`를 요구하고 `immediate`에서 변수를 지운다.

### 2. 나라가 사라졌다

`mod/common/journal_entries/eafp_japan.txt`의 `je_seikanron`이 진행되는 동안 조선을 합병한다. 월간 후보인 `mod/events/eafp_jap_events/eafp_seikanron_events.txt`의 `seikanron_events.3`을 본다. `mod/common/scripted_triggers/eafp_jap_triggers.txt`의 `eafp_seikanron_peacetime`은 `exists = c:KOR`를 검사한다. 사건을 연 뒤 조선이 사라진 경우도 두 선택지에서 확인한다.

소멸 뒤 새 교섭 사건이 열리거나 없는 나라에 외교 효과를 적용하면 결함이다. `seikanron_events.99`는 조선이 없을 때 호출하는 완료 사건이다. 이 사건까지 막으면 일본이 한반도에 확보한 주에 따른 보상도 끊긴다. 해당 주가 0개라면 선택지에 보정치가 없는 분기가 맞다. `fb02ec7e`와 `mod/docs/bug_fixes_v2.4.md`의 일본 항목을 대조한다.

### 3. 나라가 태그를 바꿨다

`mod/common/journal_entries/eafp_boshin_war.txt`의 `je_boshin_war`에서 좌막파 승리 결말을 연다. `scope:eafp_boshin_sabaku` 안에서 `boshin_war.9` 호출 다음에 `change_tag = JAP`가 온다. `game/common/journal_entries/06_the_carlist_wars.txt`의 `je_the_first_carlist_war`에도 `c:SPC`를 확인하고 `change_tag = SPA`를 쓰는 분기가 있다.

태그 변경 직전과 직후에 저장한 승자, 태그로 다시 찾은 나라, 사건 수신국과 정리 대상을 대조한다. 이전 태그만 찾다가 승자 효과를 빼먹거나 다른 나라에 주면 결함이다. 스크립트에 적힌 호출 순서만으로 사건 선택 시점의 태그를 단정하지 않는다.

### 4. 혁명과 내전이 끝났다

정부 승리, 혁명국 승리, 플레이어의 국가 전환을 구별한다. `game/common/journal_entries/journal_entries.md`는 다음 두 경우를 나눈다.

- `transferable`은 혁명이나 종속국 해방으로 플레이 국가를 바꿀 때 저널을 옮길지 정한다. 외부의 국가 변수까지 자동으로 옮기지는 않는다. `game/common/journal_entries/00_krakatoa.txt`의 `je_krakatoa`는 `transferable = yes`다.
- `can_revolution_inherit`는 혁명국이 승리했을 때의 저널 승계를 다룬다. 문서는 혁명국이 패한 모국의 변수도 이어받는다고 설명한다. `game/common/journal_entries/00_meiji_restoration.txt`의 `je_meiji_restoration`은 `can_revolution_inherit = yes`다. `transferable = yes`인 저널은 이 방식의 승계가 막힌다.

`game/common/scripted_effects/00_victoria_on_revolution_effects.txt`의 `on_revolution_start_set_civil_war_variables_effect`는 조건에 맞는 봉기국에 `civil_war_type_var`를 쓴다. `game/common/on_actions/00_code_on_actions.txt`의 `on_civil_war_won`은 이 변수가 있으면 끝부분에서 지운다. 새 소유자의 첫 갱신에서 이미 지운 값을 필수로 읽어 진행이 막히거나 양쪽이 같은 승리 보상을 받으면 결함이다.

### 5. 종속 관계가 달라졌다

같은 대상을 직속 종속국, 종속국의 종속국, 독립국으로 바꿔 본다. `mod/documentation/triggers.log`에서 `is_subject_of`는 간접 종속국도 포함하고 `is_direct_subject_of`는 직속만 받는다. `mod/events/eafp_chi_events/eafp_chi_military_headquarters_events.txt`의 `chi_military_headquarters.103`은 몽골이 청의 직속 장군부인지 확인한다. 간접 종속국일 때도 사건이 열려 합병할 수 있으면 결함이다.

독립 회복도 확인한다. 플레이어가 대남으로 `mod/common/journal_entries/eafp_vietnam_expansion_journal.txt`의 `je_eafp_dai_liangguang`을 진행하다가 종속된 뒤 다시 독립한다. `eafp_dai_southeast_hegemon` 보정치가 있고 활성·비활성 저널이 모두 없으면 `mod/common/on_actions/eafp_vietnam_on_actions.txt`의 `eafp_dai_restore_expansion_journal`이 월간 점검에서 저널을 다시 추가한다. 저널이 돌아오지 않거나 시작 사건이 중복되면 `c9526f85`에서 고친 결함이다. `mod/events/eafp_dai_events/eafp_dai_expansion_events.txt`의 `eafp_dai_expansion.20`에 `fire_only_once = yes`가 있다.

### 6. 새 나라를 해방했다

`game/common/on_actions/00_code_on_actions.txt`의 `on_country_released_as_independent`와 `on_country_released_as_own_subject`에서 해방하는 나라가 `ROOT`이고 새 나라가 `scope:target`이다. `game/common/scripted_effects/00_victoria_on_actions_effects.txt`의 `on_country_released_common_effect`는 새 나라에 `newly_released_country`를 90일간 설정한다.

같은 나라를 독립국과 종속국으로 각각 내보낸다. 해방한 쪽에 새 나라의 표시가 붙거나 한 방식에서만 공통 처리가 빠지면 결함이다. 이미 존재하던 종속국이 독립할 때는 `on_become_independent`도 따로 추적한다.

### 7. 지도자가 사망했다

`mod/documentation/on_actions.log`는 `on_character_death`에 `Expected Scope: none`을 표시한다. `game/common/on_actions/00_code_on_actions.txt`의 같은 항목은 주석과 실제 조건에서 사망한 인물을 기준으로 삼는다. 하와이 분기는 `HAW_kamehameha_iii`의 통치 여부와 소속을 확인한 뒤 `owner`에 `death_of_kamehameha`를 쓰고 `je_hawaii`를 추가한다.

재위 중 사망과 퇴위 뒤 사망을 대조한다. 후계자 선정 전후에 기존 인물을 가리키는 명단과 새 통치자에게 줄 효과를 확인한다. 퇴위한 사람의 죽음으로 재위 중 사망 전용 처리가 열리거나 고인이 다시 후보가 되면 결함이다.

## 시간과 반복

### 8. 진행 중인 저장 파일에 적용했다

새 캠페인, 같은 버전에서 저장 후 재개, 기존 게임에 모드를 처음 적용한 경우, 이전 모드에서 갱신한 경우를 구분한다. `game/common/on_actions/00_code_on_actions.txt`의 `on_game_started_after_lobby`는 캠페인에서 처음 로비를 나올 때 청에 `opium_wars_unresolved`를 설정한다. `on_law_activated`는 청에 그 변수가 있고 자유무역법이나 그 변형을 시행 중이면 변수를 지운다.

초기화 전, 정상 해제 뒤, 기한 만료 뒤에는 모두 변수가 없을 수 있다. `days = long_modifier_time`의 기한은 `game/common/script_values/event_values.txt` 기준 3650일이다. `game/common/scripted_triggers/00_victoria_scripted_triggers.txt`의 `qing_opium_wars_releasable_trigger`는 청에서 `scope:war_goal_holder`가 없을 때 이 변수의 부재를 요구한다. `game/common/country_creation/00_releasable_countries.txt`의 `MGL`을 대조한다. 지원하는 저장 파일에서 이미 풀린 해방 제한이 되살아나거나 새 필수 값이 없어 진행이 막히면 결함이다.

`mod/docs/changelog_since_v2.3.0.md`는 새 게임을 권장한다. `99d99082`는 `mod/common/journal_entries/eafp_japan.txt`의 `je_formosa_expedition`에서 옛 저장 보정 일부를 지웠다. 해당 보정이 사라진 사실만으로 새 회귀로 세지 않는다.

### 9. 같은 처리를 두 번 실행했다

`mod/common/journal_entries/eafp_concessions_in_china.txt`의 `je_concessions_in_china`는 `immediate`와 `on_weekly_pulse`에서 `mod/common/scripted_effects/eafp_concessions_effects.txt`의 `eafp_concession_refresh_effect`를 부른다. 권리는 남았지만 보유국의 건물 지분이 사라진 상태를 고른다.

신규 투자 없이 첫 복구 전후와 다음 두 번의 주간 갱신에서 건물 단계와 보유국별 지분을 기록한다. 한 번 복구한 몫이 매주 5단계씩 쌓이면 `da174c36`에서 고친 결함이다. 호출 횟수 자체는 정상일 수 있다.

### 10. 같은 날 결말 조건이 겹쳤다

`mod/events/eafp_chi_events/eafp_first_opium_war_events.txt`의 `first_opium_war.6.b`로 청의 아편 합법화 저널을 시작한다. 이 선택지는 `is_ai = no`를 요구한다. `mod/common/journal_entries/eafp_first_opium_war.txt`의 `je_first_opium_war_legalization`에서 아래 두 경우를 나눠 본다. 둘 다 광둥 체제에서 `amendment_first_opium_war_legalization` 조항을 잃는 상황이다. `opium_wars_target`과 `opium_wars_gave_in`은 없다.

- 기한 전에 조항을 잃는 날 아편의 `market_goods_pricier`가 0, `scaled_gold_reserves`가 0.2에 도달한다. 두 완료 조건이 참이므로 `hidden_trigger`가 무효화를 막는다. 완료는 `first_opium_war.251`을 부른다.
- 별도 저장에서 금 보유량 비율을 0.2 미만으로 유지한다. `timeout = 3600`의 만료일에 조항을 잃게 한다. 이 경우 만료와 무효화 모두 `first_opium_war.201`을 부른다. 두 결말 중 무효화만 `eafp_first_opium_war_legalization_repealed_decay`를 추가하므로 그 보정치도 확인한다.

조항이 사라진 날, 결말을 판정한 날, 보정치 유무를 따로 기록한다. 실제 판정 때 두 조건이 함께 성립했는지 확인한다. `game/common/defines/00_defines.txt`의 `JOURNAL_ENTRY_UPDATE_ACTIVE = 4`는 활성 저널의 기본 갱신 간격이 4일이라는 뜻이다. 이 간격만으로 만료 처리 순서를 정할 수 없다.

`mod/docs/bug_fixes_v2.4.md`의 공통 항목과 달리 무효화가 완료나 만료를 가로채면 결함이다. `game/common/journal_entries/journal_entries.md`의 `outcome` 설명은 표시 순서를 명시한다. 이 문구만으로 같은 날 실행 우선순위를 확정하지 않는다.

### 11. 변수와 저널의 기한이 끝났다

해방 사례의 `newly_released_country`가 만료되기 직전과 당일, 직후를 대조한다. `game/events/balkans_events/austria_federalism.txt`의 `austria_trialism.3`은 크로아티아의 해당 변수 외에도 다른 진입 조건이 있다. 다른 조건을 거짓으로 둘 수 있는지 먼저 본다. 만료한 표시만으로 새 나라 전용 분기가 실행되면 결함이다.

저널이라면 `game/common/journal_entries/journal_entries.md`의 `timeout`을 본다. 생략하거나 0이면 기한이 없다. 양수이면 `flags = { timeout }` 결말이 필요하다. `game/common/journal_entries/00_meiji_restoration.txt`의 `je_meiji_main`은 4380일 만료 시 `completed_je_meiji_army`, `completed_je_meiji_economy`, `iwakura_mission_finished`, `completed_je_meiji_diplomacy` 중 하나라도 있으면 `meiji.2`, 없으면 `meiji.14`를 부른다. 첫 변수가 생기는 날을 만료 전날과 당일로 나눠 본다. 만료 분기가 읽은 값과 호출한 사건이 어긋나면 결함이다. 그날의 처리 순서를 모르면 판정을 보류한다.

### 12. 제정 중인 법이 바뀌었다

`game/common/on_actions/00_code_on_actions.txt`의 주석을 대조한다. `on_law_enactment_pass` 시점에는 `currently_enacting_law`를 읽을 수 있다. `on_law_activated`에서는 법이 루트이며 그 링크는 비어 있다. 스크립트로 직접 법을 시행하면 `on_law_enactment_ended`도 건너뛸 수 있다.

일본의 `mod/common/journal_entries/eafp_japan.txt`에서 `je_hanbatsu_oligarchy`가 진행 중일 때 번벌 정치 법률을 바꾼다. 외국의 요구를 거절한 뒤 자발적으로 바꾼 경우와 요구받은 법을 통과시킨 경우를 비교한다. `mod/common/on_actions/japan_code_on_actions.txt`의 `eafp_hanbatsu_on_law_enactment_pass`에서 `eafp_var_hanbatsu_law_lost`가 각각 `flag:enacted`와 `flag:imposed`인지 본다. 외압인데도 자발적 조기 개헌으로 처리해 `hanbatsu_oligarchy_events.15`를 부르면 결함이다. `61b87ab2`의 기록처럼 통과 순간 `imposed_law`가 실제로 남는지는 실행해서 확인한다.

## 참가자와 설치 구성

### 13. AI만 플레이했다

`mod/common/journal_entries/eafp_manchus_and_han.txt`의 `je_manchus_and_han`은 월간 처리에서 `is_ai = yes`일 때 `mod/common/scripted_effects/eafp_manchus_and_han_effects.txt`의 `je_manchus_and_han_ai_effects`를 부른다. `je_manchus_and_han_ai_effects_cooledown_var`가 0 이하이고 `random_list`가 만성 완화를 뽑은 경우를 추적한다.

`chi_manchu_cities_var`가 2단계와 3단계일 때 각각 한 단계 낮아지는지 비교한다. `c2d66727`은 `if`와 `else_if`가 모두 2단계만 검사했다. 3단계에서 만성 완화가 선택돼도 값과 보정치가 그대로 남았다. `fb02ec7e`가 두 번째 비교를 고쳤다. `mod/documentation/effects.log`의 `random_list` 설명에 따라 다른 항목이 뽑힌 판은 이 분기의 검증에서 제외한다.

### 14. 여러 플레이어가 같은 상대에게 요구했다

`game/events/africa_colonial_events_03.txt`의 `africa_colonial_events.51.a`는 상대에게 `africa_colonial_events.52`를 보낸다. 후자의 주석에는 멀티플레이에서 여러 상대가 보낼 수 있어 재사용 대기시간을 두지 않았다고 적혀 있다.

서로 다른 두 발신국이 같은 수신국에 다른 지역을 두고 요구했다고 하자. 하나는 수락하고 하나는 거절한다. 답변 순서를 뒤집어 `african_colony_conflict_sender`와 `african_colony_state_recipient`가 각 사건에 맞는지 본다. 통지나 명분이 다른 발신국 또는 지역으로 가면 결함이다. 여러 번 도착했다는 사실만으로 중복이나 동기화 오류로 보지 않는다.

### 15. 호스트의 DLC 구성이 달라졌다

`mod/documentation/triggers.log`의 `has_dlc_feature`는 호스트가 해당 기능을 갖췄는지 본다. `game/common/journal_entries/journal_entries.md`의 `dlc` 필드는 배지를 지정한다. 저널의 이용 조건은 별도로 확인한다.

`game/common/journal_entries/00_meiji_restoration.txt`의 `je_meiji_main`에서 목표 달성과 군사·경제 조건을 맞춘다. 일반 완료에는 `ep2_content`가 켜졌을 때 `iwakura_mission_finished`, 꺼졌을 때 `completed_je_meiji_diplomacy`가 필요하다. `game/events/meiji_restoration.txt`와 `mod/events/000_eafp_japan_overrides.txt`의 `meiji.1`은 후자의 변수를 외교 저널 없이도 설정하는 경로가 있다. 이 경로까지 살펴도 지원 구성에서 필수 값을 만들 수 없다면 결함이다. 만료로도 `meiji.2`가 뜨므로 기한 전에 일반 완료를 확인한다.

### 16. 바닐라 패치가 덮어쓰기와 충돌했다

`game/common/history/countries/`와 `mod/common/history/countries/` 양쪽의 `jap - japan.txt`처럼 경로가 같아 파일 전체가 교체되는 경우를 찾는다. 경로가 다르면 `REPLACE:`, `INJECT:`, `REPLACE_OR_CREATE:`가 붙은 키뿐 아니라 위의 `meiji.1`처럼 접두사 없이 겹치는 키도 찾는다. 파일 종류별로 무엇이 합쳐지고 어느 필드가 교체되는지 확인한다. 이전 바닐라, 새 바닐라, 모드의 세 버전을 대조한다. 이전 원본이 없으면 새로 생긴 차이라고 단정하지 않는다.

`mod/docs/vanilla_1.15.2_compat.md`의 A1과 `1b7601c7`을 본다. 일본의 `c:JAP` 아래 철과 소화기의 `set_import_tariff_level`이 모드에도 반영됐다. 다음 패치가 추가한 시작 효과가 모드에서 사라지고 의도한 차이도 아니라면 결함이다.

### 17. 지원하는 언어에서 키가 빠졌다

`mod/common/decisions/eafp_debug_decision.txt`의 `kor_reformation_society_complete`는 `when_taken`에서 `kor_reformation_society_complete_tt`를 쓴다. `0fd506f4`의 부모인 `9dfb92c1` 시점의 결정 파일에 있는 호출과 `0fd506f4`에서 추가한 `mod/localization/korean/eafp_debug_l_korean.yml`, `mod/localization/english/eafp_debug_l_english.yml`, `mod/localization/simp_chinese/eafp_debug_l_simp_chinese.yml`의 정의를 비교한다.

해당 언어의 활성 파일, 바닐라 정의와 교체 키를 함께 검색한다. 디버그 조건을 충족한 화면에서 키가 그대로 보이거나 지원 언어에 필요한 정의가 실제로 없으면 결함이다. 모드 폴더에 없다는 사실만으로 판정하면 바닐라 키를 그대로 쓴 버튼도 잘못 잡는다.
