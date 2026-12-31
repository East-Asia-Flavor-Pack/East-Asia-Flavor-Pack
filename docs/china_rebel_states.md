# `china-rebel-states` 브랜치 변경 사항

> 기준: `main`(2f0628da) 대비 `china-rebel-states`(fa588d0f, 커밋 1개)
> 커밋 메시지: **중국 붕괴 시 근대화 점수에 따라 군벌국·군주제 분열국으로 분열**

## 한눈에 보기

기존에는 신해혁명 뒤 중국이 붕괴하면(`china_shatters_effect`) 각 성에서 생기는 분열국이 **모두 군벌국**(군벌 정부 법률, 중화민국 세력 자동 가입)이었다.
이 브랜치에서는 분열국마다 **수도 주의 근대화 점수**를 계산해서 두 갈래로 나눈다.

| 구분 | 조건 | 법률 | 중화민국 세력 | 국명·국기 | AI 통일 전략 |
|---|---|---|---|---|---|
| **군벌국** | 근대화 점수 **3 이상** | `law_warlord_government` | 자동 가입, 초대·결속도·참전 요청 대상 | 기존 군벌 국명 + **성 약칭 한자 깃발** | 100% |
| **군주제 분열국** | 근대화 점수 **3 미만** | `law_monarchy` | 가입하지 않음, 세력 상호작용 대상에서 제외 | 역사 왕조명(초·대성국·후금…) + **성 약칭 한자 깃발** | 100% |

두 유형 모두 중화민국(ROC)이 그 땅에 영유권 주장을 가진다.

### 변경 파일

| 파일 | 내용 |
|---|---|
| `common/script_values/eafp_chinese_fragment_values.txt` | **신규**: 근대화 점수 `eafp_chinese_fragment_modernity` |
| `common/scripted_triggers/eafp_chinese_interregnum_triggers.txt` | 신규 트리거 4개: `eafp_chinese_state_is_traditional`, `eafp_is_chinese_rebel_dynasty`, `eafp_is_chinese_warlord_state`, `eafp_is_chinese_bloc_fragment` |
| `common/scripted_effects/eafp_china_effects.txt` | 분열국 세팅을 공통 효과 3개로 정리하고 `china_shatters_effect`의 각 성 블록이 이를 호출하도록 변경. 서북(감숙) 분열국이 `YUE`로 잘못 생성되던 버그 수정(→ `XIB`) |
| `common/geographic_regions/eafp_geographic_regions.txt` | **신규** 지역 `geographic_region_eafp_chinese_hinterland`(변경 오지 14개 주) |
| `events/warlord_china_events.txt` | `warlord_china_events.1`(봉기)에서 양무운동 진척도를 전역 변수 `eafp_qing_reform_level`로 저장 |
| `common/journal_entries/eafp_00_reunify_china.txt` | `je_reunify_china_warlord`의 관여국과 성공 여부를 `eafp_is_chinese_interregnum_participant`로 판정 |
| `common/power_bloc_identities/…`, `common/script_values/eafp_power_bloc_values.txt`, `common/diplomatic_actions/eafp_invite_to_power_bloc.txt` | 세력 결속도와 가입·초대 판정에 `eafp_is_chinese_bloc_fragment` 사용 |
| `common/dynamic_country_names/eafp_china.txt` + 현지화 3종 | 군주제 분열국 국명 18개 |
| `common/flag_definitions/eafp_chi_flag_definitions.txt`, `common/coat_of_arms/coat_of_arms/eafp_china.txt` | 분열국 깃발(성 약칭 한자, 중화민국 소속이면 중화민국 국기 캔톤) |

---

## 1. 전체 플레이 흐름

노란색 노드가 이 브랜치에서 새로 생기거나 바뀐 부분이다.

```mermaid
flowchart TD
    START["게임 시작: 청(CHI)"] --> WEST["je_chinese_westernization<br/>양무운동 (하위 저널 5개)"]
    START --> WC["je_warlord_china<br/>군벌 폭발 게이지"]
    WEST -- "하위 저널 완료마다<br/>chinese_westernization_var +1" --> WEST
    WEST -- "5개 모두 완료" --> WIN["je_warlord_china 성공<br/>warlord_china_events.200<br/>(중국 붕괴 없음)"]
    WC -- "게이지 0 이하" --> E1["warlord_china_events.1<br/>(도시) 봉기"]
    E1 --> SAVE["진척도 저장<br/>global_var eafp_qing_reform_level"]:::new
    E1 --> E2["warlord_china_events.2<br/>혁명 전파: ROC가 인접 주 10개 흡수"]
    E2 --> E4["warlord_china_events.4<br/>몽골·위구르 등 종속국 이탈<br/>(몽골은 군벌국이 아닌 독립국)"]
    E4 --> E56{"warlord_china_events.5 / .6<br/>북양군·팔기군 최후통첩"}
    E56 -- "항복 / 만주로 몽진" --> ANNEX["ROC가 CHI 합병"]
    E56 -- "결사 항전" --> WAR["청 vs 혁명군 전쟁"]
    ANNEX --> E21["warlord_china_events.21<br/>공화국의 탄생<br/>수도 북경, je_abolish_monarchy"]
    E21 -- "원세개 있음" --> E22["warlord_china_events.22<br/>타협의 결과"] --> E23["warlord_china_events.23<br/>타협의 여파"]
    E21 -- "원세개 없음" --> E24["warlord_china_events.24<br/>중국 분할"]
    E23 --> SHATTER
    E24 --> SHATTER
    SHATTER["china_shatters_effect<br/>china_shatters 전역 변수,<br/>ROC = 중앙 정부, 공위기 세력 생성"]
    SHATTER --> JUDGE{"각 성 분열국 수도 주의<br/>근대화 점수 ≥ 3 ?"}:::new
    SAVE -. "점수에 가산" .-> JUDGE
    JUDGE -- "예" --> WL["군벌국<br/>군벌 정부 법률<br/>ROC 세력 가입"]:::new
    JUDGE -- "아니오" --> RD["군주제 분열국<br/>군주제 법률<br/>세력 미가입"]:::new
    WL --> INTER["je_reunify_china_warlord<br/>중국 공위기 (세력 내 정치)"]
    RD --> REU["je_reunify_china<br/>무력 통일 전쟁"]
    WL --> REU
    INTER --> WIN["관여국 1개 이하로 군벌 시대 종료"]
    REU --> END["한족 본토 보유국 1개 이하로 평시에 종료"]

    classDef new fill:#fde68a,stroke:#b45309,color:#000
```

### 흐름 설명

1. **청 시기** — 청(CHI)은 `je_warlord_china`(군벌 폭발 게이지)와 `je_chinese_westernization`(양무운동)을 함께 진행한다. 양무운동의 하위 저널(육군·해군·산업·정부 개혁·국제적 위신) 하나를 끝낼 때마다 `chinese_westernization_var`가 1씩 오른다.
2. **분기점** — 양무운동을 다 끝내면 `je_warlord_china`가 성공으로 끝나고 중국은 붕괴하지 않는다. 그 전에 게이지가 0 이하로 떨어지면 신해혁명(`warlord_china_events.1`)이 터진다.
3. **[변경] 진척도 기록** — 봉기 이벤트가 터지는 순간의 양무운동 진척도를 `eafp_qing_reform_level` 전역 변수로 남긴다. 양무운동 저널을 시작하지 않았다면 0이다. 5를 채우면 혁명이 일어나지 않으므로 실제로 남는 값은 **0~4**다.
4. **혁명 진행** — 혁명 전파(.2) → 종속국 이탈(.4) → 최후통첩(.5/.6) → 항복 또는 몽진 시 ROC가 청을 합병하고 공화국의 탄생(.21)으로 넘어간다. 원세개 유무에 따라 .22→.23 또는 .24를 거쳐 `china_shatters_effect`가 실행된다.
5. **[변경] 분열국 유형 결정** — 각 성 분열국의 수도 주마다 근대화 점수를 계산한다. 3점 이상이면 군벌국, 3점 미만이면 군주제 분열국이 된다(아래 2.3절).
6. **공위기** — 군벌국은 ROC가 이끄는 중화민국 세력에 들어간다. 군주제 분열국도 수도가 중국 본토에 있으면 세력 밖에서 군벌 시대 저널에 관여한다. 무력 통일 저널은 한족 본토의 소유 상황에 따라 별도로 진행된다.

---

## 2. 저널별 설명

### 2.1 `je_chinese_westernization` — 양무운동 (변경 없음, 근대화 점수 입력값)

```mermaid
flowchart TD
    J["je_chinese_westernization<br/>목표: chinese_westernization_var = 5"] --> A["je_chinese_westernization_army"]
    J --> N["je_chinese_westernization_navy"]
    J --> I["je_chinese_westernization_industry"]
    J --> G["je_chinese_westernization_government_reform"]
    J --> P["je_chinese_westernization_international_prestige"]
    A & N & I & G & P -- "완료 시" --> V["chinese_westernization_var +1"]
    V --> C{"5 도달?"}
    C -- "예" --> OK["chinese_westernization_complete<br/>→ je_warlord_china 성공"]
    C -- "아니오 (혁명 발발)" --> L["warlord_china_events.1에서<br/>eafp_qing_reform_level로 저장"]:::new
    MA["je_chi_military_academy<br/>무비학당"] -- "진행도 8 달성" --> E140["chinese_westernization.140<br/>무비학당 개교"]
    E140 --> MS["해당 주에 chi_military_academy_state 변수"]
    L --> SCORE["근대화 점수: 개혁 상황 +0~4"]:::new
    MS --> SCORE2["근대화 점수: 신식 군사 교육 +1"]:::new

    classDef new fill:#fde68a,stroke:#b45309,color:#000
```

이 저널 자체는 바뀌지 않았지만, 결과가 두 군데에서 근대화 점수로 들어간다.

- **개혁 상황**: 혁명 발발 시점의 진척도(0~4)를 모든 분열국 점수에 똑같이 더한다. 양무운동을 많이 진행할수록 중국 전역이 군벌국 쪽으로 기운다.
- **신식 군사 교육**: 무비학당이 세워진 주(`chi_military_academy_state`)는 +1을 받는다.

### 2.2 `je_warlord_china` / `je_xinhai_revolution` — 신해혁명 이벤트 사슬

```mermaid
flowchart TD
    WC["je_warlord_china<br/>(CHI)"] -- "실패: 게이지 ≤ 0" --> E1["warlord_china_events.1 봉기"]
    WC -- "성공: 양무운동 완료" --> E200["warlord_china_events.200"]
    E1 --> R1["[신규] eafp_qing_reform_level 저장"]:::new
    E1 --> R2["ROC 생성, je_xinhai_revolution(CHI)<br/>je_xinhai_revolution_kmt(ROC)"]
    E1 --> R3["warlord_china_events.1001<br/>쑨원 영입"]
    E1 --> E2["warlord_china_events.2 혁명 전파"]
    E2 --> E4["warlord_china_events.4<br/>종속국 독립<br/>(투바는 몽골에 남음)"]
    E4 -- "군부가 아직 팔기군" --> E6["warlord_china_events.6"]
    E4 -- "그 외" --> E5["warlord_china_events.5"]
    E5 & E6 -- "a 항복" --> A["ROC가 CHI 합병"]
    E5 & E6 -- "b 만주로 몽진" --> B["청 황실 MCH로 망명 후<br/>ROC가 CHI 합병"]
    E5 & E6 -- "c 결사 항전" --> C["전쟁"]
    A & B --> E21["warlord_china_events.21 공화국의 탄생"]
    E21 -- "원세개 있음" --> E22["22 타협의 결과<br/>원세개 집권, 선거"] --> E23["23 타협의 여파"]
    E21 -- "원세개 없음" --> E24["24 중국 분할<br/>+ je_reunify_china_warlord"]
    E23 & E24 --> S["china_shatters 설정<br/>chinese_central_government = ROC<br/>eafp_create_chinese_interregnum_bloc_effect<br/>china_shatters_effect"]

    classDef new fill:#fde68a,stroke:#b45309,color:#000
```

이 사슬에서 바뀐 부분은 `warlord_china_events.1`의 `immediate` 블록뿐이다. 봉기 이벤트는 청(CHI) 스코프에서 실행되므로 청이 가진 `chinese_westernization_var`를 읽어서 `eafp_qing_reform_level`에 저장한다. 청은 곧 ROC에 합병되어 국가 변수가 사라지기 때문에 전역 변수로 남긴다.

### 2.3 중국 붕괴 — `china_shatters_effect`와 분열국 판정

#### 2.3.1 성별 처리 흐름

```mermaid
flowchart TD
    S["china_shatters_effect<br/>(ROOT = ROC)"] --> EACH["각 성 블록:<br/>해당 주가 ROC 소유이면 create_country"]
    EACH --> ON["on_created: 필요 시 인접 주 편입<br/>→ eafp_chinese_fragment_setup_effect"]:::new
    ON --> Q{"수도 주 eafp_chinese_state_is_traditional<br/>근대화 점수 < 3 ?"}:::new
    Q -- "예" --> RD["eafp_chinese_rebel_dynasty_setup_effect<br/>공통 초기화<br/>law_monarchy 활성화<br/>AI 통일 전략 지정"]:::new
    Q -- "아니오" --> WL["warlord_setup_effect<br/>law_warlord_government 활성화<br/>warlord_state 변수<br/>AI 통일 전략 지정"]
    RD & WL --> JB["eafp_join_chinese_central_bloc_effect"]:::new
    JB --> W{"eafp_is_chinese_warlord_state?"}
    W -- "예" --> JOIN["join_power_bloc = ROC"]
    W -- "아니오" --> SKIP["세력 가입 안 함"]
    JOIN & SKIP --> CL["모든 주에 ROC 영유권 주장"]
    S --> FIX["투바·알타이<br/>판정 없이 항상 군벌국"]
    FIX --> JB
    S --> MGL["몽골 (이미 합병된 경우)<br/>군주제 독립국으로 부활<br/>세력 미가입"]:::new

    classDef new fill:#fde68a,stroke:#b45309,color:#000
```

- 각 성 블록이 직접 쓰던 군벌 세팅 코드(법률·변수·AI 전략, 세력 가입·영유권 주장)를 `eafp_chinese_fragment_setup_effect`와 `eafp_join_chinese_central_bloc_effect`로 묶었다.
- 판정은 **새 국가의 수도 주**를 기준으로 한다. 인접 주를 함께 가져가는 분열국(안휘·호북·신강·서북·봉천 등)도 수도 주 점수 하나로 유형이 정해진다.
- **광서(GNG) 특례** — 광서가 군주제 분열국(대성국)이 되면 광동·소주 중 *근대화 점수가 3점 미만인 주*를 대성국이 가져간다. 남은 주는 다음 블록에서 광동(YUE) 분열국이 된다.
- **버그 수정**: 영하가 없고 감숙만 남은 경우 서북 분열국이 `YUE` 태그로 생성되던 문제를 `XIB`로 고쳤다.
- 투바(TUV)·알타이(ALI)는 판정 대상이 아니며 항상 군벌 정부 법률을 받는다. 투바는 중국 분열 때 ROC가 투바를 가진 경우에만 생긴다. 몽골이 가진 투바는 분리되지 않고 몽골과 함께 독립한다.
- 몽골(MGL)은 군벌국이 되지 않는다. 장군부에서 풀려나면 `je_eafp_mgl_restoration_of_the_state`를 통해 복드 칸국을 세운다. 이미 합병된 상태였다면 군주제 독립국으로 되살아나며, 같은 저널이 다시 열려 젭춘담바가 복드 칸으로 즉위한다.

#### 2.3.2 근대화 점수 `eafp_chinese_fragment_modernity`

주 스코프에서 계산한다(ROOT = 붕괴하는 중앙 정부 ROC). **3점 이상이면 군벌국, 3점 미만이면 군주제 분열국**이다.

```mermaid
flowchart LR
    subgraph REF["개혁 상황"]
        R1["eafp_qing_reform_level<br/>+0 ~ +4"]
    end
    subgraph TEC["기술 상황 (ROC 기술)"]
        T1["nationalism +2"]
        T2["railways +1"]
        T3["political_agitation +1"]
    end
    subgraph PRX["본토 근접도"]
        P1["ROC 수도와 인접 +2"]
        P2["한 주 건너 인접 +1"]
    end
    subgraph ISO["고립도"]
        I1["변경 오지 −2"]
        I2["해안 +1"]
        I3["조계항이거나 조계항·열강 영토와 인접 +1"]
    end
    subgraph DEV["개발 상황"]
        D1["철도 +1"]
        D2["군수 공장 +1"]
        D3["대학 +1"]
        D4["무비학당 +1"]
    end
    REF & TEC & PRX & ISO & DEV --> SUM{"합계 ≥ 3"}
    SUM -- "예" --> W["군벌국"]
    SUM -- "아니오" --> M["군주제 분열국"]
```

| 항목 | 조건 | 점수 |
|---|---|---|
| 개혁 상황 | `eafp_qing_reform_level` | +0 ~ +4 |
| 기술 상황 | ROC가 `nationalism` 보유 | +2 |
| | ROC가 `railways` 보유 | +1 |
| | ROC가 `political_agitation` 보유 | +1 |
| 본토 근접도 | ROC 수도(북경) 주와 인접 | +2 |
| | (위가 아니면) 한 주 건너 수도와 인접 | +1 |
| 고립도 | `geographic_region_eafp_chinese_hinterland` 소속 | −2 |
| | 해안 주 | +1 |
| | 조계항이거나, 조계항·열강 소유 주와 인접 | +1 |
| 개발 상황 | 철도 건물 | +1 |
| | 군수 공장 | +1 |
| | 대학 | +1 |
| | 무비학당 주 (`chi_military_academy_state`) | +1 |

**변경 오지**(−2): 운남, 귀주, 광서, 사천, 중경, 서호북, 감숙, 영하, 청해, 알라샨, 톈산, 준가르, 제티수, 키르기지아

#### 2.3.3 성별 분열국 국명과 깃발

군주제 분열국의 국명은 `has_global_variable = china_shatters` + `eafp_is_chinese_rebel_dynasty = yes`(군주제 법률)일 때 우선순위 10으로 적용된다. 군벌국 국명("OO 군벌")은 바닐라처럼 태그별 `dynamic_country_name`(우선순위 1)으로 붙이되, 바닐라의 `has_government_type = gov_warlord_state` 대신 `eafp_is_chinese_warlord_state = yes`(군벌 정부 법률)로 판정한다. `law_warlord_government`가 대통령제 공화국 하위 법률이라 바닐라 대통령제 정부 형태에도 걸리기 때문이다. 같은 이유로 `gov_chi_warlord_state`(통치자 칭호 독군)는 바닐라 `02_presidential_republics.txt`보다 먼저 읽히도록 `common/government_types/00_eafp_chi_warlord_state.txt`에 둔다. 깃발은 군벌국·군주제 분열국 구분 없이 성마다 같다. 성별 바탕색에 그 성을 상징하는 약칭 한자 하나를 넣은 `TAG_fragment`가 기본이고, 중화민국 소속(세력 지도국이 중화민국 `c:ROC`)이면 한자를 깃대 반대쪽으로 옮기고 왼쪽 위에 그 시점의 중화민국 국기를 캔톤으로 얹은 `TAG_fragment_<국기>`로 바뀐다. 중화민국 국기 4종(오색기 `ROC`, 중화제국 `ROC_monarchy`, 십팔성기 `ROC_eighteenstars`, 공산주의 `ROC_communist`)마다 캔톤 깃발이 있고, ROC 자체 깃발과 같은 조건·순서(우선순위 21~24)로 고른다. 봉천(MCH)·신강(XIN)은 중국 붕괴 전에는 바닐라 깃발을 쓴다. 바탕색은 `common/named_colors/eafp_colors.txt`의 `eafp_fragment_*`, 한자 문장 텍스처는 `gfx/coat_of_arms/colored_emblems/ce_eafp_fragment_*.dds`(金梅毛隸書 글꼴로 생성)에 있다. 예전 군주제 분열국 전용 깃발 문장(`HNA_chu` 등)은 `eafp_china.txt`에 남아 있지만 깃발 정의에서는 쓰지 않는다.

| 성 (수도 주) | 태그 | 군벌국 | 군주제 분열국 | 깃발 한자 |
|---|---|---|---|---|
| 호남 | HNA | 호남 군벌 | **초** | ‘湘’ |
| 광서 | GNG | 광서 군벌 | **대성국** | ‘桂’ |
| 남안휘 | AHU | 안휘 군벌 | **회남** | ‘皖’ |
| 성경 / 남만주 / 북만주 (봉천, 내몽골 제외) | MCH | 봉천 군벌 | **후금** | ‘奉’ |
| 산서 | SHN | 산서 군벌 | **진** | ‘晉’ |
| 톈산 (신강) | XIN | 신강 군벌 | **청진국** | ‘新’ |
| 운남 | YUN | 운남 군벌 | **대리** | ‘滇’ |
| 귀주 | GUI | 귀주 군벌 | **대명** | ‘黔’ |
| 광동 / 소주 | YUE | 광동 군벌 | **남월** | ‘粵’ |
| 사천 / 중경 | SIH | 사천 군벌 | **순천국** | ‘川’ |
| 영하 / 감숙 | XIB | 서북 군벌 | **서하** | ‘甘’ |
| 복건 | FJN | 복건 군벌 | **민** | ‘閩’ |
| 강서 | JGX | 강서 군벌 | **남당** | ‘贛’ |
| 절강 | ZHE | 절강 군벌 | **오월** | ‘浙’ |
| 동호북 / 서호북 | HUB | 호북 군벌 | **형남** | ‘鄂’ |
| 하남 | HEN | 하남 군벌 | **천순** | ‘豫’ |
| 서안 (섬서) | XIA | 섬서 군벌 | **대순** | ‘陝’ |
| 투바 / 알타이 | TUV / ALI | 항상 군벌국 | — | — |
| 울리아스타이 / 우르가 | MGL | 군벌국이 되지 않는 독립국 | — | — |

만주로 망명한 청 황실(`imperial_family_exiled`)은 우선순위 100인 대청 국명·깃발이 그대로 유지되어 후금으로 바뀌지 않는다.

### 2.4 `je_reunify_china_warlord` — 군벌 시대 (세력 정치)

```mermaid
flowchart TD
    J["je_reunify_china_warlord<br/>(warlord_china_events.23/.24에서 부여)"] --> INV{"should_be_involved<br/>eafp_is_chinese_interregnum_participant"}:::chg
    INV -- "중앙 정부 · 군벌국 · 수도가 중국 본토인 국가" --> IN["관여"]
    J --> IM["immediate: 중앙 정부가 중화민국 세력 생성<br/>identity_eafp_chinese_interregnum<br/>문장은 오색기 방패(eafp_roc_power_bloc_1)"]:::new
    IN --> COH["세력 결속도 · 가입/초대 AI · 외교 지원 보너스<br/>군벌국(eafp_is_chinese_bloc_fragment)만"]
    J --> WEEK["매주<br/>1. 세력 지도국이 바뀌면 chinese_central_government 갱신<br/>2. 조건을 잃은 관여국 제외<br/>3. 중앙 정부·군벌국에 복속된 군주국 → 군벌 정부 법률"]:::chg
    J --> OK{"관여국 1개 이하?"}
    OK -- "예" --> WIN["성공 (보상 없음)"]:::new
    J --> FAIL{"중화민국 세력이 사라짐?"}
    FAIL -- "예 (관여국 2개 이상)" --> LOSE["실패: 전역 변수 제거<br/>관여국 전체에 warlord_china_events.102<br/>급진파 + 민국의 와해 수정자(5년)"]:::new

    classDef new fill:#fde68a,stroke:#b45309,color:#000
    classDef chg fill:#fef3c7,stroke:#b45309,color:#000
```

관여국은 중앙 정부, 모든 군벌국(군벌 정부 법률, 투바·알타이 포함), 수도가 중국 본토(`geographic_region_china_proper`, 관내18성)에 있는 국가다(`eafp_is_chinese_interregnum_participant`). 문화는 따지지 않으며, 저널이 시작되면 이 조건으로 자동 관여한다. 따라서 수도가 본토 밖인 군주제 분열국(후금·청진국 등)은 군벌국이 되지 않는 한 관여하지 않는다. 세력과 관련된 처리는 계속 `eafp_is_chinese_bloc_fragment`(중앙 정부 또는 군벌 정부 법률)로만 판정하므로 군벌국이 아닌 관여국에는 적용되지 않는다.

| 시스템 | 파일 | 대상 |
|---|---|---|
| 저널 관여·관여국 정리·성공 판정 | `eafp_00_reunify_china.txt` | 중앙 정부 · 군벌국 · 수도가 중국 본토인 국가 |
| 세력 초대 외교 행동 | `eafp_invite_to_power_bloc.txt` | 군벌국만 |
| 결속도 정체성 | `eafp_power_bloc_identities.txt` | 군벌국 +0.03, 그 외 회원 −0.5 |
| AI 가입·초대 수락 | `eafp_power_bloc_values.txt` | +1000 보너스는 군벌국만 |
| 통일 AI 전략의 군벌국 우대(공격성·무모함·외교 지원 등) | `eafp_diplomatic_strategies.txt` | 군벌국만 (`is_involved_in_journal_entry` → `eafp_is_chinese_bloc_fragment`로 교체) |

- **복속된 군주국**: 중앙 정부나 군벌국의 종속국이 된 군주제 분열국은 매주 판정에서 `law_warlord_government`를 받아 군벌국이 된다. 종속국은 종주국 세력에 자동으로 속하므로 이후 군벌국 처리를 모두 받는다. 저널 설명(reason)에 명시했다.
- **버튼과 결속도** — `765f5840`에서 중앙정부 쟁탈·평화 통일 버튼과 결속도 0에 따른 자동 와해 처리를 뺐다. `9491a384`에서 파생국 소집·거부 세력 처벌 버튼도 삭제했다.
- **성공** — 관여 조건을 만족하는 국가가 하나 이하로 남으면 보상이나 자동 합병 없이 끝난다. 바닐라와 같은 ID로 정의된 재통일 이벤트 `warlord_china_events.101`은 이 결말에서 호출하지 않는다.
- **실패**: `identity_eafp_chinese_interregnum` 세력을 이끄는 국가가 없으면(세력 해체, 중앙 정부 소멸 후 세력도 사라짐) 실패한다. 관여국 전체에 `warlord_china_events.102`(민국의 와해)가 뜨고, 중간 규모 급진파와 `eafp_warlord_era_collapse_modifier`(정치 운동 인구 유치 +25%, 정치 운동에 의한 급진파 +25%, 정통성에 의한 급진파 +25%, 5년)를 받는다. 관여국이 하나만 남은 경우엔 성공이 우선한다.
- **중앙 정부 승계** — 매주, 그리고 성공 결말에서 중화민국 세력의 지도국을 확인한다. 성공과 세력 해체가 겹치면 `chinese_central_government`를 지운다. 세력이 남아 있으면 해체하지 않고 현 지도국을 중앙 정부로 기록한다. 성경·대만처럼 관내 18성 밖에 있는 한족 본토 때문에 무력 통일 저널이 계속될 수 있고, 중국 형성과 `dp_unify_china` 모두 중앙 정부를 확인하기 때문이다.
- **GUI**: 중앙정부 칸 아래에 "휘하 군벌국" 목록(세력 지도국을 뺀 회원국, 종속국 표시)을 추가했다. dynamicgridbox는 숨긴 지도국 칸을 비워 두므로 세로 flowcontainer(ignoreinvisible) 한 줄 목록으로 표시한다.
- **맵모드** — 중앙 정부의 직할지는 중앙 정부의 국가 색(`global_var:chinese_central_government.color`)으로 표시한다. 저널 관여국 중 현재 성공 판정에 포함되는 국가(`eafp_interregnum_map_participant`)는 중앙 정부와 같은 세력 블록에 속하면 갈색(`eafp_map_interregnum_brown`)으로, 세력 밖에 있으면 모래색(`eafp_map_interregnum_sand`) 바탕에 갈색 빗금으로 표시한다. 툴팁은 세 구분과 소유국을 보여 준다.
- **세력 문장**: `coa_templates.txt`(바닐라 1.15.2 전체 복사)의 `power_bloc` 목록에 `special_selection`을 넣어 중화민국 세력은 오색기 방패 문장(`common/coat_of_arms/coat_of_arms/eafp_power_bloc.txt`)을 쓴다. 방패 무늬 텍스처 `pb_eafp_five_colored_1~5.dds`는 바닐라 `pb_shield_pattern_00` 모양을 다섯 줄로 자른 것이다. 문장과 정체성은 세력 생성 시에만 정해지므로, `eafp_create_chinese_interregnum_bloc_effect`는 중앙 정부가 이미 다른 세력 블록에 속해 있으면(혁명 후 AI가 만든 블록 등) 지도국이면 해체하고 회원국이면 탈퇴한 뒤 중화민국 세력을 새로 만든다. 무작위 문장이 섞여 뽑히지 않도록 가중치를 9000000으로 잡았다. 이미 세력이 생긴 세이브에는 반영되지 않는다.

#### 중앙 정부 AI (복속·주 반환)

| 수단 | 파일 | 내용 |
|---|---|---|
| 세력 지도국 복속(`force_become_subject`) | `common/diplomatic_actions/eafp_power_bloc_force_become_subject.txt` (REPLACE) | 중화민국 세력 지도국은 검토 확률 2.5% → 50%, 세력 내 관여국에는 바닐라의 결속도 60%·태도 조건 없이 제안(제안 점수 +50). 실행 조건(결속도 50%, 가입 5년, 위신 5배)은 그대로 |
| 비밀 목표 `dominate` | `eafp_diplomatic_strategies.txt` | 중앙 정부 → 종속국이 아닌 관여국 1000 |
| 전쟁 목표 `make_protectorate` | 같은 파일 | 중앙 정부 → 종속국이 아닌 관여국 +1000 |
| 전쟁 목표 `return_state` | 같은 파일 | 중앙 정부 → 관여국 +1000 (중앙 정부는 분열국 땅 전체에 영유권 보유) |

### 2.5 `je_reunify_china` — 무력 통일 (변경 없음)

```mermaid
flowchart TD
    OA["je_reunify_china_start_check<br/>한족 국가가 2개 이상 한족 본토 보유"] --> J["je_reunify_china<br/>ROC · 군벌국 · 군주제 분열국 모두"]
    J --> DP1["dp_unify_china<br/>중앙 정부(ROC)만 사용<br/>je_reunify_china 보유국 합병"]
    J --> DP2["dp_leadership_china<br/>중국 형성 지도권 전쟁"]
    J --> DYN["chi_war_dynamism 버튼<br/>점령지 전쟁 역동성"]
    J --> END{"한족 본토 보유국 < 2<br/>전쟁 중 아님"}
    END --> CLR["무효 종료, 역동성 정리"]
    DP1 --> RD["세력 밖 군주제 분열국은<br/>주로 이 경로로 통일"]:::new

    classDef new fill:#fde68a,stroke:#b45309,color:#000
```

저널 코드는 바뀌지 않았다. 다만 군주제 분열국은 공위기 세력에 들어가지 않으므로, ROC 입장에서는 이 저널의 `dp_unify_china`(합병 외교 분쟁)로 통일하는 것이 주된 방법이 된다. 군주제 분열국도 생성 시 항상 중국 통일 AI 전략(`ai_strategy_unify_china`)을 받는다. 이 전략의 `possible`은 공위기 저널 참여국(ROC·군벌국) 외에, 중국 붕괴 후(`china_shatters`) 군주제 법률을 가지고 한족이 주 문화이며 수도가 중국 본토(`geographic_region_china_proper`, 관내18성)인 나라도 허용한다. 따라서 수도가 본토 밖인 청진국(신강)·후금(성경)은 전략을 받아도 쓰지 못한다. 군주제 분열국은 ROC·군벌국을 상대로 먼저 전쟁을 걸 수 있다.

같은 전략을 쓰는 중앙 정부(ROC)는 군주제 분열국을 군벌국보다 더 자주 노린다. 공격성 +10(군벌국 +5), 정복·반환·합병 전쟁 목표 +500(군벌국 +300), 비밀 목표 정복 1000(군벌국 500), 그 영토의 주 가치 +100을 받고, 무모함·대담성·전쟁 목표 기동 비율 보너스도 군벌국과 같게 받는다.

이 조건에 맞는 군주제 분열국끼리도 서로를 노린다. 공격성 +5, 정복·반환·합병 전쟁 목표 +300, 비밀 목표 정복 500, 무모함 +2, 대담성 +50, 전쟁 목표 기동 비율 +0.25로, 군벌국을 노릴 때와 같은 수치다(주 가치 보너스는 없음).

---

## 3. 검토 메모

- **봉천(MCH)·알타이(ALI) 생성 조건** — 두 블록 모두 중화민국 소유분(`region_state:ROC`)을 쓴다. 이미 존재하는 MCH는 그대로 두고, 없으면 성경·남만주·북만주 순서로 ROC 소유분을 찾아 봉천을 세운다. 알타이는 ROC가 소유한 알타이 주에서 군벌국으로 출범한다.
- **법률 변경에 따른 유형 전환**: `eafp_is_chinese_rebel_dynasty`와 `eafp_is_chinese_warlord_state`는 법률만 본다. 군벌국이 나중에 군주제로 바꾸면 세력 상호작용 대상에서 빠지고 결속도 기여가 +0.03에서 −0.5로 바뀐다. 군주제 분열국이 군주제를 폐지하면 어느 쪽에도 속하지 않는다.
- **`warlord_state` 변수**: 군벌국에만 설정되고 군주제 분열국에는 설정되지 않는다. 현재 모드 안에서는 이 변수를 읽는 곳이 없지만, 바닐라나 다른 모드가 참조하면 군주제 분열국은 그 대상에서 빠진다.
- **게임 내 미검증**: 이 문서는 코드를 읽고 작성했다. 실제 플레이에서 점수 분포(어느 성이 몇 점이 나오는지)는 확인하지 않았다.
