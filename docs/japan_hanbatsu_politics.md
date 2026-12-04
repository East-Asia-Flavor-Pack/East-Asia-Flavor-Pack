# 「번벌 정치」 저널 계획

> 브랜치: `main`
> 참고 원형: 바닐라 러시아 혁명 `je_russian_revolution` → 임시정부 `je_russia_provisional_government` → 러시아 내전 `je_russia_civil_war` (DLC `dlc019`)
> 수정·추가 대상: 일본(JAP) 유신 이후 콘텐츠. 새 저널 `je_hanbatsu_oligarchy` 「번벌 정치」
> 상태: **계획**

---

## 한눈에 보기

메이지 유신이 끝나면 일본은 지금도 과도 법률 **번벌 정치**(`law_hanbatsu_oligarchy`)를 받는다. 하지만 이 법률을 다루는 저널이 없어서, 법률은 보이지 않는 채로 남아 있다가 플레이어가 다른 법률을 시행하면 그냥 사라진다. 빈 껍데기 이벤트 `hanbatsu_oligarchy_events.1` 「마지막 원로의 죽음」도 아무 데서도 부르지 않는다.

이 계획은 바닐라 러시아 혁명 콘텐츠의 **"옛 체제가 무너진 뒤 들어선 과도 정부가 자리를 잡느냐, 내전으로 무너지느냐"** 구조를 가져와, 유신 정부가 번벌 과두정에서 **헌법 체제로 넘어가는 과정**을 저널 하나로 만든다.

| 구분 | 바닐라 러시아 | 일본 번벌 정치 |
|---|---|---|
| 옛 체제 붕괴 | `je_russian_revolution` 러시아 혁명 | 기존 `je_meiji_restoration` 메이지 유신 (모드가 `REPLACE`로 덮어씀) |
| 과도 정부 저널 | `je_russia_provisional_government` 임시정부 | **신규** `je_hanbatsu_oligarchy` 번벌 정치 |
| 시작 | 혁명 결말 → `ip5_revolutions.1` 이 법률을 바꾸고 저널 추가 | 유신 「황실 승리」 결말에서 저널 추가. 법률은 이미 `ep2_meiji.6`·`.7`에서 번벌 정치로 바뀌어 있다 |
| 정부의 정체성 | 자유주의·사회주의·보수주의 중 하나 (`provisional_government_identity`) | 고정: 삿초(薩長) 번벌. 대신 **원로(元老)** 인물과 **삿초 균형**이 그 자리를 맡는다 |
| 주된 반대 세력 | 혁명 시점에 이념 하나로 고정 (`provisional_government_opposition_ideology`) | **불평사족**(보수)과 **자유민권**(자유) 가운데 지지가 더 큰 쪽을 매달 다시 고름. 변수 없음 |
| 진행 막대 | `je_rus_prov_gov_bar` 안정 0~60 | `eafp_progress_bar_hanbatsu` 「유신 정부의 기반」 0~100 |
| 버튼 | 없음 | 「사족 수산」, 「국회 개설 칙유」, 「보안 조례」 |
| 성공 | 정당성 75 + 혁명 없음 + 막대 가득 → 정권 안정 | 위 조건 + **국회 개설 칙유** → 「대일본제국 헌법」 반포 이벤트. 번벌 정치를 재산·납세 선거로 바꿈 |
| 대체 성공 | 10년 생존 | **원로가 모두 세상을 떠남** (또는 30년 경과) → 「마지막 원로의 죽음」(기존 빈 이벤트를 채움) |
| 실패 | 혁명 외교전 시작 → 러시아 내전 저널로 넘어감 | 헌법 없이 번벌 정치 법률을 잃음 (혁명 승리 또는 다른 법률 시행) → 「번벌의 몰락」 |
| 내전 | 별도 국제 저널 + 군벌 생성 | 별도 저널 없음. 불평사족 혁명이 시작되면 **세이난 전쟁** 이벤트로 이름을 붙이고, 진압하면 막대 보너스 |
| 민족 자치 | `rus_prov_gov.3`, `rcw.101` | 가져오지 않음. 류큐는 이미 `eafp_ryukyu` 이벤트가 다룬다 |

---

## 1. 바닐라 원형 분석

### 1.1 흐름

```mermaid
flowchart TD
    REV["je_russian_revolution<br/>매달 보수·자유·사회 정렬값 누적<br/>혁명 지도자 지정"] -- "수도 반란 + 혁명 내전 진행 75%" --> OUT["결말 효과<br/>정체성·반대 이념 변수 설정<br/>반란 IG를 집권 연합으로"]
    OUT --> E1["ip5_revolutions.1<br/>대통령제·보통선거 등 법률 강제<br/>차르를 void로"]
    E1 --> PG["je_russia_provisional_government<br/>막대 0~60"]
    PG -- "정당성 75 + 혁명 없음 + 막대 60<br/>또는 10년" --> OK["rus_prov_gov.1<br/>정권 안정 (정당성 +10)"]
    PG -- "혁명 외교전 시작" --> CW["je_russia_civil_war<br/>군벌 생성 rcw.100"]
```

### 1.2 `je_russian_revolution` (`08_the_revolution.txt`)

| 요소 | 바닐라 구현 | 번벌 정치에서 |
|---|---|---|
| 정렬값 | `rus_gov_con/lib/soc` 변수 3개를 매달 `russian_*_monthly_change`(통치자 이념, 운동 지지)만큼 누적 | 가져오지 않는다. 정부 성격은 번벌로 고정이고, 그 안의 갈래는 **삿초 균형**(3.4절)이 맡는다. 균형은 원로 인물로 바로 계산하므로 누적 변수가 없다 |
| 혁명 지도자 | `designate_russian_revolution_leader`: 반대 이념에 맞는 정치인·선동가를 `var:russian_revolution_leader`로 지정 | **원로 지정**(3.3절)으로 바꾼다. 한 명이 아니라 여러 명이고, 역사 인물 템플릿을 먼저 쓴다 |
| 반대 세력 모디파이어 | 반대 이념 운동 중 지지 1위에 `russian_government_popular_opposition` | 3.6절 「반번벌 여론」으로 그대로 가져온다 |
| 결말 효과 | 반란 IG를 집권 연합으로, 혁명 내전 진행 크게 감소 | 유신 결말이 이미 처리한다. 손대지 않는다 |

### 1.3 `je_russia_provisional_government` (`08_russia_provisional_government.txt`)

| 요소 | 바닐라 구현 | 번벌 정치에서 |
|---|---|---|
| `immediate` | 영토 스냅샷, 소개 이벤트 `rus_prov_gov.2`, 민족 자치 `rcw.101` | 원로 지정 + 불평사족 운동 생성 + 소개 이벤트 `hanbatsu_oligarchy_events.2` |
| 막대 | `default_green`, 0~60. 정당성 ≥75 +2 / <50 −1 / 혁명 낮음 −1 / 혁명 중 이상 −2 | 그대로 가져오고 일본 고유 요인(삿초 균형, 반대 운동 선동)을 더한다. 최대치는 100 (3.5절) |
| 월간 처리 | 매달 반대 이념 1위 운동에 `provisional_government_popular_opposition`을 옮겨 붙임 | 같은 방식. 단 반대 이념을 변수로 고정하지 않고 매달 지지가 큰 쪽을 고른다 |
| `status_desc` | 정당성 높음/낮음, 혁명 여부 | 정당성, **삿초 균형**, **주된 반대 세력**, 내란 여부 |
| 성공 | `rus_prov_gov_stabilized_effect`: 이벤트, 충성파 +20%(러시아 문화), `rus_prov_gov_success_mod`(정당성 +10) | 헌법 반포 이벤트에서 법률 교체 + 같은 성격의 보상 모디파이어 |
| 대체 성공 | `journal_entry_age >= 3650` | 원로 전원 사망 또는 `journal_entry_age >= 10950` |
| 실패 | `dp_revolution` 시작 → 종속국 독립, 군벌 생성 | 내전 시작은 실패가 아니다. 법률을 헌법 없이 잃었을 때만 실패 (3.8절) |
| 핀 고정 | `should_be_pinned_by_default_*` | 그대로 |

### 1.4 가져오지 않는 것

- **러시아 내전 국제 저널**과 군벌 분할: 일본사의 사족 반란은 국지전이었고, 바닐라 혁명 내전으로 충분하다.
- **혁명 직후 법률 강제 교체**(`ip5_revolutions.1`): 번벌 정치 법률은 이미 유신 중에 시행된다.
- **정렬값 변수 3개**: 3.4절처럼 인물에서 바로 계산한다.

---

## 2. 기존 일본 콘텐츠와의 관계

| 기존 요소 | 위치 | 이 저널에서의 쓰임 |
|---|---|---|
| `law_hanbatsu_oligarchy` 번벌 정치 | `common/laws/eafp_distribution_of_power.txt:5` | 저널의 중심. 이 법률이 있는 동안 저널이 돈다. 효과는 그대로 둔다 |
| `ep2_meiji.6`·`ep2_meiji.7` | `events/000_eafp_japan_overrides.txt:780`, `:3980` | 법률을 시행하는 곳. 손대지 않는다 |
| `je_meiji_restoration` 황실 승리 결말 | `common/journal_entries/eafp_00_meiji_restoration.txt:300` | **여기서 저널을 추가한다** (러시아 `ip5_revolutions.1`의 `add_journal_entry`에 해당) |
| 바닐라 `je_meiji_main` (유신 개혁) | 황실 승리 결말의 `japan_display_add_meiji_reforms` | 완료 이벤트 `meiji.2`가 나면 막대 +15. 손대지 않고 저널 월간 처리에서 `has_variable = completed_je_meiji_*`로 확인할지, `meiji.2`를 덮어쓸지는 9절에서 정한다 |
| `je_seikanron` 정한론 | `common/journal_entries/eafp_japan.txt:1102` | 정한론이 진행 중이면 「메이지 6년 정변」(`.4`)이 뜰 수 있다. 정한파 원로가 하야해 불평사족 운동으로 간다 |
| `je_liberty_civil_right_movement` 자유민권운동 / `eafp_movement_liberty_civil_right` | `eafp_japan.txt:948`, `zz_eafp_ideological_movements.txt:300` | 자유 쪽 **반대 세력**. 「국회 개설 칙유」와 「보안 조례」의 대상 |
| `hanbatsu_oligarchy_events.1` 마지막 원로의 죽음 (빈 이벤트) | `events/eafp_jap_events/eafp_hanbatsu_oligarchy_events.txt:3` | 대체 성공과 헌법 이후 마지막 원로 사망에서 부른다. 현지화는 이미 있다 |
| `ig_landowners` → `ig_kazoku` 화족 | 황실 승리 결말 | 그대로. 원로 후보 IG 가운데 하나 |
| 이벤트 그림 `meiji_six_coup.png`, `seinan_war.png`, `kyushu_ickki.png` | `gfx/event_pictures/japan/` | 아직 아무 데서도 쓰지 않는다. `.4`, `.5`, `.9`에 쓴다 |
| 이벤트 번호 규칙 | `events/eafp_jap_events/eafp_japan.txt:5` | 번벌 정치는 이미 자기 이름공간 `hanbatsu_oligarchy_events`가 있으므로 거기에 이어 붙인다 |

---

## 3. 저널 설계: `je_hanbatsu_oligarchy` 번벌 정치

### 3.1 흐름

```mermaid
flowchart TD
    MR["je_meiji_restoration<br/>황실 승리"] -- "번벌 정치 법률 유지 중" --> JE["je_hanbatsu_oligarchy<br/>원로 지정 · 불평사족 운동 생성<br/>소개 이벤트 .2"]
    JE --> BAR["유신 정부의 기반 (0~100)"]
    JE --> OPP["매달: 불평사족·자유민권 중<br/>지지가 큰 쪽에 반번벌 여론"]
    JE --> BTN["버튼: 사족 수산 / 국회 개설 칙유 / 보안 조례"]
    OPP -- "불평사족 혁명 시작" --> SEINAN[".5 세이난 전쟁"]
    SEINAN -- "정부 승리" --> WIN[".10 사족의 시대가 끝나다<br/>막대 +20"]
    BAR -- "막대 100 + 정당성 75<br/>+ 혁명 없음 + 칙유" --> KENPO[".3 대일본제국 헌법<br/>재산·납세 선거로"]
    JE -- "원로 전원 사망 또는 30년" --> GENRO[".1 마지막 원로의 죽음<br/>과두정으로"]
    JE -- "헌법 없이 법률 상실" --> FALL[".8 번벌의 몰락"]
    KENPO --> POST["원로 정치 모디파이어<br/>마지막 원로가 죽으면 .1"]
```

### 3.2 활성화

- **추가 위치**: `je_meiji_restoration` 황실 승리 결말 `effect`에 다음을 더한다.
  ```txt
  if = {
      limit = { has_law = law_type:law_hanbatsu_oligarchy }
      add_journal_entry = { type = je_hanbatsu_oligarchy }
  }
  ```
  막부 승리와 군주제 상실(무효) 결말에서는 추가하지 않는다.
- **디버그**: `common/decisions/eafp_debug_decision.txt:99`에서 법률을 켜는 곳에도 같은 줄을 더해 시험할 수 있게 한다.
- `is_shown_in_lobby`·`is_shown_when_inactive`: 자유민권운동처럼 `c:JAP ?= THIS`. 비활성 표시는 `has_variable = japan_restoration_complete`이고 `has_law = law_type:law_hanbatsu_oligarchy`일 때만.
- `can_revolution_inherit = yes` (혁명이 이겼을 때 실패 결말이 뜨도록. 9절 검증 항목).
- `group = je_group_historical_content`, `weight = 5000`, 핀 고정 두 줄은 바닐라와 같다.

### 3.3 원로(元老)

러시아 혁명의 「혁명 지도자」 한 명 대신, 번벌 정부를 움직이는 **원로 여러 명**을 둔다. 원로는 **인물 변수 `eafp_genro_han`**(값 `flag:satsuma` / `flag:choshu` / `flag:kuge`) 하나로 표시한다. 국가 쪽 목록 변수는 두지 않는다. `any_scope_character = { has_variable = eafp_genro_han }`로 바로 셀 수 있고, 죽은 인물은 저절로 빠진다.

**지정 (저널 `immediate`)**

1. 역사 인물 템플릿을 아직 쓰지 않았으면(`is_template_used = no`) 만들고 원로로 지정한다.

   | 번 | 인물 | 템플릿 | 비고 |
   |---|---|---|---|
   | 사쓰마 | 오쿠보 도시미치 | **신규** `eafp_jap_okubo_toshimichi` | 기오이자카의 변(`.6`) 대상 |
   | 사쓰마 | 사이고 다카모리 | 바닐라 `agitator_saigo_takamori` | 정치인 역할을 더해 원로로. 메이지 6년 정변(`.4`)에서 하야 |
   | 사쓰마 | 마쓰카타 마사요시 | 바닐라 `JAP_matsukata_masayoshi` | |
   | 사쓰마 | 구로다 기요타카 | **신규** `eafp_jap_kuroda_kiyotaka` | 모드에 있는 `eafp_jap_kuroda_*`는 후쿠오카 다이묘라 별개 |
   | 조슈 | 기도 다카요시 | **신규** `eafp_jap_kido_takayoshi` | |
   | 조슈 | 이토 히로부미 | 바닐라 `JAP_ito_hirobumi` | |
   | 조슈 | 야마가타 아리토모 | 바닐라 `JAP_yamagata_aritomo` | |
   | 조슈 | 이노우에 가오루 | 바닐라 `JAP_inoue_kaoru` | |
   | 공가 | 이와쿠라 도모미 | 바닐라 `JAP_iwakura_tomomi` | `flag:kuge`. 삿초 균형에 넣지 않는다 |

   바닐라 템플릿은 `interest_group_leader_usage`로 IG 지도자 풀에 들어가 있으므로, 이미 쓰였으면 건너뛴다. 이미 살아 있는 같은 템플릿 인물이 있으면(`has_template`) 그 인물에게 변수만 붙인다.
2. 역사 인물로 사쓰마·조슈가 각각 두 명이 안 되면, 바닐라 `designate_russian_revolution_leader`처럼 집권 IG(`ig_armed_forces`, `ig_kazoku`(=`ig_landowners`), `ig_industrialists`)의 정치인 가운데 `character_is_valid_for_events = yes`인 사람을 이념(권위주의·근대화·전통주의)으로 골라 모자란 번에 채운다.

**원로가 아니게 되는 경우**

- 죽음: 저절로 빠진다.
- 하야: 메이지 6년 정변(`.4`), 메이지 14년 정변(`.7`의 선택지)에서 `remove_variable = eafp_genro_han`.
- 실패 결말: 모든 원로의 변수를 지운다.

**원로 사망 알림**: `on_character_death`(`japan_code_on_actions.txt`)에서 `has_variable = eafp_genro_han`인 인물이 죽으면 소유국에 알림 이벤트(`.11`)를 보낸다. 그가 마지막 원로이고 소유국에 저널이 없으면(헌법 이후) `.1`을 보낸다. 저널이 있는 동안은 결말(3.8절)이 `.1`을 맡는다.

### 3.4 삿초 균형

러시아의 보수·자유·사회 정렬 대신, **집권 IG 안에 있는 사쓰마·조슈 원로 수**로 정부 성격을 보여 준다. 변수 없이 매번 계산한다.

| 상태 | 판정 | 효과 |
|---|---|---|
| 균형 | 사쓰마·조슈 원로가 각각 1명 이상 집권 IG 소속 | 막대 +1/월 |
| 사쓰마 우세 | 집권 IG의 사쓰마 원로 > 조슈 원로 (조슈 0명 아님) | `status_desc`만. 해군 쪽 이벤트 가중치 |
| 조슈 우세 | 반대 | `status_desc`만. 육군·관료 쪽 이벤트 가중치 |
| 붕괴 | 사쓰마나 조슈 원로가 한 명도 살아 있지 않음 | 막대 −1/월 |

판정은 scripted trigger `eafp_hanbatsu_satcho_balanced`, `eafp_hanbatsu_satcho_broken` 두 개로 만든다. 각각 막대 조건과 `status_desc` 두 곳에서 쓰므로 helper로 뽑을 근거가 있다. 「우세」 두 가지는 `status_desc` 한 곳에서만 쓰므로 인라인으로 둔다.

### 3.5 진행 막대: `eafp_progress_bar_hanbatsu` 「유신 정부의 기반」

`common/scripted_progress_bars/eafp_bakuhantaisei_progress_bars.txt`에 더한다. `default_green = yes`, `start_value = 0`, `min_value = 0`, `max_value = 100`.

| 매달 | 조건 | 원형 |
|---|---|---|
| +2 | 정당성 ≥ 75 | 바닐라 그대로 |
| +1 | 삿초 균형 (3.4절) | 신규 |
| −1 | 정당성 < 50 | 바닐라 그대로 |
| −1 | 삿초 붕괴 | 신규 |
| −1 | 불평사족 또는 자유민권 운동의 급진성 ≥ `define:NPolitics\|RADICALISM_AGITATING_THRESHOLD` | 신규 (러시아 혁명 `possible`의 기준을 빌림) |
| −1 | 혁명 내전 진행 낮음 | 바닐라 그대로 |
| −2 | 혁명 내전 진행 중 이상 | 바닐라 그대로 |

| 한 번 | 출처 |
|---|---|
| +15 | 바닐라 유신 개혁 완료 (`meiji.2`) |
| +20 | 세이난 전쟁 진압 (`.10`) |
| +10 / −10 | 국회 개설 칙유 (`.7` 선택지에 따라) |
| +5 | 보안 조례 |
| −5 | 사족 반란 (`.9`) |

`desc` 현지화는 바닐라 방식으로 현재 값을 보여 준다. `기반: #v [JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)|0]/100#!`

가장 좋은 경우 월 +3이므로 막대만으로는 3년이 걸리고, 칙유 조건과 사족 반란을 생각하면 대략 1870년대 말~1880년대 말에 헌법이 나온다. 역사(1889년)와 비슷하게 맞추는 것이 목표이고, 수치는 시험하며 고친다.

### 3.6 반대 세력과 「반번벌 여론」

바닐라 `on_monthly_pulse`의 `provisional_government_popular_opposition` 처리를 그대로 가져오되, 반대 이념을 변수로 고정하지 않는다.

1. 매달 기존 「반번벌 여론」(`eafp_modi_hanbatsu_opposition`)을 모든 운동에서 지운다.
2. 불평사족 운동과 자유민권 운동 가운데 `political_movement_support`가 큰 쪽 하나에 붙인다.

| 반대 세력 | 운동 | 비고 |
|---|---|---|
| 불평사족(不平士族) | **신규** `eafp_movement_fuhei_shizoku` | 보수. `ideology_reactionary_movement`. 저널 `immediate`에서 `create_political_movement`로 만든다 (유신 결말이 `movement_modernizer`를 만드는 방식과 같다). 혁명을 일으키면 세이난 전쟁이 된다 |
| 자유민권 | 기존 `eafp_movement_liberty_civil_right` | 자유. 기존 저널 `je_liberty_civil_right_movement`는 그대로 따로 돈다 |

`eafp_modi_hanbatsu_opposition`은 바닐라 `provisional_government_popular_opposition`과 같은 값(`political_movement_pop_attraction_mult = 0.5`)으로 시작한다. 바닐라 키를 다시 쓰지 않는 이유는 현지화가 러시아 임시정부 문구이기 때문이다.

불평사족 운동의 `creation_trigger`는 `has_journal_entry = je_hanbatsu_oligarchy`로 막아, 저널 밖에서 저절로 생기지 않게 한다. 지지 계층은 막번체제 해체 뒤 남는 귀족·장교 계층으로 정하되, 구현 때 `edo_system` 해체 이후 실제 직업 구성을 보고 정한다.

### 3.7 버튼

러시아 임시정부에는 버튼이 없다. 번벌 정부가 실제로 쓴 수단 세 가지를 더한다. 쿨다운은 변수 대신 **시간제 모디파이어 자체**로 건다 (`NOT = { has_modifier = ... }`).

| 버튼 | `possible` | 효과 |
|---|---|---|
| 「사족 수산」(士族授産) `eafp_hanbatsu_button_shizoku_jusan` | 불평사족 운동이 있음, 모디파이어 없음 | 2년짜리 `eafp_modi_shizoku_jusan`(정부 지출 증가). 불평사족 운동에 급진성 감소 모디파이어 |
| 「국회 개설 칙유」(国会開設の勅諭) `eafp_hanbatsu_button_kokkai_chokuyu` | 막대 ≥ 40, 자유민권 운동이 있음, 아직 반포하지 않음 | `.7` 「메이지 14년 정변」을 띄운다. 어느 선택지든 `eafp_var_kokkai_chokuyu`를 남긴다 |
| 「보안 조례」(保安条例) `eafp_hanbatsu_button_hoan_jorei` | 칙유 반포 후, 자유민권 급진성 ≥ 선동 기준, 모디파이어 없음 | 2년짜리 `eafp_modi_hoan_jorei`(권위 비용, 자유주의 IG 지지 감소). 자유민권 운동 급진성 감소, 막대 +5 |

### 3.8 결말

| 순서 | 결말 | 조건 | 효과 |
|---|---|---|---|
| 1 | **헌법 반포** (`gold_positive`) | 막대 100, 정당성 ≥ 75, 혁명 내전 없음, `has_variable = eafp_var_kokkai_chokuyu` | `.3` 「대일본제국 헌법」. `eafp_var_kokkai_chokuyu` 정리 |
| 2 | **원로의 퇴장** | 원로가 한 명도 살아 있지 않음, 또는 `journal_entry_age >= 10950` (30년) | 번벌 정치 → `law_oligarchy`. `.1` 「마지막 원로의 죽음」. 보상 없음 |
| 3 | **번벌의 몰락** (`blue_negative`) | `NOT = { has_law = law_type:law_hanbatsu_oligarchy }` | `.8`. 모든 원로 변수 정리. 정당성 감소 모디파이어 |

- 1번이 3번보다 먼저 판정되도록 순서를 둔다. `.3`이 법률을 바꾸므로 같은 날 3번 조건도 참이 되기 때문이다. 바닐라 결말들처럼 3번에 `hidden_trigger = { NOT = { 1번 조건 } }`도 함께 둔다.
- 3번은 플레이어가 헌법 없이 다른 분권 법률을 시행한 경우와 혁명이 이겨 법률이 바뀐 경우를 함께 받는다. 둘을 나눌지는 9절 미결 사항.

**헌법 반포 `.3`의 선택지**

| 선택지 | 법률 | 효과 |
|---|---|---|
| 흠정 헌법 (프로이센식, 역사) | `law_wealth_voting` | `eafp_modi_kenpo_happu`(정당성 +10, 바닐라 `rus_prov_gov_success_mod`와 같은 값), `eafp_modi_genro_seiji` 「원로 정치」(권위 +, 정당성 +, 마지막 원로가 죽을 때 `.1`에서 제거) |
| 의원내각 헌법 (영국식, 오쿠마 안) | `law_census_voting` | `eafp_modi_kenpo_happu`. 자유민권 운동 급진성 크게 감소. 원로 정치 모디파이어 없음, 원로 변수 정리 |

두 선택지 모두 바닐라 `rus_prov_gov_stabilized_effect`처럼 혁명 내전이 없으면 충성파 +10%를 준다.

### 3.9 월간 처리

```txt
on_monthly_pulse = {
    random_events = {
        100 = 0
        10 = hanbatsu_oligarchy_events.4   # 메이지 6년 정변 (정한론 진행 중일 때만, 한 번)
        10 = hanbatsu_oligarchy_events.6   # 기오이자카의 변 (한 번)
        10 = hanbatsu_oligarchy_events.9   # 사족 반란
        5  = hanbatsu_oligarchy_events.12  # 원로 회의 (삿초 우세에 따라 문구)
    }
    events = {
        hanbatsu_oligarchy_events.5        # 세이난 전쟁 (불평사족 혁명 시작 시, 한 번)
    }
    effect = {
        # 3.6절 반번벌 여론 옮겨 붙이기
    }
}
```

세이난 전쟁 진압(`.10`)은 `on_civil_war_won`(`japan_code_on_actions.txt`)에서 `has_journal_entry = je_hanbatsu_oligarchy`이고 진 쪽이 불평사족 운동일 때 보낸다. 바닐라 문서에는 이 on_action의 루트가 이긴 나라라고만 적혀 있어, 진 쪽 운동을 알아낼 수 있는지는 9절 검증 항목이다. 알아낼 수 없으면 새 변수를 두지 않고 `.10`을 월간 처리로 옮겨, 불평사족 운동이 사라졌고 혁명 내전도 없을 때 한 번(`fire_only_once`) 띄운다.

---

## 4. 이벤트 목록 (`hanbatsu_oligarchy_events`)

| 번호 | 제목 (가제) | 발생 | 내용 | 그림 |
|---|---|---|---|---|
| .1 | 마지막 원로의 죽음 (기존) | 결말 2 / 헌법 이후 마지막 원로 사망 | 기존 문구 유지. `eafp_modi_genro_seiji` 제거 | 기존 |
| .2 | 태정관 정부 | 저널 `immediate` | 소개. 바닐라 `rus_prov_gov.2`처럼 급진파 증가와 원로 소개 | `eafp_taisei_hokan` 재사용 검토 |
| .3 | 대일본제국 헌법 | 결말 1 | 3.8절 선택지 | 신규 필요 |
| .4 | 메이지 6년 정변 | 월간 무작위, `je_seikanron` 진행 중, 한 번 | 정한파 원로(사이고 등) 하야 → 불평사족 운동 지도자로. 선택: 붙잡기(막대 −5, 정한론 로비 달래기) / 보내기(불평사족 급진성 +) | `meiji_six_coup.png` |
| .5 | 세이난 전쟁 | 불평사족 혁명 시작, 한 번 | 사이고가 살아 있으면 반란 지도자로. 징병 모디파이어 | `seinan_war.png` |
| .6 | 기오이자카의 변 | 월간 무작위, 불평사족 선동 중, 사쓰마 원로 생존, 한 번 | 원로 한 명 암살(역사: 오쿠보). 막대 −5 | 신규 또는 바닐라 암살 영상 |
| .7 | 메이지 14년 정변 | 「국회 개설 칙유」 버튼 | 선택 A(역사): 오쿠마 파면 + 10년 뒤 국회 약속. 자유민권 급진성 감소, 막대 +10. 선택 B: 오쿠마 안 수용. 자유민권 크게 만족, 막대 −10, 사쓰마·조슈 원로 하나 하야 | 신규 |
| .8 | 번벌의 몰락 | 결말 3 | 정당성 감소 모디파이어 | |
| .9 | 사족 반란 | 월간 무작위, 반복 | 사가·신푸렌·아키즈키·하기의 난을 문구로 돌려 씀. 진압(막대 −5, 급진성 감소) / 회유(돈, 급진성 소폭 감소) | `kyushu_ickki.png` |
| .10 | 사족의 시대가 끝나다 | 세이난 전쟁 진압 | 불평사족 운동 해산, 막대 +20 | `seinan_war.png` |
| .11 | 원로의 죽음 (알림) | `on_character_death` | 짧은 알림. 삿초 붕괴가 되면 경고 문구 | |
| .12 | 원로 회의 | 월간 무작위 | 삿초 우세 쪽에 따라 해군·육군 예산 선택 | |

- 기존 이벤트 `.1`은 `dlc = dlc_eafp`가 있으므로 새 이벤트도 같게 둔다.
- 저널 설명·이벤트 문구는 `victoria-3-text-writing` 스킬을 따르고, 저널 `reason`의 메커니즘 설명은 "~함/~됨" 목록이 아니라 -ㅂ니다 서술문으로 쓴다. 현지화에서 대괄호 글자는 `\[`로 쓴다.

---

## 5. 법률·모디파이어·정의

| 종류 | 키 | 값 / 비고 |
|---|---|---|
| 저널 | `je_hanbatsu_oligarchy` | `common/journal_entries/eafp_japan.txt`, 정한론 다음 |
| 진행 막대 | `eafp_progress_bar_hanbatsu` | 3.5절 |
| 버튼 | `eafp_hanbatsu_button_shizoku_jusan`, `_kokkai_chokuyu`, `_hoan_jorei` | `common/scripted_buttons/eafp_japan_buttons.txt` |
| 운동 | `eafp_movement_fuhei_shizoku` | `common/political_movements/zz_eafp_ideological_movements.txt` 일본 절 |
| 모디파이어 | `eafp_modi_hanbatsu_opposition` | 운동 대상. `political_movement_pop_attraction_mult = 0.5` |
| 모디파이어 | `eafp_modi_shizoku_jusan` | 국가, 2년. 정부 지출 증가 |
| 모디파이어 | `eafp_modi_hoan_jorei` | 국가, 2년. 권위 비용 |
| 모디파이어 | `eafp_modi_kenpo_happu` | 국가, `long_modifier_time`. `country_legitimacy_base_add = 10` |
| 모디파이어 | `eafp_modi_genro_seiji` | 국가, 기한 없음. `.1`에서 제거 |
| 모디파이어 | `eafp_modi_hanbatsu_fall` | 국가, 감쇠. 정당성 감소 |
| scripted trigger | `eafp_hanbatsu_satcho_balanced`, `eafp_hanbatsu_satcho_broken` | `common/scripted_triggers/eafp_jap_triggers.txt`. 막대와 `status_desc` 두 곳에서 씀 |
| 인물 템플릿 | `eafp_jap_okubo_toshimichi`, `eafp_jap_kido_takayoshi`, `eafp_jap_kuroda_kiyotaka` | `common/character_templates/eafp_character_templates_JAP.txt` |
| on_action | `on_character_death`, `on_civil_war_won` | `common/on_actions/japan_code_on_actions.txt`에 이어 붙임 |

`law_hanbatsu_oligarchy` 자체는 바꾸지 않는다. 다만 AI가 헌법 전에 다른 분권 법률을 시행하지 않도록, 저널이 있는 동안 해당 법률들의 AI 가중치를 막을지 9절에서 정한다.

---

## 6. 새 상태와 그 근거

| 상태 | 주인 | 왜 필요한가 | 생기는 곳 | 없어지는 곳 |
|---|---|---|---|---|
| `eafp_genro_han` (`flag:satsuma`/`choshu`/`kuge`) | 인물 | 누가 원로인지는 저널 시작 순간의 지정이라 나중에 다시 알아낼 수 없다. 비역사 인물은 `has_template`로 출신 번을 알 수 없다 | 저널 `immediate` | 죽음(자동), 하야 이벤트, 실패 결말, 의원내각 헌법 선택지 |
| `eafp_var_kokkai_chokuyu` | 국가 | 플레이어가 칙유를 반포했는지는 과거 선택이라 다른 상태로 알 수 없다. 성공 조건과 「보안 조례」 조건에 쓴다 | `.7` 두 선택지 | 결말 1·2·3 |

두지 않는 것:

- 반대 이념 변수 (러시아 `provisional_government_opposition_ideology`): 매달 지지로 다시 고른다.
- 원로 목록 변수: 인물 변수로 바로 센다.
- 버튼 쿨다운 변수: 시간제 모디파이어로 대신한다.
- 세이난 전쟁 진행 변수: 바닐라 혁명 내전 상태를 바로 읽는다.
- 한 번만 뜨는 이벤트(`.4`, `.5`, `.6`): `fire_only_once = yes`.

---

## 7. 파일 목록

| 파일 | 작업 |
|---|---|
| `common/journal_entries/eafp_japan.txt` | `je_hanbatsu_oligarchy` 추가 |
| `common/journal_entries/eafp_00_meiji_restoration.txt` | 황실 승리 결말에 `add_journal_entry` |
| `common/decisions/eafp_debug_decision.txt` | 디버그 법률 시행 옆에 저널 추가 |
| `common/scripted_progress_bars/eafp_bakuhantaisei_progress_bars.txt` | 막대 추가 |
| `common/scripted_buttons/eafp_japan_buttons.txt` | 버튼 3개 |
| `common/scripted_triggers/eafp_jap_triggers.txt` | 삿초 판정 2개 |
| `common/political_movements/zz_eafp_ideological_movements.txt` | 불평사족 운동 |
| `common/static_modifiers/EAFP_japan_modifiers.txt` | 모디파이어 6개 |
| `common/character_templates/eafp_character_templates_JAP.txt` | 원로 템플릿 3개 |
| `common/on_actions/japan_code_on_actions.txt` | 원로 사망, 세이난 진압 |
| `events/eafp_jap_events/eafp_hanbatsu_oligarchy_events.txt` | `.2`~`.12`, `.1`에 효과 추가 |
| `localization/{korean,english,simp_chinese}/eafp_japan_l_*.yml` | 저널·막대·버튼·이벤트·모디파이어·운동·인물 이름 |
| `gfx/interface/icons/...` | 모디파이어 아이콘은 바닐라 것을 쓴다 |

모든 텍스트 파일은 UTF-8 BOM + CRLF로 저장한다.

---

## 8. 구현 순서

1. **뼈대**: 저널, 막대(바닐라 요인만), 결말 3개, 황실 승리 결말 연결, 디버그. 현지화. 게임에서 저널이 뜨고 막대가 오르는지 확인.
2. **원로**: 템플릿 3개, 지정 로직, `eafp_genro_han`, 삿초 판정 트리거, 막대 요인, `status_desc`, `on_character_death` 알림과 `.1` 연결.
3. **반대 세력**: 불평사족 운동, 반번벌 여론 월간 처리, 선동 요인.
4. **버튼과 칙유**: 버튼 3개, `.7`, 성공 조건에 칙유 추가, `.3` 선택지와 법률 교체.
5. **사족 반란**: `.4`, `.5`, `.6`, `.9`, `.10`, `on_civil_war_won`.
6. **마무리**: `.2`, `.8`, `.11`, `.12`, 유신 개혁 완료 보너스, 수치 조정, `error.log` 확인.

---

## 9. 미결 사항과 게임 안 검증 항목

| 항목 | 내용 |
|---|---|
| 유신 개혁 완료 보너스 | 바닐라 `meiji.2`를 덮어써서 막대를 올릴지, 저널 월간 처리에서 `completed_je_meiji_*` 변수를 보고 한 번만 올릴지. 후자는 "이미 받았음"을 기억할 상태가 필요하므로 전자가 낫다 |
| 실패 결말 나누기 | 플레이어가 스스로 다른 분권 법률을 시행한 경우를 혁명 패배와 같은 「번벌의 몰락」으로 볼지, 벌칙이 가벼운 「조기 개헌」으로 나눌지 |
| AI 법률 시행 | AI 일본이 헌법 전에 분권 법률을 바꾸지 않도록 막을지. 막는다면 저널 쪽에서 할 방법(바닐라 법률 재정의 없이)이 있는지 |
| `can_revolution_inherit` | 불평사족·자유민권 혁명이 이겼을 때 저널이 혁명국으로 넘어가 결말 3이 뜨는지 |
| `on_civil_war_won` 범위 | 루트가 이긴 나라일 때 진 쪽 운동을 알아낼 수 있는지 (3.9절) |
| 원로 템플릿 충돌 | 바닐라 `interest_group_leader_usage`가 같은 인물을 IG 지도자로 따로 만든 경우 `has_template`로 찾아 변수만 붙이는지 |
| 불평사족 지지 계층 | 막번체제 해체(`eafp_japan.5001`) 뒤 사무라이 계층이 어떤 직업으로 남는지 보고 `pop_support` 정하기 |
| 막대 수치 | 1889년 전후에 헌법이 나오도록 조정 |
