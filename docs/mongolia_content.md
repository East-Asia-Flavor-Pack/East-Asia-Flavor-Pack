# 몽골 콘텐츠 흐름도

> 모드 2.3.0의 `main` 커밋 `f313f6d8`에 「초원 제국의 부활」을 추가한 상태를 기준으로 삼았다.
>
> 스크립트를 기준으로 정리했다. 새 원정 이벤트가 로드되는 것까지 확인했으며 실제 진행은 검증 전이다. 숫자만 적힌 이벤트는 `eafp_mgl.숫자`를 뜻한다.

```mermaid
flowchart LR
    A["저널"]:::je ~~~ B["이벤트"]:::ev ~~~ C{"선택·판정"}:::ch ~~~ D["좋은 결말·보상"]:::good ~~~ E["합병·실패"]:::bad

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#000
```

## 1. 전체 흐름

```mermaid
flowchart TD
    S(["1836년: 청의 장군부 종속국"]) --> JR["국가의 복원"]:::je
    JR --> NP["청의 결단 「외몽골 흡수」"]:::ev
    JR --> QF["신해혁명으로 청 붕괴"]:::ev

    NP --> AX["청에 합병"]:::bad
    AX -- "중국이 분열하면 부활" --> IND
    QF --> IND

    IND(["독립"]) --> CAB["복드 즉위"]:::ev
    IND --> JU["전 몽골의 통합"]:::je
    IND --> JI["전몽골 통합 산업권"]:::je

    JU --> E2["전 몽골의 통합"]:::good
    JU --> E3["대몽골"]:::good
    E2 --> JL["칭기즈의 메아리"]:::je
    E3 --> JL
    JL --> L1["초원의 제국"]:::good
    JL --> L2["초원의 연방"]:::good

    E2 -- "90일 뒤 독립국이면" --> EC{"초원 제국의 부활"}:::ch
    E3 -- "90일 뒤 독립국이면" --> EC
    EC -- "거절" --> ER["느슨한 고삐"]:::good
    EC -- "원정" --> EJ["네 단계의 정복과 군제 개혁"]:::je
    EJ -- "모두 완료" --> EE["다시 선 제국"]:::good

    JI --> I1["새 산업 국가"]:::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#000
```

## 2. 독립 이전

### 2.1 시간에 따라 일어나는 일

```mermaid
flowchart LR
    A["1836<br/>5대 젭춘담바"] --> B["1843 · 104<br/>6대: 어린 화신"]:::ev
    B --> C["1850 · 105<br/>7대: 일곱 번째 화신"]:::ev
    C --> D["1874 · 106<br/>8대: 라싸에서 온 소년"]:::ev
    D --> E["1924 · 108<br/>9대: 아홉 번째 화신"]:::ev

    B --> B1{"누가 화신을 모시나<br/>(장군부 종속국일 때)"}:::ch
    B1 --> B2["고위 라마"]
    B1 --> B3["왕공"]

    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
```

계승은 독립한 뒤에도 똑같이 이어진다. 복드 칸이 다스리는 중이면 새 화신이 왕위도 함께 물려받는다.

이와 별도로 저널 「중원의 그림자」가 3~6년마다 만주인 장군을 교체한다.

### 2.2 청의 외몽골 흡수

```mermaid
flowchart LR
    D["청의 결단 「외몽골 흡수」<br/>몽골이 장군부 종속국<br/>「만주와 한」 저널 없음<br/>전통주의 아님"] --> E["chi_military_headquarters.103<br/>외몽골 흡수"]:::ev
    E --> AX["몽골이 곧바로 청에 합병"]:::bad

    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#000
```

몽골에는 이벤트가 가지 않으며 거부하거나 미룰 수 없다. AI 청은 조건을 갖추면 이 결단을 내린다.

### 2.3 청이 무너질 때

```mermaid
flowchart TD
    Q["신해혁명"]:::ev --> K{"몽골이 아직 있는가"}:::ch
    K -- "장군부 종속국" --> A["군벌국이 되지 않고 바로 독립"]
    K -- "이미 합병됨" --> B["중국이 분열할 때<br/>군주정 독립국으로 부활<br/>(울리아스타이, 우르가)"]
    A --> T1["몽골이 가진 투바는<br/>떼어 내지 않고 함께 독립"]:::good
    T1 --> IND(["독립"]):::good
    B --> T2["투바는 별도 국가로 분리"]:::bad
    B --> R["「국가의 복원」이 다시 열리고<br/>젭춘담바가 법좌로 돌아옴"]
    R --> IND
    IND --> BK["복드 칸 즉위"]:::good

    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#000
```

## 3. 독립 직후

```mermaid
flowchart LR
    I(["독립: 「국가의 복원」 완료<br/>장군부 통치 → 전제 정치, 주 문화에서 만주 제거"]):::good
    I --> D0["당일 · 103<br/>복드의 즉위"]:::ev
    I --> JU["전 몽골의 통합"]:::je
    I --> JI["전몽골 통합 산업권"]:::je

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

## 4. 전 몽골의 통합

몽골인의 땅을 모으는 일은 바닐라의 대규모 통일(독일·이탈리아와 같은 방식)을 따른다. 형성할 나라는 「통일 몽골」(`YMU`)이다.

### 4.1 땅을 모으는 길

```mermaid
flowchart TD
    J["전 몽골의 통합 진행 중<br/>독립국, 민족주의 연구"]:::je --> C["몽골이 통일 후보가 됨"]
    C --> P1["부랴트·투바·몽골계 나라가<br/>통일을 지지"]
    C --> P2["통일 외교전<br/>「몽골 통일」"]
    C --> P3["정복, 영유권, 종속국 등<br/>다른 방법"]

    P1 --> R1["형성할 때 통일 몽골에 합류"]:::good
    P2 --> R2["이기면 지지국·종속국·동맹의 땅을 뺀<br/>나머지 대상 주를 모두 합병"]:::good
    P3 --> R3["주를 직접 확보"]:::good

    R1 --> F{"대상 주 지역 9곳 중<br/>6곳 이상 장악"}:::ch
    R2 --> F
    R3 --> F
    F -- "국가 형성 화면에서 형성" --> Y(["통일 몽골 (YMU)"]):::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

통일 후보는 저널을 진행하는 몽골 하나뿐이다. 다른 나라는 후보가 될 수 없고 지지만 할 수 있다. 누가 지지할지는 관계와 태도, 국력에 따라 바닐라 AI가 정한다.

### 4.2 대상 주 지역 9곳

```mermaid
flowchart LR
    Y(["통일 몽골"]):::good --- A["할하<br/>우르가 · 울리아스타이"]
    Y --- B["서북<br/>투바 · 알타이"]
    Y --- C["남쪽<br/>내몽골 · 아랍선"]
    Y --- D["서쪽<br/>중가리아 · 청해"]
    Y --- E["북쪽<br/>부랴티야"]

    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

저널 지도에서는 몽골의 땅을 청록, 통일을 지지하는 나라의 땅을 황토, 나머지를 자주로 칠한다.

### 4.3 두 결말

```mermaid
flowchart TD
    J["전 몽골의 통합"]:::je --> Y{"통일 몽골을 형성"}:::ch

    Y -- "9곳을 모두 온전히 보유" --> E1["대몽골 · 307<br/>아홉 땅의 깃발"]:::good
    Y -- "그 밖" --> E2["전 몽골의 통합 · 306<br/>하나의 몽골"]:::good
    Y --> V["formation.17 (바닐라)<br/>통일 위신, 남은 고토에 영유권"]:::ev

    E1 --> N["초원 연맹의 통합 조건 충족"]:::je
    E2 --> N
    E1 --> P["통합 완료 90일 뒤 독립국이면<br/>초원 제국의 부활"]:::ev
    E2 --> P

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

저널은 통일 몽골을 형성할 때까지 이어진다. AI는 조건을 갖추면 통일 몽골을 형성한다.

형성하면 태그가 `MGL`에서 `YMU`로 바뀐다. 젭춘담바 계승, 복드 칸국, 산업 저널과 기업, 초원 연맹은 두 태그를 모두 몽골로 보므로 그대로 이어진다.

## 5. 산업

### 5.1 전몽골 통합 산업권

```mermaid
flowchart LR
    S["독립한 몽골"] --> J["전몽골 통합 산업권<br/>시작할 때 GDP의 1.5배가 목표"]:::je
    J -- "독립국으로 목표 달성" --> T["산업 도약"]:::good
    T -- "1일" --> E["519 새 산업 국가<br/>통합 산업 시장"]:::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

GDP는 몽골이 직접 다스리는 땅만 센다. 중간에 고르는 노선이나 사건은 없다.

### 5.2 몽골 산업 복합체 회사

```mermaid
flowchart LR
    T["전력 생산 기술"] --> C["몽골 산업 복합체를<br/>회사 화면에서 설립"]:::good
    U["우르가를 편입"] --> C
    G["우르가의 방직 공장 5단계"] --> C

    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

저널과 상관없이 세 조건을 모두 갖추면 바닐라 회사처럼 세울 수 있다. 주 문화가 몽골인 `MGL`과 `YMU`에만 나온다.

## 6. 칭기즈의 메아리: 초원 연맹

```mermaid
flowchart TD
    C["시작 조건<br/>통합 결말 또는 통합 대상 주 6곳 보유<br/>범민족주의, 미승인 지역국 이상<br/>평시, 행정력 0 이상, 본토 안정"] --> J["칭기즈의 메아리"]:::je
    J --> E400["400 오논강의 깃발들<br/>모든 후보국 초청"]:::ev
    J --> B1["버튼: 후보국 초청<br/>90일마다, 나라마다 한 번"]
    J --> B2["버튼: 초원에 밀사 파견<br/>러시아가 전쟁·혁명 중일 때, 10년마다"]
    B2 --> K["카자흐·키르기스 급진파와<br/>카자흐 분리 운동"]
    K -. "새 나라가 독립하면" .-> B1

    E400 -- "7일" --> E408{"408 초원 연맹의 초청<br/>(후보국이 선택)"}:::ch
    B1 -- "7일" --> E408
    E408 -- "참여" --> M["회원국<br/>독립국이면 방위 조약"]
    E408 -- "거절" --> N["다시 초청하지 않음"]:::bad
    M -. "연맹 탈퇴 버튼" .-> N

    M --> Q{"회원국 2개 이상"}:::ch
    Q --> E407["407 초원 헌장"]:::ev
    E407 --> E409{"409 말 위의 제국, 맹약의 연방"}:::ch
    E409 -- "제국" --> X1["거절한 나라의 수도에 영유권<br/>회원국 관계 −20"]:::good
    E409 -- "연방" --> X2["세력 블록이 없고 미승인 강대국 이상이면<br/>세력 블록 창설, 회원국 가입"]:::good

    J -. "몽골이 종속국이 되면" .-> F["저널 실패"]:::bad

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#000
```

후보국은 독립국이거나 몽골의 종속국이어야 한다. 다른 나라의 종속국은 독립한 뒤에 초청할 수 있다.

## 7. 초원 제국의 부활

「전 몽골의 통합」이 어느 결말로 끝나든 90일 뒤에 원정 제안을 한 번 받는다. 이때 종속국이면 기회를 잃는다. 제안이나 속행 여부를 결정하기 전에 종속국이 되어도 해당 이벤트가 취소된다. 「칭기즈의 메아리」와 함께 진행할 수 있고, 연맹의 결말(409)은 원정에 영향을 주지 않는다.

```mermaid
flowchart TD
    E1{"초원 제국의 부활"}:::ch
    E1 -- "거절" --> R["느슨한 고삐 · 10년"]:::good
    E1 -- "원정" --> J1["1. 하서로 가는 길"]:::je
    J1 --> E2{"하서의 문"}:::ch
    E2 -- "계속" --> J2["2. 장성을 넘어"]:::je
    J2 --> E3{"벽의 안쪽"}:::ch
    E3 -- "계속" --> J3["3. 칸의 도시"]:::je
    J3 --> E4{"칸의 도시에서"}:::ch
    E4 -- "계속" --> J4["4. 해 지는 초원"]:::je
    E2 -- "중단" --> H["멈춘 말 · 5년"]:::good
    E3 -- "중단" --> H
    E4 -- "중단" --> H
    J4 --> E5{"다시 선 제국"}:::ch
    E5 --> A["대칸의 위엄"]:::good
    E5 --> B["만호의 군대"]:::good
    E5 --> C["여러 신앙의 제국"]:::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

### 7.1 원정의 명분과 목표

원정을 거절하면 「느슨한 고삐」로 10년간 악명 발생이 10% 줄고 영향력이 10% 늘어난다. 수락하면 악명이 5 오르고, 네 단계의 목표지를 가진 외국과 관계가 각각 30 나빠진다.

각 단계가 시작되면 목표 지역에 **영유권**(게임 내 명분)을 얻어 주 반환을 요구할 수 있다. 이미 영유권이 있는 곳은 건너뛴다. AI 몽골은 그 단계의 목표지를 가진 외국을 정복 대상으로 삼는다. 관계 악화와 AI의 정복 대상 판정에서 몽골의 종속국, 조약항, 초원 연맹 회원국이 가진 서쪽 초원은 제외한다.

**현재 단계의 영토 조건과 군제 개혁을 모두 충족해야** 다음 단계로 넘어갈 수 있다. 몽골과 종속국의 땅을 합산하고, 4단계에서만 초원 연맹 회원국의 땅도 인정한다. 분할된 주는 따로 세고 조약항은 지도와 집계에서 뺀다. 서쪽 초원에 주가 6개면 5개, 7개면 6개가 필요하다.

| 단계 | 영유권을 얻는 주 지역 | 필요한 주 | 군제 개혁 | 연구 기술 | 플레이어의 최소 병종 비율 |
|---|---|---|---|---|---|
| 1. 하서로 가는 길 | 영하, 감숙 | 전부 | 달리는 포대 | 나폴레옹 전쟁 | 창기병 20%와 이동식·유산탄·공성 화포 중 하나 10% |
| 2. 장성을 넘어 | 산서, 성경, 길림 남부, 헤이룽장 남부 | 75% 이상 | 새 역참 | 병참 | 창기병 30% |
| 3. 칸의 도시 | 북경, 하북, 하남 | 전부 | 성벽을 여는 포 | 후장식 화포 | 유산탄·공성 화포 중 하나 20% |
| 4. 해 지는 초원 | 타림 분지, 일리, 키르기즈스탄, 페르가나, 시르다리야, 우즈베키스탄 | 75% 이상 | 큰 몰이 | 군사 통계 | 창기병 40%와 유산탄 화포·공성 화포·중전차 중 하나 20% |

개혁 버튼을 누를 때 창기병은 경전차로 대체할 수 있다. 병종별 비율을 합산하지 않으므로 유산탄 화포 10%와 공성 화포 10%로는 3단계 개혁을 할 수 없다. AI는 기술만 갖추면 된다.

### 7.2 개혁과 결말

- **진행 중**에는 「대칸의 길」로 군부 정치력이 단계별로 10·20·30·40%, 군사 연구 속도가 5·10·15·20% 오른다. 네 개혁을 모두 마치면 창기병 공격력은 총 45%, 유산탄·공성 화포 공격력은 30% 오르고 징집률은 15% 낮아진다.
- **1~3단계를 마칠 때마다** 「대칸의 발자국」으로 5년간 군부 지지 +3, 위신 +5%, 정통성 +10을 얻는다. 여기서 멈추면 「멈춘 말」로 5년간 군부 지지 −3, 악명 감소 속도 +25%, 정통성 +5가 추가된다.
- **진행 중 종속국이 되면** 원정은 실패한다. 실패하거나 스스로 멈춰도 이미 얻은 영유권과 영구 개혁은 남는다.
- **4단계를 마치면** 미승인국은 승인국이 되고 군주정의 국호는 「대몽골 제국」으로 바뀐다. 국가 태그는 `YMU`로 유지된다. 완주 이력은 국가 변수 `eafp_mgl_steppe_empire_restored`에 영구히 남으므로 완주 후 군주정으로 바꾸어도 새 국호를 쓴다. 「다시 선 제국」에서 다음 중 하나를 고른다.

| 선택 | 영구 효과 | 추가 효과 20년 |
|---|---|---|
| 대칸의 위엄 | 위신·권위 각각 +20% | 없음 |
| 만호의 군대 | 위신·권위 각각 +10% | 사기 손실 −10%, 사기 회복·사기 피해 각각 +10% |
| 여러 신앙의 제국 | 위신·권위 각각 +10% | 혼란 효과 −25%, 정복으로 생기는 급진파 −50%, 정통성 +10 |

## 8. 코드 위치

| 내용 | 파일 |
|---|---|
| 복원·통합·연맹·산업 저널과 원정 제안 예약 | [eafp_mongolia_journal_entries.txt](../common/journal_entries/eafp_mongolia_journal_entries.txt) |
| 원정 저널 4개와 지도 | [eafp_mongolia_steppe_empire.txt](../common/journal_entries/eafp_mongolia_steppe_empire.txt) |
| 원정 목표 지역과 저널 묶음 | [eafp_geographic_regions.txt](../common/geographic_regions/eafp_geographic_regions.txt), [eafp_journal_entries.txt](../common/journal_entry_groups/eafp_journal_entries.txt) |
| 원정 이벤트 (`eafp_mgl_empire.1`~`5`) | [eafp_mongolia_steppe_empire.txt](../events/eafp_mgl_events/eafp_mongolia_steppe_empire.txt) |
| 원정 문구 | [한국어](../localization/korean/eafp_mongolia_steppe_empire_l_korean.yml), [영어](../localization/english/eafp_mongolia_steppe_empire_l_english.yml), [중국어 간체](../localization/simp_chinese/eafp_mongolia_steppe_empire_l_simp_chinese.yml) |
| 정치·외교 이벤트 (103~409) | [eafp_mongolia_politics.txt](../events/eafp_mgl_events/eafp_mongolia_politics.txt) |
| 새 산업 국가 이벤트 (519) | [eafp_mongolia_industry_and_crises.txt](../events/eafp_mgl_events/eafp_mongolia_industry_and_crises.txt) |
| 연맹과 군제 개혁 버튼 | [eafp_mongolia_buttons.txt](../common/scripted_buttons/eafp_mongolia_buttons.txt) |
| 군제 개혁과 원정 보상 등 수정치 | [eafp_mongolia_modifiers.txt](../common/static_modifiers/eafp_mongolia_modifiers.txt) |
| 계승, 즉위, 연맹 초청 효과 | [eafp_mongolia_effects.txt](../common/scripted_effects/eafp_mongolia_effects.txt) |
| 통합 진행도의 주 수 | [eafp_mongolia_values.txt](../common/script_values/eafp_mongolia_values.txt) |
| 몽골(`MGL`·`YMU`) 판정, 연맹 후보 판정 | [eafp_mongolia_triggers.txt](../common/scripted_triggers/eafp_mongolia_triggers.txt) |
| 몽골 산업 복합체 회사 | [eafp_mongolia_companies.txt](../common/company_types/eafp_mongolia_companies.txt) |
| 통일 몽골 형성 조건 | [eafp_mgl_formations.txt](../common/country_formation/eafp_mgl_formations.txt) |
| 통일·지도력 외교전 | [eafp_diplomatic_plays.txt](../common/diplomatic_plays/eafp_diplomatic_plays.txt) |
| `YMU` 정의, 깃발, 국호 | [eafp_countries.txt](../common/country_definitions/eafp_countries.txt), [eafp_mgl_flag_definitions.txt](../common/flag_definitions/eafp_mgl_flag_definitions.txt), [eafp_china.txt](../common/dynamic_country_names/eafp_china.txt) |
| 청의 외몽골 흡수 | [eafp_military_headquarters_decision.txt](../common/decisions/eafp_military_headquarters_decision.txt), [eafp_chi_military_headquarters_events.txt](../events/eafp_chi_events/eafp_chi_military_headquarters_events.txt) |
| 청 붕괴 때 처리 | [eafp_china_effects.txt](../common/scripted_effects/eafp_china_effects.txt), [warlord_china_events.txt](../events/warlord_china_events.txt) |
| 「중원의 그림자」 | [eafp_chinese_rule.txt](../common/journal_entries/eafp_chinese_rule.txt) |
