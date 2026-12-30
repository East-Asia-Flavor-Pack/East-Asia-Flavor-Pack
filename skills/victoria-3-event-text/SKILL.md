---
name: victoria-3-event-text
description: Victoria 3 동아시아 플레이버 팩에서 이벤트 한 편의 제목·설명·플레이버·선택지를 쓰거나 고치고 한국어·영어·중국어 간체 번역을 대조할 때 쓰는 victoria-3-event-text 스킬. events/의 title, desc, flavor, option과 localization/의 event localization 키, first_valid와 triggered_desc 분기를 다룬다.
---

# Victoria 3 이벤트 문안

`game/`은 바닐라 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다.

먼저 사용자가 직접 요청한 [글별 배정과 반복 점검](../victoria-3-text-writing/references/split-and-vary.md)을 따른다. **이벤트 ID 하나마다 하위 에이전트 한 명**이 모든 분기와 선택지를 세 언어로 맡는다. 설명의 초점과 플레이버의 장면·형식은 사건에 맞게 달리한다. 같은 절차를 보여 주는 짝 이벤트와 같은 사실을 전하는 조건 분기는 닮아도 된다.

발동 조건·효과·호출부 변경은 [이벤트 스크립트](../victoria-3-event/SKILL.md)에, 저널과 버튼 문안은 [저널 문안](../victoria-3-journal-text/SKILL.md)에 맡긴다. 문구를 위해 변수나 분기를 늘리지 않는다. [기존 구현을 보존하는 원칙](../victoria-3-modding/SKILL.md#required-reuse-existing-systems-and-minimize-new-state)을 따른다.

## 1. 한 창에 들어갈 키부터 모은다

먼저 작업할 `mod/events/`의 이벤트 정의와 같은 기능의 `mod/localization/` 파일을 연다. 기존 인명과 관직명은 같은 기능에 쓰인 표기를 우선한다. 새로 한 벌을 작성할 때는 [한국어 원문 두 벌과 세 언어의 빈 틀](references/event-sets.md)을 곁에 둔다.

| 먼저 볼 바닐라 이벤트 | 한국어 파일 | 확인할 차이 |
|---|---|---|
| `game/events/japan_events/ep2_sakoku_events.txt`의 `ep2_sakoku.2` | `game/localization/korean/ep2_sakoku_l_korean.yml` | 세 통상법을 서로 다른 선택지로 고른다. |
| `game/events/iberia_events/carlist_war_events.txt`의 `carlist_war.1` | `game/localization/korean/ip4_carlist_war_l_korean.yml` | 선택지 하나의 문구가 진영에 따라 바뀐다. |

이벤트 ID를 찾아 닫는 중괄호까지 읽는다. 각 키 옆에 **바깥 필드, 적용 조건, 말하는 쪽, 대입할 대상**을 적는다. 선택지에는 실제로 일어나는 일도 적는다.

- `title`, `desc`, `flavor`, 각 `option`의 `name` 순으로 우변을 옮긴다. `ep2_sakoku.2`에서는 ID에 차례로 `.t`, `.d`, `.f`, `.a`, `.b`, `.c`가 붙는다. 새 키의 순서는 이 예를 따른다. 기존 키는 철자와 대소문자까지 그대로 둔다. 이 순서에 맞추려고 스크립트가 부르지 않는 키를 덧붙이지 않는다.
- `name`이 블록이면 그 안의 `trigger`별 `text`를 모은다. `carlist_war.1`에서 `c:SPA ?= this`는 `.a`, `c:SPC ?= this`는 `.a.spc`다. 두 문구는 한 선택지의 이름이므로 결과도 그 `option`에서 읽는다. `option` 바로 아래의 `trigger`가 서로 다른 선택지를 제한하는 경우와 구별한다.
- `game/gui/eventwindow.gui`에서 선택지 이름은 `[EventOption.GetText]`다. 강조 선택지의 툴팁은 `[EventOption.GetDesc]`를 바로 쓴다. 일반 선택지는 `game/localization/korean/interfaces_l_korean.yml`의 `EVENT_OPTION_TOOLTIP`에서 이름과 구분선 아래에 `[EventOption.GetDesc]`를 붙인다.
- `custom_tooltip`의 키와 `add_modifier` 안의 `name`을 선택지 이름으로 세지 않는다. 예컨대 `game/events/korea_events.txt`의 `korea.1`에서는 `korea.1.a`만 선택지다. `game/localization/korean/content_304_l_korean.yml`에서 그 뒤에 오는 두 키 `yangban_dissolution_tt`와 `KOR_korean_empire_tooltip`은 별도 툴팁이다.

### 접미사만으로 놓치기 쉬운 분기

`first_valid` 안에서 위부터 `triggered_desc`의 조건을 읽는다. 처음 성립한 항목의 `desc`가 어느 자리에 들어가는지는 **바깥 필드**로 결정한다. 설명과 플레이버의 조건은 따로 대조한다.

| 스크립트와 한국어 원문 | 키를 모을 때 주의할 점 |
|---|---|
| `game/events/japan_events/ep2_hokkaido_events.txt`와 `game/localization/korean/ep2_02_l_korean.yml`의 `hokkaido_events.1` | `c:JAP ?= ROOT`이면 `.t`·`.d`, `c:EZO ?= ROOT`이면 `.t_1`·`.d_1`이다. 두 필드에 무조건 적용되는 마지막 항목이 없다. `.f` 키는 공통이지만 그 안에서도 지명이 바뀐다. 선택지는 스크립트에서 `.b`, `.a`, `.c`, `.e` 순이고 한국어 파일에서는 `.a`, `.b`, `.c`, `.e` 순이다. 기존 파일의 줄 순서를 유지하고 선택지 이름과 효과를 키로 맞춘다. `default_option = yes`는 `.a`에 있다. 여기에 `.d`를 선택지로 추가하면 설명 키와 충돌한다. |
| `game/events/japan_events/ep2_meiji_restoration.txt`와 `game/localization/korean/ep2_04_l_korean.yml`의 `ep2_meiji.41` | `ep2_meiji.4`와 `ep2_meiji.41`은 제목으로 `ep2_meiji.4.t`를 함께 쓴다. `has_law = law_type:law_bakufu`, `country_has_former_shogun_in_government = yes`, `country_is_taikunate = yes` 중 하나가 참이면 `.41.d`와 `.41.f`를 쓴다. 마지막 `always = yes` 분기에서는 `.41.d_1`과 `.41.f_1`을 쓴다. |
| `game/events/strike_events.txt`와 `game/localization/korean/content_1_l_korean.yml`의 `strike.2` | 설명과 플레이버는 `strike.2.desc`와 `strike.2.flavor`다. `.d`와 `.f`는 근로자 보호법과 사회 보장 제도에 관한 **선택지**다. 같은 한국어 파일에 `strike.4.c`가 있어도 `strike.4`의 선택지는 `.a`와 `.b`뿐이다. |

한 필드가 여러 조각으로 이어질 수도 있다. `game/events/oscar_wilde.txt`의 `oscar_wilde_events.1`은 `flavor` 안에 `first_valid`를 둔다. 첫 조건이 맞으면 `.flavor_wilde`를 쓴다. 그 아래의 `desc = oscar_wilde_events.1.flavor_author`는 `triggered_desc`로 감싸지 않은 기본 문구다. `first_valid` 바깥의 `desc = oscar_wilde_events.1.flavor_quote`는 두 경우에 공통으로 이어진다. `game/localization/korean/content_101_l_korean.yml`에서 앞 조각은 인용을 열고 `\n\n`으로 끝나며 뒷조각이 인용을 닫는다. 한 키씩 따옴표를 닫으면 인용이 중간에서 끊긴다.

## 2. 결정할 일과 이미 일어난 일을 가른다

각 `option`을 읽고 `immediate`와 `after`가 있으면 함께 대조한다. 선택 결과를 가리고도 무슨 일이 일어났는지 설명할 수 있어야 한다.

1. **설명**에서는 이미 내린 결정과 아직 진행 중인 일을 구별한다. `ep2_sakoku.2.d`에서 막부가 결정한 것은 쇄국의 종료를 밀어붙이는 일이다. 여기서 자유무역 채택까지 확정하면 다른 두 선택지와 어긋난다.
2. **선택지**를 나란히 쓴다. `.a`·`.b`·`.c`가 각각 어떤 법을 택하는지 `GetLawType`의 인수와 `activate_law`의 법 이름으로 대조한다. `.b`의 `free_trade_ig`와 `.c`의 `protectionism_ig`에는 각각 존재 조건이 있다. 다른 문구가 빠져도 행동이 분명하게 읽혀야 한다. 보정치와 기간을 한 줄에 나열할 필요는 없다.
3. **플레이버**에는 설명에서 알 수 없던 장면이나 목소리를 담는다. `ep2_sakoku.2.f`에서 상인들이 다음 정책을 캐묻지만 관료도 답을 모른다. 관료는 ‘저도 잘 모르겠습니다.’처럼 상인들에게 높임말을 쓴다. `carlist_war.1`에서는 수도 진격을 설명에 맡긴다. 플레이버에서 병사는 탄띠에 다섯 발이 남은 것을 보고 적에게는 네 발뿐이기를 바란다.
4. **제목**은 설명과 함께 읽어 사건을 알아볼 짧은 말로 줄인다. ‘자물쇠 따기’처럼 명사구에는 마침표를 붙이지 않는다. 사건의 충격을 앞세운 `strike.1.t`의 ‘파업!’처럼 부호가 뜻을 더할 때는 남긴다.

선택의 성격에 맞게 어미를 고른다. `strike.2.d`가 ‘통과를 약속한다.’로 끝나는 까닭은 이 선택지가 `strike_promised_worker_protections`를 설정하기 때문이다. 당장 법이 통과된다고 쓰지 않는다. `carlist_war.1`은 진영에 맞는 외침으로 끝난다. `korea.1.a`의 ‘찬란하고도 영광스럽기 그지없는 날이다.’는 이미 선포한 건국을 기리는 반응이다. 세 경우 모두 결과가 성립하는 시점과 화자를 보존한다.

다른 화자가 필요하면 [한국어 이벤트 사례](../victoria-3-text-writing/references/vanilla-korean-events.md)와 [플레이버의 형식과 효과](../victoria-3-text-writing/references/vanilla-korean-flavor.md)를 본다. 두 자료의 예시는 1.15.2 기준이다. [화자별 어미와 사료 인용 원칙](../victoria-3-text-writing/references/writing-style.md)을 적용하되 키와 조건은 설치본에서 다시 읽는다.

## 3. 한국어 길이를 가늠한다

1.15.3의 `game/events/` 아래 `.txt` 348개에서 주석을 제외하고 위 네 자리에 직접 연결된 키를 모았다. 중첩된 `desc`와 조건부 `name`의 `text`를 포함한다. 같은 자리에 재사용한 키는 한 번만 센다. `game/localization/korean/`의 값에서 바깥 따옴표와 뒤의 주석을 빼고 공백·문장 부호·서식·대괄호 식은 그대로 세었다. `\n`도 두 글자다.

| 자리 | 고유 키 수 | 중앙값 | 가운데 50% | 최솟값~최댓값 | 원문 끝이나 본문에서 확인한 표기 |
|---|---:|---:|---:|---:|---|
| 제목 | 2,363 | 7자 | 6~11자 | 2~199자 | `!`로 끝난 키 40개, `?` 16개 |
| 설명 | 2,524 | 168자 | 122~222자 | 19~683자 | 마지막 두 글자가 `다.`인 키 2,433개 |
| 플레이버 | 2,418 | 201자 | 141~280자 | 12~918자 | `\"`를 포함한 키 1,761개, `\n\n`을 포함한 키 1,140개 |
| 선택지 | 5,145 | 23자 | 17~37자 | 2~226자 | `한다.`로 끝난 키 904개, `!` 678개 |

**화면 폭은 대입한 뒤 확인한다.** `ep2_sakoku.2.b`의 원문은 91자다. 화면에서는 두 대괄호 식이 법명과 국명으로 바뀐다. 집계에는 19자짜리 디버그용 설명 `ep2_meiji.1000.d`와 `game/events/test_events.txt`의 `test.120`에 있는 `name = "CANCEL"`도 들어 있다. `game/localization/korean/diplomacy_l_korean.yml`의 `CANCEL`은 두 글자인 ‘취소’다. 또 `game/events/fascism_events.txt`의 `fascism_events.8`은 `flavor`에 `random_valid`를 여러 번 쓴다. `game/localization/korean/content_104_l_korean.yml`의 12자짜리 `third_line_rhyme_b_1`은 그중 한 줄이다. 최솟값과 최댓값을 완성 문안의 길이 제한으로 쓰지 않는다.

## 4. 이름과 조사를 실제 값으로 읽는다

- **주체와 대상**을 가른다. `korea.1.d`에서 건국을 선포하는 사람은 황제다. `[ROOT.GetCountry.GetName]`은 끝나는 시대의 국명이다. `immediate`의 `ruler`에서 `save_scope_as = korea_emperor_scope`로 저장한 인물의 이름은 `[SCOPE.sCharacter('korea_emperor_scope').GetFullName]`으로 표시한다. `carlist_war.1.d`의 `capital_scope`는 `c:SPA.capital`에서 저장한다. `sState` 뒤의 `GetStateRegion.GetCityHubName`까지 보존해야 수도의 도시 이름을 가리킨다.
- **조건마다 대상이 있는지** 확인한다. `ep2_meiji.3`의 첫 설명은 `ROOT`를 구속하는 조약에 `trade_privilege`, `foreign_investment_rights`, `law_commitment` 중 하나가 있을 때 쓰인다. `immediate`도 같은 조건으로 조약을 찾아 `relevant_treaty_scope`로 저장한다. 두 설명 중 `.3.d`만 `[SCOPE.sTreaty('relevant_treaty_scope').GetName]`을 쓴다. 기본 분기 `.3.d2`에 이를 복사하면 조약이 없는 경우에 이름을 요구하게 된다. 대상이 불명확하면 호출부까지 찾고, 끝내 확인하지 못한 스코프는 보고한다.
- **한 키 안의 조건**도 살핀다. `game/common/journal_entries/07_hokkaido.txt`의 `je_taming_the_north`는 `immediate`에서 조건에 따라 `japan_scope`를 저장하고 `hokkaido_events.1`을 부른다. `hokkaido_events.1.f`의 `SelectLocalization`은 `SCOPE.sCountry('japan_scope').IsValid`가 참이면 일본의 수도명을 쓴다. 그 외에는 `game/localization/korean/hub_names_l_korean.yml`의 `HUB_NAME_STATE_KANTO_city`인 ‘에도’를 쓴다. 번역문에 ‘에도’를 고정하면 수도가 바뀌어도 옛 이름이 남는다.
- **조사는 이름이나 닫는 서식 바로 뒤에 붙인다.** 위 한국어 문안에서 `(은)는` 824회, `(이)가` 808회, `(을)를` 467회, `(와)과` 256회, `(으)로` 96회를 확인했다.
  - 앞의 세 쌍은 받침이 있을 때의 형태를 괄호 안에 먼저 쓴다. `을(를)`처럼 뒤집지 않는다. `ep2_meiji.3.d`의 `(와)과`는 ‘와’가 괄호 안에 온다. `game/localization/korean/canals_l_korean.yml`의 `canal_events.100.d`에는 `(으)로부터`가 쓰인다.
  - `hokkaido_events.1.d_1`에서는 `[ROOT.GetCountry.GetName]` 뒤에 `(이)가`가 붙는다. `game/common/dynamic_country_names/00_dynamic_country_names.txt`의 `EZO`와 `game/localization/korean/countries_l_korean.yml`의 `dyn_c_ezo_government`, `dyn_c_ezo_republic`을 대조한다. 두 이름을 넣어 ‘에조 정부가’와 ‘에조 공화국이’로 읽어 본다. `ep2_sakoku.3.d`의 선박명은 `#italic [SCOPE.sCharacter('morrison_incident_country_namesake').GetLastNameNoFormatting]#!(은)는`이다. 강조를 닫아야 조사까지 기울지 않는다.
  - `ep2_sakoku.2.b`의 `[GetLawType('law_free_trade').GetName]이`처럼 대입값이 ‘자유무역’으로 고정된 자리에는 조사를 그대로 쓴다.

## 5. 주관 에이전트가 언어별 파일에 옮긴다

같은 주제의 파일부터 고친다. 예컨대 `mod/events/eafp_ryukyu_events.txt`의 `eafp_ryukyu.3`은 다음 세 파일에 있다. 새 모드 고유 이름에는 `eafp_`를 붙인다. 이미 연결된 바닐라 키나 기존 이름은 유지한다. 바닐라 문구를 덮어쓸 때는 [언어별 `localization/<언어>/replace/`](../victoria-3-modding/references/file-map.md)에 같은 키를 쓴다.

| 파일 | 첫 줄 |
|---|---|
| `mod/localization/korean/eafp_ryukyu_l_korean.yml` | `l_korean:` |
| `mod/localization/english/eafp_ryukyu_l_english.yml` | `l_english:` |
| `mod/localization/simp_chinese/eafp_ryukyu_l_simp_chinese.yml` | `l_simp_chinese:` |

파일 이름은 주제명에 `_l_korean.yml`, `_l_english.yml`, `_l_simp_chinese.yml`을 붙인다. 이 세 파일처럼 키 앞에 공백 한 칸을 두고 `키: "값"`을 한 줄에 쓴다. 기존 파일에 이어 쓸 때는 헤더를 되풀이하지 않는다. UTF-8 BOM과 CRLF로 저장한다.

**콜론 뒤 숫자는 현지화 버전이다.** 현지화 줄에서 콜론 앞부분이 스크립트가 참조하는 키다. 위 고유 키 12,450개를 세 언어에서 대조했다. 한국어와 중국어 간체는 전부 숫자가 없다. 영어는 숫자 없음 11,977개, `:0` 426개, `:1` 45개, `:2` 2개다. `game/events/canal_events.txt`의 `canal_events.100.d`를 찾으면 `game/localization/english/canals_l_english.yml`은 `:0`, `game/localization/korean/canals_l_korean.yml`은 `:`만 쓴다. 모드에는 `mod/localization/korean/eafp_chinese_interregnum_l_korean.yml`의 `warlord_china_events.102.t:0`도 있다. 기존 숫자를 보존하고 새 줄은 주변 표기를 따른다.

세 언어 모두 바깥은 `"`로 감싼다. 한국어 대사는 `\"`, 한 줄 바꿈은 `\n`, 발화나 장면이 바뀌는 문단은 `\n\n`으로 쓴다. `ep2_sakoku.2.f`는 `game/localization/english/ep2_sakoku_l_english.yml`에서 안쪽에도 그대로 `"`를 쓰고, `game/localization/simp_chinese/ep2_sakoku_l_simp_chinese.yml`에서는 `“…”`를 쓴다. 언어별 문장 부호와 새 영문 대사의 처리에는 [현지화 구문](../victoria-3-text-writing/references/localization-syntax.md)을 따른다. 화면에 문자 `[`를 그대로 보일 때만 `\[`로 쓴다.

## 6. 끝내기 전에 대조한다

저장소 뿌리에서 다음 예를 실행한다. `rg`가 없는 셸에서는 에이전트의 검색 도구로 같은 패턴을 찾는다. 작업할 때는 이벤트 ID와 검색할 키를 1단계에서 모은 목록으로 바꾼다. 다른 이벤트에서 가져온 키와 조건별 키는 전체 이름으로 따로 찾는다.

```powershell
rg -n '^\s*eafp_ryukyu\.3\s*=' events -g '*.txt'
rg -n '^\s*eafp_ryukyu\.3\.(t|d|f|a):[0-9]*\s+\x22' localization/korean localization/english localization/simp_chinese -g '*.yml'
```

- 이 예의 첫 검색은 이벤트 정의 한 곳, 둘째는 언어별 네 키가 한 번씩 총 12줄이다. 합계가 맞아도 한 언어에서 같은 키가 두 번 나오거나 빈 값이 남으면 고친다. `.disable` 파일의 문구는 세지 않는다.
- 분기마다 제목부터 선택지까지 이어 읽는다. 세 언어에서 결정 주체와 시점, 선택지별 결과가 같아야 한다. 대괄호 식, `$SPA$` 같은 참조, 서식의 짝과 횟수를 대조한다. 번역 중 어순은 바뀌어도 법 이름과 선택지의 대응은 남아야 한다.
- [문안 전달 지침](../victoria-3-text-writing/SKILL.md#delivery)에 따라 초안이면 언어별 키 전체를, 적용했다면 고친 키와 확인하지 못한 분기를 알린다. 실제 창에서 이름·조사·줄바꿈·선택지 잘림과 `error.log`의 현지화 오류를 확인하는 일은 [런타임 검증](../victoria-3-runtime-qa/SKILL.md)에 맡긴다.
