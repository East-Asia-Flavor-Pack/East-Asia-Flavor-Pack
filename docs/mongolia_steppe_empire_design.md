# 「초원 제국의 부활」 상세 설계서

> **구현 완료.** 실제 분기와 파일 위치는 [몽골 콘텐츠 흐름도](mongolia_content.md#7-초원-제국의-부활)에 정리했다. 14~15절은 설계 당시의 코드와 문안이다. 구현 과정에서 조약항과 서부 연맹 영토에 대한 예외를 지도와 외교에도 적용했고, 선택을 기다리는 동안 종속국이 되면 원정 제안을 취소하도록 했다.
>
> **전제:** 몽골 콘텐츠가 통일 몽골(`YMU`) 형성까지 정리된 상태. 할하의 경계 확정, 산업 노선, 첫 내각, 사절 파견은 이미 없다. 현재 흐름은 [mongolia_content.md](mongolia_content.md)에 있다.
>
> **기준 버전:** Victoria 3 1.15.3, 작성일 2026-12-25

## 목차

1. [한눈에 보기](#1-한눈에-보기)
2. [요구 사항과 설계 원칙](#2-요구-사항과-설계-원칙)
3. [바닐라 스페인에서 가져온 것](#3-바닐라-스페인에서-가져온-것)
4. [전체 흐름](#4-전체-흐름)
5. [역사와 지도 맞추기](#5-역사와-지도-맞추기)
6. [단계별 상세](#6-단계별-상세)
7. [군제 개혁과 수정치](#7-군제-개혁과-수정치)
8. [군사 기술](#8-군사-기술)
9. [정복 비용과 상대](#9-정복-비용과-상대)
10. [이벤트](#10-이벤트)
11. [AI 몽골](#11-ai-몽골)
12. [상태가 바뀔 때](#12-상태가-바뀔-때)
13. [다른 콘텐츠와의 관계](#13-다른-콘텐츠와의-관계)
14. [파일별 구현](#14-파일별-구현)
15. [문구 전문](#15-문구-전문)
16. [검증 계획](#16-검증-계획)
17. [작업 분담](#17-작업-분담)
18. [남은 결정과 조절할 수치](#18-남은-결정과-조절할-수치)
19. [부록: 근거](#19-부록-근거)

---

## 1. 한눈에 보기

통일 몽골이 옛 초원 제국의 길을 다시 걷는 정복 콘텐츠다. 통일이 끝나고 90일 뒤 이벤트 하나가 떠서 그 길로 갈지 묻는다. 가기로 하면 목표가 한 단계씩 네 번 주어진다.

```mermaid
flowchart LR
    U["전 몽골의 통합 완료"]:::je -- "90일" --> C{"초원 제국의 부활"}:::ch
    C -- "거절" --> N["느슨한 고삐<br/>10년"]:::good
    C -- "제국의 길" --> S1["1 하서로 가는 길"]:::je
    S1 --> S2["2 장성을 넘어"]:::je
    S2 --> S3["3 칸의 도시"]:::je
    S3 --> S4["4 해 지는 초원"]:::je
    S4 --> E["다시 선 제국<br/>대몽골 제국"]:::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 단계 | 정복할 땅 | 완료 기준 | 군제 개혁 | 필요한 기술 | 필요한 군대 구성 |
|---|---|---|---|---|---|
| 1. 하서로 가는 길 | 영하, 감숙 | 모든 주 | 달리는 포대 | 나폴레옹 전쟁 | 창기병 20%, 화포 10% |
| 2. 장성을 넘어 | 산서, 성경, 길림 남부, 헤이룽장 남부 | 75% (네 곳 중 세 곳) | 새 역참 | 병참 | 창기병 30% |
| 3. 칸의 도시 | 북경, 하북, 하남 | 모든 주 | 성벽을 여는 포 | 후장식 화포 | 유산탄·공성 화포 20% |
| 4. 해 지는 초원 | 타림 분지, 일리, 키르기즈스탄, 페르가나, 시르다리야, 우즈베키스탄 | 75% | 큰 몰이 | 군사 통계 | 창기병 40%, 유산탄·공성 화포 20% |

각 단계는 **정복과 군제 개혁을 모두 마쳐야** 끝난다. 정복한 땅은 종속국이 가져도 되고, 외국 조약항은 세지 않는다. 단계가 끝날 때마다 다음 단계로 갈지, 거기서 멈출지 고를 수 있다.

## 2. 요구 사항과 설계 원칙

### 2.1 요구 사항이 반영된 곳

| 요구 | 반영한 방식 | 절 |
|---|---|---|
| 옛 제국의 부활을 꿈꾸는 콘텐츠 | 이벤트 5개, 저널 4개로 된 정복 연쇄 | 4, 6 |
| 원나라를 직접 말하지 않고 「초원 제국의 부활」처럼 표현 | 이름과 문구 어디에도 왕조 이름이 없다. 북경은 초원에서 부르던 「칸의 도시」로만 나온다 | 5, 15 |
| 바닐라 스페인 콘텐츠 참고 | 신대륙의 선택 이벤트와 아프리카의 4단계 정복 저널을 합쳤다 | 3 |
| 이벤트 하나로 갈지 말지 선택 | `eafp_mgl_empire.1` | 10 |
| 보병 대신 기병을 강화하고 포병과 결합 | 군제 개혁 네 번으로 창기병과 화포 수정치가 영구히 쌓인다. 첫 개혁은 보병 징집을 줄인다 | 7 |
| 군사 기술 연구 | 단계마다 기술 하나가 개혁의 조건이다. 진행 중에는 군사 연구 속도도 오른다 | 8 |
| 위대한 정복을 차근차근, 4단계 정도로 | 한 단계를 끝내야 다음 목표와 영유권이 주어진다 | 6, 9 |

### 2.2 설계 원칙

1. **바닐라 기본 트리거와 효과를 저널·이벤트 안에 바로 쓴다.** 새 scripted trigger, scripted effect, script value는 하나도 만들지 않는다. 지도 표시에서만 이미 있는 `is_eafp_mongolia`를 쓴다.
2. **한 단계에는 할 일이 두 가지뿐이다.** 군대를 바꾸고, 땅을 얻는다.
3. **멈출 자유를 준다.** 단계가 끝날 때마다 멈춤 선택지가 있고, 고르면 쓸모 있는 보상을 준다.
4. **시간 제한을 두지 않는다.** 스페인 아프리카 저널에는 단계마다 10년 제한과 벌점이 있지만, 스페인의 재정복 저널에는 없다. 몽골은 인구가 적고 휴전 5년을 여러 번 기다려야 해서 재정복 쪽을 따랐다.
5. **역사의 순서와 지도의 순서를 맞춘다.** 네 단계는 칭기즈 칸이 실제로 나아간 순서다.

### 2.3 첫 초안에서 바뀐 점

검증하면서 다섯 군데를 고쳤다.

| 항목 | 초안 | 확정 | 까닭 |
|---|---|---|---|
| 타림 분지 | 1단계 | 4단계 | 카슈가르는 1209년이 아니라 1218년 무렵에 얻은 땅이다. 게임에서도 중국이 아니라 신강(`XIN`)이 가지고 있다. 옮기면 1단계 상대가 하나로 줄어든다 |
| 4단계 기술 | 모의 전투 (4시대) | 군사 통계 (3시대) | 앞 시대 기술을 건너뛰면 추가 비용이 크게 붙는다. 8.2절 참고 |
| 2·4단계 완료 기준 | 모든 주 | 75% | 성경을 조선·일본·러시아가 차지하면 한 곳 때문에 전체가 막힌다 |
| 성벽을 여는 포 | `unit_offense_developed_mult` | `unit_kill_rate_add` | 앞의 키는 바닐라에서 이름표 용도로만 쓰여 효과를 확신할 수 없다. 뒤의 키는 군사 기술 세 개가 쓴다 |
| 달리는 포대 | 공격력 +10% | +15% | 첫 개혁의 효과가 너무 작아 체감하기 어려웠다 |

## 3. 바닐라 스페인에서 가져온 것

스페인에는 정복 콘텐츠가 두 갈래 있다. 하나는 이벤트로 길을 고르게 하고, 다른 하나는 목표를 하나씩 준다.

```mermaid
flowchart TB
    subgraph A["신대륙: 길을 고른다"]
        A1["이벤트 1<br/>옛 식민지를 어떻게 할까"]:::ev --> A2["화해<br/>AI 가중치 15"]:::good
        A1 --> A3["재정복<br/>AI 가중치 1"]:::je
        A3 --> A4["버튼으로 부왕령을 하나씩 복원"]:::je --> A5["위신·권위 +20%<br/>또는 절반 + 군대 사기"]:::good
    end
    subgraph B["아프리카: 하나씩 준다"]
        B1["테투안"]:::je --> B2["서사하라"]:::je --> B3["기니"]:::je --> B4["모로코"]:::je
    end
    A --> M["몽골: 고른 뒤 하나씩 준다"]:::good
    B --> M

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 스페인의 요소 | 바닐라의 내용 | 몽골에 옮긴 방식 |
|---|---|---|
| 선택 이벤트 | 화해가 기본, 재정복은 악명 +10과 관련국 관계 −30 | 지키기가 기본, 제국의 길은 악명 +5와 대상 땅 소유국 관계 −30 |
| 영유권 | 단계를 시작할 때 목표 땅에 준다 | 같다. 이미 가진 영유권은 건너뛴다 |
| 커지는 저널 수정치 | 군부 정치력 +10%가 단계마다 1·2·3·4배 | 같은 배율에 군사 연구 속도 +5%를 더했다 |
| 단계 사이의 이벤트 | 계속하거나 멈춘다. 멈추면 군부 지지와 정통성이 크게 떨어진다 | 같은 구조지만 멈춤이 벌이 되지 않게 했다. 군부 지지는 −3, 대신 악명이 빨리 줄고 정통성이 오른다 |
| 단계 완료 보상 | 군부 지지 +3, 위신 +5%, 정통성 +10을 5년 | 수치까지 같다 |
| 버튼 | 부왕령을 다시 세우는 버튼을 단계마다 누른다 | 군제 개혁 버튼을 단계마다 누른다 |
| 마지막 이벤트 | 위신·권위 +20%, 또는 절반과 군대 사기 보너스 | 같다. 통치 쪽 선택지를 하나 더했다 |
| 시간 제한 10년과 실패 이벤트 | 아프리카에만 있다 | 옮기지 않았다 |
| 미리 보여 주는 가짜 저널 | 선택 이벤트를 예고한다 | 옮기지 않았다. 「전 몽골의 통합」 완료 효과에 이벤트가 표시되므로 따로 예고할 필요가 없다 |
| 외교 촉매 | 관계국 AI를 움직이는 보조 효과 | 옮기지 않았다. 관계 −30과 악명으로 충분하다 |

## 4. 전체 흐름

### 4.1 선택부터 결말까지

```mermaid
flowchart TD
    U(["전 몽골의 통합 완료<br/>결말 306 또는 307"]):::je -- "90일" --> E1{"이벤트 1<br/>초원 제국의 부활"}:::ch
    E1 -- "나라를 지킨다" --> N["느슨한 고삐 10년<br/>악명 발생 −10%, 영향력 +10%<br/>다시 묻지 않음"]:::good
    E1 -- "제국의 길" --> P["악명 +5<br/>대상 땅 소유국과 관계 −30"]:::bad

    P --> J1["1단계 저널"]:::je --> E2{"이벤트 2"}:::ch
    E2 -- "계속" --> J2["2단계 저널"]:::je --> E3{"이벤트 3"}:::ch
    E3 -- "계속" --> J3["3단계 저널"]:::je --> E4{"이벤트 4"}:::ch
    E4 -- "계속" --> J4["4단계 저널"]:::je --> R["국호 「대몽골 제국」<br/>승인국 지위"]:::good
    R --> E5{"이벤트 5<br/>제국을 무엇으로 묶을까"}:::ch

    E2 -- "멈춤" --> H["멈춘 말 5년<br/>얻은 땅과 개혁은 그대로"]:::good
    E3 -- "멈춤" --> H
    E4 -- "멈춤" --> H

    E5 --> R1["대칸의 위엄"]:::good
    E5 --> R2["위엄 절반 + 만호의 군대"]:::good
    E5 --> R3["위엄 절반 + 여러 신앙의 제국"]:::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#000
```

### 4.2 한 단계 안에서 일어나는 일

```mermaid
flowchart LR
    S["단계 시작<br/>영유권 획득<br/>저널 추가"]:::je --> T["기술 연구"] --> C["창기병과 화포<br/>비율 맞추기"] --> B["군제 개혁 버튼"]:::ch --> M["영구 수정치"]:::good
    S --> W["반환을 요구하는 전쟁"] --> L["목표 땅 확보"]:::good
    M --> D{"둘 다 끝났나"}:::ch
    L --> D
    D -- "예" --> E["완료 보상과 다음 이벤트"]:::good
    M -. "전쟁이 쉬워짐" .-> W

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

두 가지 일은 순서가 정해져 있지 않다. 다만 개혁을 먼저 끝내면 수정치를 얻은 채로 전쟁에 나갈 수 있다. 버튼은 전쟁 중에도 누를 수 있다.

## 5. 역사와 지도 맞추기

### 5.1 원정의 순서

| 단계 | 본뜬 원정 | 게임의 주 지역 | 문구에 쓴 지명 |
|---|---|---|---|
| (통일) | 1206년 초원 통일 | 우르가, 울리아스타이 등 9곳 | |
| 1 | 1209년 하서의 서하 원정 | 영하, 감숙 | 난주, 돈황 |
| 2 | 1211년부터의 금 원정 전반 | 산서, 만주 세 곳 | 대동, 요양, 만주의 숲 |
| 3 | 1215년 금의 중도 함락 | 북경, 하북, 하남 | 북경의 성문, 황하 |
| 4 | 1218년 카슈가르, 1219~1220년 서방 원정 | 타림 분지와 중앙아시아 다섯 곳 | 타림, 일리, 투르크스탄, 사마르칸트 |

### 5.2 역사 지점이 게임의 어느 주에 들어가나

도시의 위도·경도를 게임 지도의 좌표로 바꿔 대조했다.

| 지점 | 게임의 주 지역 | 단계 |
|---|---|---|
| 중흥부(은천, 서하의 수도) | 영하 | 1 |
| 무위, 장액, 주천, 가욕관, 돈황, 옥문관 | 감숙 | 1 |
| 대동(금의 서경) | 산서 | 2 |
| 요양(금의 동경), 심양 | 성경 | 2 |
| 하일라르 | 헤이룽장 남부 | 2 |
| 야호령, 장가구, 거용관, 산해관 | 북경 | 3 |
| 보정, 정정 | 하북 | 3 |
| 개봉, 낙양 | 하남 | 3 |
| 카슈가르, 호탄, 야르칸드, 쿠차 | 타림 분지 | 4 |
| 알말리크, 카얄리크 | 일리 | 4 |
| 발라사군, 이식쿨 | 키르기즈스탄 | 4 |
| 오트라르, 투르크스탄, 잔드 | 시르다리야 | 4 |
| 호젠드, 타슈켄트 | 페르가나 | 4 |
| 부하라, 사마르칸트 | 우즈베키스탄 | 4 |
| 투르판, 비슈발리크(위구르의 땅) | 중가리아 | 통일 대상 |
| 우르겐치 | 호라즘 | 대상 아님 |

야호령과 거용관은 게임에서 북경에 속한다. 그래서 2단계 문구에서는 이 두 이름을 쓰지 않았다.

### 5.3 땅이 이어지는가

대상 주는 모두 몽골 땅이나 앞 단계의 땅과 맞닿아 있다. 따로 떨어진 곳은 없다.

```mermaid
flowchart LR
    M(["통일 몽골"]):::good --- G["감숙"]:::s1 --- N["영하"]:::s1
    M --- SX["산서"]:::s2
    M --- SJ["성경"]:::s2 --- SM["길림 남부"]:::s2 --- NM["헤이룽장 남부"]:::s2
    M --- NM
    SX --- ZL["하북"]:::s3 --- HN["하남"]:::s3
    M --- BJ["북경"]:::s3 --- ZL
    M --- IL["일리"]:::s4 --- KG["키르기즈스탄"]:::s4 --- FG["페르가나"]:::s4 --- UZ["우즈베키스탄"]:::s4
    IL --- SY["시르다리야"]:::s4 --- UZ
    M --- TR["타림 분지"]:::s4 --- KG

    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
    classDef s1 fill:#fef3c7,stroke:#b45309,color:#000
    classDef s2 fill:#fed7aa,stroke:#c2410c,color:#000
    classDef s3 fill:#fecaca,stroke:#b91c1c,color:#000
    classDef s4 fill:#bfdbfe,stroke:#1d4ed8,color:#000
```

감숙과 타림 분지, 일리는 중가리아를 가지고 있어야 몽골과 넓게 이어진다. 통일 때 중가리아를 얻지 않았다면 감숙은 아랍선이나 울리아스타이를 거쳐 닿을 수 있지만, 서쪽으로 가려면 중가리아가 사실상 필요하다.

### 5.4 문구에 쓸 때 조심할 점

- **요양 함락의 연도는 쓰지 않는다.** 제베가 거짓으로 물러났다가 되돌아와 요양을 빼앗은 일은 널리 알려졌지만, 자료마다 1211년, 1212년, 1213년으로 갈린다.
- **카슈가르는 1218년 무렵으로 본다.** 일부 자료는 1217년으로 적는다. 제베가 신앙의 자유를 알렸다는 이야기는 5번 이벤트의 「저마다의 신과 법을 그대로 두라」의 바탕이다.
- 서하 원정(1209년)과 중도 함락(1215년)은 널리 쓰이는 연도이나 이번 검색에서는 따로 확인하지 못했다. 게임 문구에는 연도가 나오지 않는다.
- 「말 위에서 얻은 땅을 말 위에서 다스릴 수는 없다」는 한나라 육가의 말에서 나온 오래된 표현이다. 특정 왕조를 가리키지 않아 써도 된다.

자료: [Jebe](https://en.wikipedia.org/wiki/Jebe), [Mongol conquest of the Jin dynasty](https://en.wikipedia.org/wiki/Mongol_conquest_of_the_Jin_dynasty), [Battle of Yehuling](https://en.wikipedia.org/wiki/Battle_of_Yehuling), [Mongol conquest of the Qara Khitai](https://en.wikipedia.org/wiki/Mongol_conquest_of_the_Qara_Khitai), [Kuchlug](https://en.wikipedia.org/wiki/Kuchlug)

## 6. 단계별 상세

악명과 책략은 1836~1882년 사이의 1.15 플레이 세이브 여섯 개에 들어 있는 인구와 GDP로 계산한 값이다. 계산 방법은 9.1절에 있다.

### 6.1 1단계: 하서로 가는 길

```mermaid
flowchart LR
    S["이벤트 1에서 제국의 길"]:::ch --> C["영하·감숙에 영유권"]:::good
    C --> A["달리는 포대<br/>나폴레옹 전쟁<br/>창기병 20%, 화포 10%"]:::je
    C --> B["영하·감숙의 모든 주"]:::je
    A --> D["대칸의 발자국 5년"]:::good
    B --> D
    D --> N["이벤트 2 하서의 문"]:::ev

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 항목 | 내용 |
|---|---|
| 저널 | `je_eafp_mgl_empire_hexi` |
| 진행 중 효과 | 군부 정치력 +10%, 군사 연구 속도 +5% |
| 상대 | 온전한 청이면 청, 중국이 쪼개진 뒤면 서북 군벌(`XIB`) 하나 |
| 비용 | 악명 12~15, 책략 50 |
| 예상 전쟁 | 1번. 지역 강국의 책략 60으로 두 주를 한 번에 요구할 수 있다 |
| 얻는 것 | 인구 약 1,600만 명. 통일 몽골 인구의 세 배 안팎이 한꺼번에 들어온다 |

첫 단계라 목표를 두 곳으로 줄였다. 중국이 쪼개진 뒤라면 상대도 하나뿐이어서 연쇄 전체를 익히는 연습이 된다.

### 6.2 2단계: 장성을 넘어

```mermaid
flowchart LR
    S["이벤트 2에서 계속"]:::ch --> C["산서·만주에 영유권"]:::good
    C --> A["새 역참<br/>병참<br/>창기병 30%"]:::je
    C --> B["네 곳 중 세 곳 이상"]:::je
    A --> D["대칸의 발자국 5년"]:::good
    B --> D
    D --> N["이벤트 3 벽의 안쪽"]:::ev

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 항목 | 내용 |
|---|---|
| 저널 | `je_eafp_mgl_empire_beyond_the_wall` |
| 진행 중 효과 | 군부 정치력 +20%, 군사 연구 속도 +10% |
| 상대 | 산서는 청이나 산서 군벌(`SHN`). 만주는 만주 장군부(`MCH`)·청·조선 가운데 하나이거나 여럿 |
| 비용 | 네 곳 전부면 악명 16~34, 책략 100. 세 곳만이면 책략 75 |
| 예상 전쟁 | 1~2번 |
| 얻는 것 | 인구 약 3,000만~3,400만 명, 만주의 철과 목재 |

**네 곳 중 세 곳**이면 되므로 가장 까다로운 곳 하나를 건너뛸 수 있다. 조선이나 러시아, 일본이 성경을 쥐고 있는 판에서 이 여유가 중요하다. 성경에는 포트 아서가 있어 외국 조약항이 생기기 쉬운데, 조약항은 처음부터 세지 않는다.

### 6.3 3단계: 칸의 도시

```mermaid
flowchart LR
    S["이벤트 3에서 계속"]:::ch --> C["북경·하북·하남에 영유권"]:::good
    C --> A["성벽을 여는 포<br/>후장식 화포<br/>유산탄·공성 화포 20%"]:::je
    C --> B["북경·하북·하남의 모든 주"]:::je
    A --> D["대칸의 발자국 5년"]:::good
    B --> D
    D --> N["이벤트 4 칸의 도시에서"]:::ev

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 항목 | 내용 |
|---|---|
| 저널 | `je_eafp_mgl_empire_city_of_the_khan` |
| 진행 중 효과 | 군부 정치력 +30%, 군사 연구 속도 +15% |
| 상대 | 청이거나, 북경·하북의 중화민국(`ROC`)과 하남 군벌(`HEN`) |
| 비용 | 악명 30~33, 책략 75. 북경은 수도라서 악명이 두 배로 계산된다 |
| 예상 전쟁 | 비승인 강국(책략 75)이면 1번, 지역 강국(60)이면 2번 |
| 얻는 것 | 인구 약 4,500만~5,000만 명과 화북의 공업 지대 |

이 단계만은 75%가 아니라 전부를 요구한다. 북경이 빠진 채 끝나면 이름과 맞지 않기 때문이다.

### 6.4 4단계: 해 지는 초원

```mermaid
flowchart LR
    S["이벤트 4에서 계속"]:::ch --> C["서쪽 여섯 곳에 영유권"]:::good
    C --> A["큰 몰이<br/>군사 통계<br/>창기병 40%, 화포 20%"]:::je
    C --> B["대상 주의 75% 이상<br/>연맹 회원국 땅도 인정"]:::je
    A --> D["국호 변경, 승인국 지위"]:::good
    B --> D
    D --> N["이벤트 5 다시 선 제국"]:::ev

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 항목 | 내용 |
|---|---|
| 저널 | `je_eafp_mgl_empire_sunset_steppe` |
| 진행 중 효과 | 군부 정치력 +40%, 군사 연구 속도 +20% |
| 상대 | 타림 분지는 신강(`XIN`). 나머지는 1850~60년대 이후 대부분 러시아 |
| 비용 | 악명 7~13, 책략 91~125. 인구가 적고 러시아가 편입하지 않은 땅이라 악명은 가장 낮다 |
| 예상 전쟁 | 신강 1번, 러시아 1~2번 |
| 얻는 것 | 인구 약 300만~550만 명. 땅의 값보다 상대가 열강이라는 점이 이 단계의 무게다 |

앞의 세 단계가 많은 땅과 인구를 주고, 마지막 단계는 그 힘으로 열강과 겨루게 한다. 키르기즈스탄은 러시아와 신강이 나눠 가진 경우가 많아 실제 주는 일곱 개일 수 있다. 여섯 곳이면 다섯, 일곱 개면 여섯을 가지면 75%를 넘는다.

초원 연맹 회원국의 땅을 인정하므로, 연맹을 먼저 넓힌 플레이어는 전쟁을 덜 하고도 끝낼 수 있다.

## 7. 군제 개혁과 수정치

### 7.1 쌓이는 모양

```mermaid
flowchart TB
    R1["1 달리는 포대<br/>기병 네 병종과 초기 화포 +15%<br/>징집 −15%"]:::r1 --> R2["2 새 역참<br/>창기병 +10%<br/>동원·이동 +20%, 보급 소모 −10%"]:::r2
    R2 --> R3["3 성벽을 여는 포<br/>유산탄·공성 +20%, 이동식 +10%<br/>살상률 +5%p"]:::r3
    R3 --> R4["4 큰 몰이<br/>창기병 +20%, 유산탄·공성 +10%<br/>사기 피해 +10%, 점령 +20%"]:::r4
    R4 --> T["합계<br/>창기병 +45%<br/>유산탄·공성 화포 +30%"]:::good

    classDef r1 fill:#fef3c7,stroke:#b45309,color:#000
    classDef r2 fill:#fed7aa,stroke:#c2410c,color:#000
    classDef r3 fill:#fecaca,stroke:#b91c1c,color:#000
    classDef r4 fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

네 개혁은 모두 **영구 수정치**다. 중간에 멈추거나 저널이 실패해도 이미 얻은 개혁은 남는다.

| 개혁 | 옛 제도와 새 기술의 짝 | 성격 |
|---|---|---|
| 달리는 포대 | 말 위의 전투 + 기마포병 | 기병과 화포를 처음으로 묶는다. 대가로 징집 보병이 준다 |
| 새 역참 | 역참 + 전신과 창고 | 멀리, 빨리 간다 |
| 성벽을 여는 포 | 성을 쌓던 장인을 데려다 쓴 공성술 + 후장포 | 화포가 주역이 된다 |
| 큰 몰이 | 겨울 몰이사냥 + 숫자로 적는 기동 훈련 | 기병과 화포가 함께 완성된다 |

### 7.2 누적 수치

| 병종 | 1단계 뒤 | 2단계 뒤 | 3단계 뒤 | 4단계 뒤 |
|---|---|---|---|---|
| 창기병 공격 | +15% | +25% | +25% | **+45%** |
| 후사르·드라군·흉갑기병 공격 | +15% | +15% | +15% | +15% |
| 대구경 화포 공격 | +15% | +15% | +15% | +15% |
| 이동식 화포 공격 | +15% | +15% | +25% | +25% |
| 유산탄·공성 화포 공격 | | | +20% | **+30%** |
| 징집률 | −15% | −15% | −15% | −15% |

### 7.3 병종 능력치

| 병종 | 해금 기술 | 공격 | 방어 | 살상률 | 점령 | 유지에 드는 물자 |
|---|---|---|---|---|---|---|
| 창기병 | 나폴레옹 전쟁 | 30 | 20 | +5%p | +30% | 곡물 2, 소화기 2, 철 2 |
| 경전차 | 기갑 | 45 | 45 | | +30% | 전차 2, 화포 2, 석유 2, 탄약 2, 무전기 2 |
| 이동식 화포 | 나폴레옹 전쟁 | 30 | 15 | +20%p | | 화포 2 |
| 유산탄 화포 | 후장식 화포 | 45 | 25 | +30%p | | 화포 3, 탄약 3 |
| 공성 화포 | 종심 방어 | 55 | 30 | +25%p | | 화포 4, 탄약 4, 무전기 1 |
| 전열 보병 | 전열 보병 | 20 | 25 | | | 소화기 1 |
| 산개 보병 | 일반 참모 | 25 | 35 | | | 소화기 2, 탄약 1 |
| 참호 보병 | 참호 | 30 | 40 | | | 소화기 3, 탄약 2 |
| 보병 분대 | 부사관 훈련 | 40 | 50 | | | 소화기 3, 탄약 3, 무전기 1 |

### 7.4 같은 시대 군대와 견주기

대대 비율에 따라 공격력과 방어력을 평균한 값이다. 지휘관, 기술, 보급, 동원 옵션은 넣지 않았다.

| 단계 | 우리 군대 | 개혁 전 공격 | 개혁 뒤 공격 | 방어 | 견줄 군대 | 공격 / 방어 |
|---|---|---|---|---|---|---|
| 1 | 창기병 30, 이동식 15, 전열 55 | 24.5 | **26.5** | 22.0 | 전열 80, 이동식 20 | 22.0 / 23.0 |
| 2 | 창기병 40, 이동식 20, 전열 40 | 26.0 | **29.9** | 21.0 | 산개 75, 이동식 25 | 26.2 / 30.0 |
| 3 | 창기병 40, 유산탄 30, 산개 30 | 33.0 | **38.7** | 26.0 | 산개 70, 유산탄 30 | 31.0 / 32.0 |
| 4 | 창기병 50, 유산탄 30, 산개 20 | 33.5 | **44.3** | 24.5 | 참호 70, 유산탄 30 | 34.5 / 35.5 |
| 4 | 창기병 50, 공성 30, 참호 20 | 37.5 | **49.2** | 27.0 | 분대 70, 공성 30 | 44.5 / 44.0 |

**공격은 같은 시대의 최신 보병 군대보다 11~28% 세고, 방어는 4~39% 약하다.** 밀고 들어가면 이기고, 버티면 진다. 기병으로 정복하는 제국이라는 주제와 맞는 군대다. 청의 1836년 군대(비정규 보병 85, 후사르 15)는 공격 10.8, 방어 10.0에 지나지 않는다.

### 7.5 군대 구성 조건

`country_army_unit_type_fraction`은 병종 하나의 비율만 잰다. 그래서 조건도 병종 하나를 기준으로 했다.

- **기병은 창기병으로 센다.** 창기병은 나폴레옹 전쟁부터 기갑까지 가장 좋은 기병이다. 기갑을 연구한 뒤에는 경전차로 대신 채울 수 있다.
- **화포는 그 단계에서 쓸 만한 병종 가운데 하나가 비율을 채우면 된다.** 유산탄 15%와 공성 15%처럼 반씩 나누면 어느 쪽도 20%가 안 되므로 통과하지 못한다. 툴팁에는 병종마다 줄이 나뉘어 보인다.
- 몽골은 1836년에 대대가 하나도 없이 시작한다. 군대를 처음부터 새로 만들기 때문에 구성을 맞추는 부담이 다른 나라보다 작다.
- 비율의 분모에 징집 대대가 들어가는지는 문서로 확인할 수 없었다. 게임에서 꼭 볼 항목이다.

### 7.6 그 밖의 수정치

| 이름 | 언제 | 효과 | 기간 |
|---|---|---|---|
| 대칸의 길 | 저널이 진행되는 동안 | 군부 정치력 +10%, 군사 연구 속도 +5% (단계 수만큼 곱함) | 저널이 끝날 때까지 |
| 대칸의 발자국 | 1~3단계 완료 | 군부 지지 +3, 위신 +5%, 정통성 +10 | 5년 |
| 멈춘 말 | 중간에 멈춤 | 군부 지지 −3, 악명 감소 +25%, 정통성 +5 | 5년 |
| 느슨한 고삐 | 처음부터 거절 | 악명 발생 −10%, 영향력 +10% | 10년 |
| 대칸의 위엄 | 마지막 이벤트 | 위신 +20%, 권위 +20% (b·c를 고르면 절반) | 영구 |
| 만호의 군대 | 마지막 선택 b | 사기 손실 −10%, 사기 회복 +10%, 사기 피해 +10% | 20년 |
| 여러 신앙의 제국 | 마지막 선택 c | 혼란 효과 −25%, 정복으로 생기는 급진파 −50%, 정통성 +10 | 20년 |

## 8. 군사 기술

### 8.1 연구 순서

```mermaid
flowchart LR
    ST(["시작할 때 가진 기술<br/>상비군, 군사 훈련, 총기 제작, 화포"]):::good
    ST --> MS["의무 복무"] --> LI["전열 보병"] --> NW["나폴레옹 전쟁<br/>1단계"]:::je
    LI --> AR["예비군"] --> LO["병참<br/>2단계"]:::je
    NW --> LO
    ST --> PC["뇌관"] --> RI["강선"] --> BL["후장식 화포<br/>3단계"]:::je
    ST --> SG["유탄포"] --> BL
    AR --> GS["일반 참모"] --> ML["군사 통계<br/>4단계"]:::je
    LO --> ET["전보"] --> ML

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

### 8.2 비용

시대별 기본 비용은 7,500 / 10,000 / 12,500 / 15,000 / 17,500이다. 여기에 **앞 시대의 군사 기술을 연구하지 않았으면 하나마다 기술 비용의 25%가 시대 차이만큼 더 붙는다**(`TECH_AHEAD_OF_TIME_PENALTY_FACTOR`). 해군 기술도 군사 기술이라 함께 센다.

| 기술 | 시대 | 1836년 상태에서 새로 필요한 기술 | 기본 비용 합계 |
|---|---|---|---|
| 나폴레옹 전쟁 | 1 | 의무 복무, 전열 보병, 나폴레옹 전쟁 | 22,500 |
| 병참 | 2 | 예비군, 병참 | 17,500 |
| 후장식 화포 | 3 | 뇌관, 강선, 유탄포, 후장식 화포 | 42,500 |
| 군사 통계 | 3 | 일반 참모, 전보, 군사 통계 | 35,000 |

| 연구 방식 | 군사 통계까지 누적 | 모의 전투까지 누적 (초안) |
|---|---|---|
| 필요한 기술만 곧장 | 198,750 | 300,000 |
| 1·2시대를 먼저 비움 | 175,000 | 227,500 |

초안의 모의 전투는 군사 통계보다 52,500에서 101,250이 더 든다. 혁신이 매주 100이면 10년에서 19년 차이다. 그래서 4단계 기술을 군사 통계로 낮췄다. 「사냥감을 세던 솜씨로 말과 탄약과 시간을 센다」는 문구도 이쪽에 더 잘 어울린다.

### 8.3 몽골이 실제로 기술을 얻는 때

플레이 세이브에서 AI가 다룬 몽골의 기록이다. 기술 확산 덕에 직접 연구하지 않아도 따라온다.

| 시점 | 새로 가진 것 | 아직 없는 것 |
|---|---|---|
| 1850년 | 나폴레옹 전쟁 | 예비군, 병참 |
| 1867년 | 예비군, 뇌관, 유탄포 | 병참, 강선, 후장식 화포 |
| 1877년 | 강선, 일반 참모, 민족주의 | 병참, 후장식 화포 |
| 1881년 | 병참 | 후장식 화포, 전보, 군사 통계 |

1단계 기술은 이벤트가 뜰 때쯤 이미 가지고 있을 것이다. 3·4단계 기술은 대개 직접 연구해야 한다. 1881년 상태에서 후장식 화포, 전보, 군사 통계를 이어 연구하면 기본 비용은 37,500이고, 혁신이 매주 75면 약 10년이 걸린다. 저널의 군사 연구 속도 보너스가 이 시간을 줄여 준다.

## 9. 정복 비용과 상대

### 9.1 계산 방법

주 하나의 악명은 다음 순서로 정해진다(`00_infamy_values.txt`).

```mermaid
flowchart LR
    A["인구 몫<br/>세계 인구 비율 × 3,750<br/>1~15"] --> C["더하기"]
    B["GDP 몫<br/>세계 GDP 비율 × 3,750<br/>1~15"] --> C
    C --> D["지위<br/>수도 ×2, 본토 ×1.5<br/>편입 ×1, 미편입 ×0.5"]
    D --> E["우리 문화의 본토면 ×0.75"]
    E --> F["영유권이 있으면 ×0.25"]:::good
    F --> G["맞닿아 있으면 ×0.9"]
    G --> H["관심 단계에 따라 ×0.8~1.25"]

    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

두 몫은 각각 10을 넘으면 넘는 만큼은 절반만 센다. 아래 표는 맞닿아 있다고 보고, 관심 단계는 넣지 않았다. 책략은 10에 인구 계수를 곱하며 주 하나에 25를 넘지 않는다. 인구가 약 83만 명을 넘으면 25다.

### 9.2 단계별 비용

값은 여섯 시점(1836, 1853, 1867, 1877, 1881, 1882년) 가운데 가장 낮은 값과 높은 값이다. 세이브에 소유국 GDP가 빠져 있던 시점(1867년 청, 1882년 중화민국·러시아)은 해당 단계의 범위에서 뺐다.

| 단계 | 영유권이 있을 때 악명 | 없을 때 악명 | 책략 |
|---|---|---|---|
| 1 | 12~15 | 46~61 | 50 |
| 2 (네 곳 전부) | 16~34 | 63~135 | 100 |
| 3 | 30~33 | 120~132 | 75 |
| 4 (여섯 곳 전부) | 7~13 | 15~39 | 91~125 |
| 합계 | 65~95 | 244~367 | 316~350 |

- 악명은 해마다 5씩 줄고, 25를 넘으면 불이익이 시작되며, 100이면 국제적 외톨이가 된다.
- 영유권이 없으면 한 단계만으로 100을 넘을 수 있다. **단계마다 주는 영유권이 이 콘텐츠를 가능하게 하는 핵심이다.**
- 영유권이 있으면 전체를 끝내도 합이 65~95이고, 13~19년이면 모두 사라진다. 악명 수정치를 따로 줄 필요는 없다.

### 9.3 한 번에 요구할 수 있는 양

| 나라의 등급 | 책략 | 인구 많은 주를 한 번에 |
|---|---|---|
| 비승인국 | 50 | 2곳 |
| 비승인 지역 강국 | 60 | 2곳 |
| 비승인 강국 | 75 | 3곳 |
| 열강 | 100 | 4곳 |

책략을 늘리는 사회 기술이 여섯 개 있고 하나마다 25%나 50%가 더해진다. 독립한 몽골은 비승인국이나 비승인 지역 강국이고, 통일한 뒤에는 대개 지역 강국이다.

### 9.4 시대별 소유국

플레이 세이브에서 확인했다. 플레이어가 조선·대한제국을 다룬 판이 많아 만주에 조선이 자주 나온다.

| 땅 | 1836년 | 1850년 | 1867년 | 1881년 | 중국이 쪼개진 뒤 |
|---|---|---|---|---|---|
| 영하·감숙 | 청 | 청 | 청 | 청 | 서북 군벌 |
| 산서 | 청 | 청 | 청 | 청 | 산서 군벌 |
| 성경 | 만주 장군부 | 만주 장군부 | 조선 | 조선 | 조선 |
| 길림 남부·헤이룽장 남부 | 만주 장군부 | 만주 장군부 | 만주 장군부 | 조선 | 조선 |
| 북경·하북 | 청 | 청 | 청 | 청 | 중화민국 |
| 하남 | 청 | 청 | 청 | 청 | 하남 군벌 |
| 타림 분지 | 신강 | 신강 | 신강 | 신강 | 신강 |
| 일리 | 신강 | 러시아 | 러시아 | 러시아 | 러시아 |
| 키르기즈스탄 | 코칸트·신강 | 코칸트·신강 | 러시아·신강 | 러시아·신강 | 러시아·신강 |
| 페르가나 | 코칸트 | 코칸트 | 러시아 | 러시아 | 러시아 |
| 시르다리야 | 주즈 셋·코칸트 | 코칸트·러시아 | 러시아 | 러시아 | 러시아 |
| 우즈베키스탄 | 부하라 | 부하라 | 러시아 | 러시아 | 러시아 |

중국이 온전하면 만주 장군부와 신강은 청의 종속국이라 한 전쟁에 함께 나온다. 이때는 전쟁이 크지만 여러 단계의 땅을 넓게 다툴 수 있다. 중국이 쪼개지면 상대가 작아지는 대신 전쟁을 여러 번 해야 한다.

### 9.5 예상 연표

전쟁 한 번을 준비까지 2~3년, 같은 상대와의 휴전을 5년으로 잡은 어림이다. 게임에서 확인한 값이 아니다.

| 시작 | 통일 | 1단계 | 2단계 | 3단계 | 4단계 | 여유 |
|---|---|---|---|---|---|---|
| 1860년대 독립 | 1875년 | ~1879 | ~1888 | ~1896 | ~1906 | 30년 |
| 1880년대 독립 | 1892년 | ~1896 | ~1903 | ~1909 | ~1918 | 18년 |
| 1911년 무렵 독립 | 1918년 | ~1921 | ~1925 | ~1929 | ~1935 | 1년 |

늦게 독립하면 마지막 단계가 게임 끝과 맞닿는다. 이때는 중국이 이미 쪼개져 있어 앞의 세 단계가 빠르다. 시간 제한을 두지 않은 것도 이 경우를 위해서다.

## 10. 이벤트

네임스페이스는 `eafp_mgl_empire`이고 다섯 개 모두 한 번만 나온다. 문구 전문은 15절에 있다.

| ID | 제목 | 언제 | 그림 | 기본 선택 |
|---|---|---|---|---|
| `.1` | 초원 제국의 부활 | 통합 완료 90일 뒤 | `asia_politician_parliament_motion` 둥글게 앉은 회의 | a 나라를 지킨다 |
| `.2` | 하서의 문 | 1단계 완료 | `ep1_ca_mountain_pass_military` 산길의 군대 | a 계속 |
| `.3` | 벽의 안쪽 | 2단계 완료 | `ep1_cossacks` 말 탄 병사들 | a 계속 |
| `.4` | 칸의 도시에서 | 3단계 완료 | `ep1_transfer_of_authority` 권력의 인계 | a 계속 |
| `.5` | 다시 선 제국 | 4단계 완료 | `votp_monarch_holding_court` 군주의 접견 | a 위엄 |

`asia_politician_parliament_motion`만 장면을 직접 보고 골랐다. 나머지 넷은 게임 파일이 있는 것만 확인했고, 장면 설명은 이름과 바닐라에서 쓰인 이벤트를 보고 적었다.

### 10.1 선택지와 효과

| 이벤트 | 선택지 | 효과 |
|---|---|---|
| .1 | a. 하나가 된 나라를 지키는 것으로 충분하다 | 느슨한 고삐 10년. 연쇄는 다시 제안되지 않는다 |
| | b. 안장을 얹어라 | 악명 +5, 대상 땅 소유국과 관계 −30, 1단계 영유권과 저널 |
| .2 | a. 장성을 넘는다 | 2단계 영유권과 저널 |
| | b. 여기서 멈춘다 | 멈춘 말 5년. 연쇄가 끝난다 |
| .3 | a. 칸의 도시로 간다 | 3단계 영유권과 저널 |
| | b. 성벽이 보이는 곳에서 멈춘다 | 멈춘 말 5년. 연쇄가 끝난다 |
| .4 | a. 해 지는 쪽으로 말을 몬다 | 4단계 영유권과 저널 |
| | b. 칸의 도시에 천막을 친다 | 멈춘 말 5년. 연쇄가 끝난다 |
| .5 | a. 대칸의 이름이 온 땅을 묶을 것이다 | 대칸의 위엄 전체 |
| | b. 만호의 군대가 나라의 뼈대다 | 위엄 절반, 만호의 군대 20년 |
| | c. 저마다의 신과 법을 그대로 두라 | 위엄 절반, 여러 신앙의 제국 20년 |

### 10.2 정경 묘사의 소재

기존 몽골 이벤트에 나온 찻잔, 천막 수 세기, 의자, 저울, 장화, 옛 지도, 우물, 방석, 방언 낭독은 다시 쓰지 않는다.

| 이벤트 | 소재 | 하려는 이야기 |
|---|---|---|
| .1 | 사라지는 안장 | 결정보다 앞서 달아오른 젊은이들 |
| .2 | 표지를 비워 둔 통행세 장부 | 주인이 자주 바뀐 길 |
| .3 | 장성의 높이를 재는 병사 | 막상 닿아 보니 낮은 벽 |
| .4 | 창고에 넣어 둔 문지방 | 정복자도 언젠가 떠난다는 도시의 기억 |
| .5 | 역참 도장이 찍힌 봉투 | 하나로 이어진 제국의 크기 |

## 11. AI 몽골

### 11.1 선택 확률

```mermaid
flowchart LR
    B["제국의 길 기본 1"] --> P["비승인 강국 이상 +3"] --> Q["중국이 쪼개짐 +3"] --> G["군부가 여당 +2"] --> R["최대 9 : 거절 15"]:::ch

    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
```

| 상황 | 제국의 길을 고를 확률 |
|---|---|
| 조건 없음 | 1 / 16, 약 6% |
| 중국이 쪼개짐 | 4 / 19, 약 21% |
| 셋 다 충족 | 9 / 24, 약 38% |

AI 몽골이 온전한 청이나 러시아에 무리하게 덤비지 않도록 낮게 잡았다. 단계 사이에서는 계속이 80, 멈춤이 20이고, 악명이 50을 넘으면 멈춤이 80으로 오른다.

### 11.2 길을 고른 뒤

- **군대 구성 조건은 묻지 않는다.** 바닐라 AI의 병종 가중치는 보병 100, 화포 0~40, 기병 20 정도라 창기병 30~40%를 채우지 못한다. 기술만 갖추면 버튼을 누른다.
- **영유권은 AI가 알아서 쓴다.** 바닐라 AI는 영유권이 있는 주를 되찾는 지역 목표를 가지고 있고, 반환 요구에 주의 가치만큼 가중치를 준다.
- **정복할 상대를 비밀 목표로 정해 준다.** 스페인 아프리카 이벤트와 같은 방식으로, 대상 땅을 가진 나라마다 `set_secret_goal`의 `conquer`를 건다.
- **새 AI 전략은 만들지 않는다.** AI가 이 길을 고르는 일이 드물어 얻는 것보다 관리할 것이 많다.

바닐라에는 저널에 따라 정복 점수를 10,000 올려 주는 `has_je_conquest_reason`이 있다. 여기에 몽골을 넣으려면 바닐라 파일을 통째로 바꿔야 하므로 쓰지 않는다. AI가 너무 소극적이면 그때 다시 검토한다.

## 12. 상태가 바뀔 때

| 상황 | 어떻게 되나 | 조치 |
|---|---|---|
| 통합 완료 뒤 90일 안에 종속국이 됨 | 이벤트 1의 조건(`is_subject = no`)이 맞지 않아 뜨지 않는다. 기회는 사라진다 | 그대로 둔다 |
| 이벤트 1이 뜰 때 전쟁 중 | 그대로 뜬다 | 그대로 둔다 |
| 진행 중 종속국이 됨 | 저널이 실패로 끝난다. 이미 얻은 개혁과 영유권은 남는다 | 그대로 둔다 |
| 단계가 시작될 때 대상 땅을 이미 가짐 | 정복 조건이 바로 채워지고 개혁만 남는다 | 그대로 둔다 |
| 진행 중 앞 단계의 땅을 잃음 | 영향이 없다. 지금 단계의 땅만 본다 | 그대로 둔다 |
| 혁명으로 정부가 뒤집힘 | 저널에 `can_revolution_inherit = yes`를 적어 이긴 쪽이 물려받게 한다 | 코드에 반영함. 게임에서 확인 |
| 플레이어가 다른 나라로 옮김 | `transferable = no`라 저널은 몽골에 남는다 | 그대로 둔다 |
| 군주정이 아닌 채로 끝남 | 국호만 바뀌지 않고 나머지 보상은 같다. 나중에 군주정이 되면 국호가 바뀐다 | 그대로 둔다 |
| 이미 승인국임 | 승인 효과를 건너뛴다 | 코드에 반영함 |
| 대상 땅 소유국이 하나도 없음 | 관계 효과가 비어 있을 뿐이다 | 그대로 둔다 |
| 통일 몽골이 수도를 북경으로 옮김 | 군벌 시대 저널의 관여국 조건(수도가 중국 본토)에 걸린다 | 13절 참고 |

## 13. 다른 콘텐츠와의 관계

```mermaid
flowchart TD
    U["전 몽골의 통합"]:::je --> E["초원 제국의 부활"]:::new
    U --> L["칭기즈의 메아리<br/>초원 연맹"]:::je
    L -- "회원국의 땅을 인정" --> E4["4단계"]:::new
    E --> E4
    I["전몽골 통합 산업권"]:::je -. "GDP 1.5배에 도움" .- E
    E -- "화북을 얻음" --> C["중국의 군벌 시대<br/>재통일"]:::cn
    E -- "만주를 얻음" --> K["조선의 만주 정책"]:::cn

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef new fill:#bbf7d0,stroke:#15803d,color:#000
    classDef cn fill:#fecaca,stroke:#b91c1c,color:#000
```

| 콘텐츠 | 관계 | 판단 |
|---|---|---|
| 전 몽골의 통합 | 두 결말에 이벤트 1을 거는 한 줄이 각각 들어간다 | 유일하게 고치는 기존 저널 |
| 칭기즈의 메아리 | 함께 진행할 수 있다. 회원국의 땅은 4단계에서 우리 땅으로 인정한다 | 정복과 맹약이 서로 막지 않는다 |
| 연맹의 결말 409 | 「우르가가 초원의 칸이 된다」를 골라도 이 연쇄와 섞이지 않는다. 수정치 이름은 「대몽골 복원 헌장」이라 「대칸의 위엄」과 구별된다 | 고치지 않는다 |
| 전몽골 통합 산업권 | 정복한 땅의 GDP가 1.5배 목표에 들어간다 | 자연스러운 보상으로 둔다 |
| 중국의 재통일 | 끝나는 조건은 한족이 주 문화인 나라와 중국 본토에 수도를 둔 나라만 센다. 몽골이 땅을 가져도 저널이 멈추지 않는다 | 고치지 않는다 |
| 청의 붕괴 | 무너지는 나라의 땅과 종속국만 다룬다. 몽골이 이미 얻은 땅은 건드리지 않는다 | 고치지 않는다 |
| 중국 내 조계지 | 조약 조항이라 주를 쪼개지 않는다. 주를 쪼개는 것은 바닐라 조약항뿐이고 조건에서 뺐다 | 고치지 않는다 |
| 조선의 만주 정책 | 만주 세 주를 몽골이 가지면 조선의 저널은 진행되지 않는다. 땅을 두고 다투는 정상적인 결과다 | 고치지 않는다 |
| 바닐라 형성 이벤트 17 | 통일 때 감숙 등 몽골 본토에 영유권을 준다. 1단계에서 겹치는 곳은 건너뛴다 | 코드에 반영함 |

**수도를 북경으로 옮기는 경우.** 군벌 시대 저널은 수도가 중국 본토에 있는 나라를 모두 관여국으로 센다. 중국이 쪼개진 동안 통일 몽골이 북경에 수도를 두면 관여국이 되어 재통일의 끝을 늦출 수 있다. 몽골이 빠지게 하려면 `common/scripted_triggers/eafp_chinese_interregnum_triggers.txt`의 관여국 판정에 조건 한 줄을 더하면 된다. 급하지 않아 이번 설계에는 넣지 않았다.

## 14. 파일별 구현

### 14.1 손대는 파일

```mermaid
flowchart LR
    subgraph N["새로 만드는 파일"]
        J["저널 4개"]:::new
        EV["이벤트 5개"]:::new
        LC["세 언어 문구"]:::new
    end
    subgraph A["끝에 덧붙이는 파일"]
        R["지역 4개"]:::je
        GR["저널 묶음"]:::je
        B["버튼 4개"]:::je
        M["수정치 11개"]:::je
        NM["국호 1개"]:::je
    end
    H["기존 통합 저널<br/>두 줄 추가"]:::ev --> EV --> J
    R --> J
    GR --> J
    J --> B --> M
    EV --> M
    J --> NM

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef new fill:#bbf7d0,stroke:#15803d,color:#000
```

| 순서 | 파일 | 할 일 |
|---|---|---|
| 1 | `common/geographic_regions/eafp_geographic_regions.txt` | 지역 4개 덧붙임 |
| 2 | `common/journal_entry_groups/eafp_journal_entries.txt` | 저널 묶음 1개 덧붙임 |
| 3 | `common/static_modifiers/eafp_mongolia_modifiers.txt` | 수정치 11개 덧붙임 |
| 4 | `common/scripted_buttons/eafp_mongolia_buttons.txt` | 버튼 4개 덧붙임 |
| 5 | `common/journal_entries/eafp_mongolia_steppe_empire.txt` | 새 파일, 저널 4개 |
| 6 | `events/eafp_mgl_events/eafp_mongolia_steppe_empire.txt` | 새 파일, 이벤트 5개 |
| 7 | `common/journal_entries/eafp_mongolia_journal_entries.txt` | 통합 저널의 두 결말에 이벤트 1을 거는 줄 추가 |
| 8 | `common/dynamic_country_names/eafp_china.txt` | `YMU` 블록에 「대몽골 제국」 추가 |
| 9 | `localization/<언어>/eafp_mongolia_steppe_empire_l_<언어>.yml` | 새 파일 3개, 언어마다 문구 76개 |
| 10 | `docs/mongolia_content.md`, `docs/journal_map_modes.md` | 흐름도와 지도 표시 표에 추가 |

모든 스크립트와 문구 파일은 **UTF-8 BOM과 CRLF**로 저장하고 탭으로 들여쓴다. 아래 코드에는 BOM이 보이지 않으므로 새 파일을 만들 때 직접 넣어야 한다.

### 14.2 지역

툴팁이 지역 이름을 그대로 보여 주므로 15절의 이름 문구가 꼭 필요하다.

```
geographic_region_eafp_mgl_empire_hexi = {
	short_key = "eafp_mgl_empire_hexi"

	state_regions = { STATE_NINGXIA STATE_GANSU }
}

geographic_region_eafp_mgl_empire_north = {
	short_key = "eafp_mgl_empire_north"

	state_regions = { STATE_SHANXI STATE_SHENGJING STATE_SOUTHERN_MANCHURIA STATE_NORTHERN_MANCHURIA }
}

geographic_region_eafp_mgl_empire_capital = {
	short_key = "eafp_mgl_empire_capital"

	state_regions = { STATE_BEIJING STATE_ZHILI STATE_HENAN }
}

geographic_region_eafp_mgl_empire_west = {
	short_key = "eafp_mgl_empire_west"

	state_regions = { STATE_TIANSHAN STATE_JETISY STATE_KIRGHIZIA STATE_FERGANA STATE_SYRDARYA STATE_UZBEKIA }
}
```

### 14.3 저널 묶음

네 저널을 「초원 제국의 부활」이라는 제목 아래 모은다. 그림은 창을 든 초원 기병대다.

```
je_group_eafp_mgl_steppe_empire = {
	context = country
	illustration = "gfx/interface/illustrations/journal/je_group_illu_russia_expansion.dds"
	themed = yes
}
```

### 14.4 수정치

```
# ---- 초원 제국의 부활 ----
eafp_mgl_empire_march = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_rifle_positive.dds
	interest_group_ig_armed_forces_pol_str_mult = 0.10
	country_military_tech_research_speed_mult = 0.05
}

eafp_mgl_galloping_batteries = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_rifle_positive.dds
	unit_combat_unit_type_hussars_offense_mult = 0.15
	unit_combat_unit_type_dragoons_offense_mult = 0.15
	unit_combat_unit_type_cuirassiers_offense_mult = 0.15
	unit_combat_unit_type_lancers_offense_mult = 0.15
	unit_combat_unit_type_cannon_artillery_offense_mult = 0.15
	unit_combat_unit_type_mobile_artillery_offense_mult = 0.15
	state_conscription_rate_mult = -0.15
}

eafp_mgl_relay_stations = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_gear_positive.dds
	unit_combat_unit_type_lancers_offense_mult = 0.10
	military_formation_mobilization_speed_mult = 0.20
	military_formation_army_movement_speed_mult = 0.20
	unit_supply_consumption_mult = -0.10
}

eafp_mgl_wall_breakers = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_rifle_positive.dds
	unit_combat_unit_type_mobile_artillery_offense_mult = 0.10
	unit_combat_unit_type_shrapnel_artillery_offense_mult = 0.20
	unit_combat_unit_type_siege_artillery_offense_mult = 0.20
	unit_kill_rate_add = 0.05
}

eafp_mgl_great_hunt = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_rifle_positive.dds
	unit_combat_unit_type_lancers_offense_mult = 0.20
	unit_combat_unit_type_shrapnel_artillery_offense_mult = 0.10
	unit_combat_unit_type_siege_artillery_offense_mult = 0.10
	unit_morale_damage_mult = 0.10
	unit_occupation_mult = 0.20
}

eafp_mgl_empire_spoils = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds
	interest_group_ig_armed_forces_approval_add = 3
	country_prestige_mult = 0.05
	country_legitimacy_base_add = 10
}

eafp_mgl_empire_halted = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_documents_positive.dds
	interest_group_ig_armed_forces_approval_add = -3
	country_infamy_decay_mult = 0.25
	country_legitimacy_base_add = 5
}

eafp_mgl_empire_loosened_reins = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_documents_positive.dds
	country_infamy_generation_mult = -0.10
	country_influence_mult = 0.10
}

eafp_mgl_empire_majesty = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_statue_positive.dds
	country_prestige_mult = 0.20
	country_authority_mult = 0.20
}

eafp_mgl_empire_ten_thousand = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_rifle_positive.dds
	unit_morale_loss_mult = -0.10
	unit_morale_recovery_mult = 0.10
	unit_morale_damage_mult = 0.10
}

eafp_mgl_empire_many_faiths = {
	icon = gfx/interface/icons/timed_modifier_icons/modifier_statue_positive.dds
	state_turmoil_effects_mult = -0.25
	country_radicals_from_conquest_mult = -0.50
	country_legitimacy_base_add = 10
}
```

### 14.5 버튼

```
# 초원 제국의 부활: 단계마다 한 번 누르는 군제 개혁. AI에게는 군대 구성 조건을 묻지 않는다.

je_eafp_mgl_galloping_batteries_button = {
	name = je_eafp_mgl_galloping_batteries_button
	desc = je_eafp_mgl_galloping_batteries_button_desc
	visible = { NOT = { has_modifier = eafp_mgl_galloping_batteries } }
	possible = {
		has_technology_researched = napoleonic_warfare
		trigger_if = {
			limit = { is_player = yes }
			OR = {
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_lancers value >= 0.2 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_light_tanks value >= 0.2 }
			}
			OR = {
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_mobile_artillery value >= 0.1 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_shrapnel_artillery value >= 0.1 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_siege_artillery value >= 0.1 }
			}
		}
	}
	effect = { add_modifier = { name = eafp_mgl_galloping_batteries } }
	ai_chance = { value = 100 }
}

je_eafp_mgl_relay_stations_button = {
	name = je_eafp_mgl_relay_stations_button
	desc = je_eafp_mgl_relay_stations_button_desc
	visible = { NOT = { has_modifier = eafp_mgl_relay_stations } }
	possible = {
		has_technology_researched = logistics
		trigger_if = {
			limit = { is_player = yes }
			OR = {
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_lancers value >= 0.3 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_light_tanks value >= 0.3 }
			}
		}
	}
	effect = { add_modifier = { name = eafp_mgl_relay_stations } }
	ai_chance = { value = 100 }
}

je_eafp_mgl_wall_breakers_button = {
	name = je_eafp_mgl_wall_breakers_button
	desc = je_eafp_mgl_wall_breakers_button_desc
	visible = { NOT = { has_modifier = eafp_mgl_wall_breakers } }
	possible = {
		has_technology_researched = breech_loading_artillery
		trigger_if = {
			limit = { is_player = yes }
			OR = {
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_shrapnel_artillery value >= 0.2 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_siege_artillery value >= 0.2 }
			}
		}
	}
	effect = { add_modifier = { name = eafp_mgl_wall_breakers } }
	ai_chance = { value = 100 }
}

je_eafp_mgl_great_hunt_button = {
	name = je_eafp_mgl_great_hunt_button
	desc = je_eafp_mgl_great_hunt_button_desc
	visible = { NOT = { has_modifier = eafp_mgl_great_hunt } }
	possible = {
		has_technology_researched = military_statistics
		trigger_if = {
			limit = { is_player = yes }
			OR = {
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_lancers value >= 0.4 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_light_tanks value >= 0.4 }
			}
			OR = {
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_shrapnel_artillery value >= 0.2 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_siege_artillery value >= 0.2 }
				country_army_unit_type_fraction = { target = unit_type:combat_unit_type_heavy_tank value >= 0.2 }
			}
		}
	}
	effect = { add_modifier = { name = eafp_mgl_great_hunt } }
	ai_chance = { value = 100 }
}
```

### 14.6 저널

저널은 이벤트가 붙이므로 `is_shown_when_inactive`와 `possible`이 없다. `activation_description`은 빠지면 게임이 오류를 낸다. 실패 결말에는 `effect`가 없어도 된다.

정복 조건의 `list_scopes`와 `show_trigger_per_scope`는 툴팁에 주 이름을 하나씩 늘어놓고 달성 여부를 보여 준다. 스크립트 값으로 진행도를 세지 않은 까닭은 19.2절에 있다.

```
je_eafp_mgl_empire_hexi = {
	activation_description = { always = yes }

	icon = "gfx/interface/icons/event_icons/event_military.dds"
	group = je_group_eafp_mgl_steppe_empire
	dlc = dlc_eafp
	should_be_pinned_by_default_uninvolved_or_context = yes
	weight = 250
	transferable = no
	can_revolution_inherit = yes

	scripted_button = je_eafp_mgl_galloping_batteries_button

	# 단계가 오를수록 군부의 힘과 군사 연구 속도가 커진다. 저널이 끝나면 사라진다.
	immediate = {
		scope:journal_entry = { add_modifier = { name = eafp_mgl_empire_march multiplier = 1 } }
	}

	# 우리와 종속국의 땅은 청록, 아직 얻지 못한 땅은 자주.
	map_color = {
		if = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_hexi
				owner ?= { OR = { is_eafp_mongolia = yes top_overlord ?= { is_eafp_mongolia = yes } } }
			}
			value = "eafp_map_ready"
		}
		else_if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_hexi }
			value = "eafp_map_foreign"
		}
	}
	map_tooltip = {
		if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_hexi }
			if = {
				limit = { owner ?= { is_eafp_mongolia = yes } }
				custom_tooltip_no_bullet = eafp_map_mgl_owned
			}
			else_if = {
				limit = { owner ?= { top_overlord ?= { is_eafp_mongolia = yes } } }
				custom_tooltip_no_bullet = eafp_map_mgl_subject
			}
			else = { custom_tooltip_no_bullet = eafp_map_mgl_foreign }
		}
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		color = "gold_positive"
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			is_subject = no
			has_modifier = eafp_mgl_galloping_batteries
			any_state_in_eafp_mgl_empire_hexi = {
				filter = { is_treaty_port = no }
				custom_tooltip = {
					text = owned_by_this_country_or_subjects_scopeless_tt
					owner ?= { OR = { this = ROOT is_subject_of = ROOT } }
				}
				percent = 1
				list_scopes = yes
				show_trigger_per_scope = yes
			}
		}
		effect = {
			add_modifier = { name = eafp_mgl_empire_spoils days = normal_modifier_time }
			trigger_event = { id = eafp_mgl_empire.2 popup = yes }
		}
	}

	outcome = {
		header = je_standard_failure_header
		effect_header = je_standard_on_failure_header
		color = "blue_negative"
		conclusion_desc = je_standard_failure_conclusion_desc
		trigger = { is_subject = yes }
	}
}

je_eafp_mgl_empire_beyond_the_wall = {
	activation_description = { always = yes }

	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_eafp_mgl_steppe_empire
	dlc = dlc_eafp
	should_be_pinned_by_default_uninvolved_or_context = yes
	weight = 251
	transferable = no
	can_revolution_inherit = yes

	scripted_button = je_eafp_mgl_relay_stations_button

	# 단계가 오를수록 군부의 힘과 군사 연구 속도가 커진다. 저널이 끝나면 사라진다.
	immediate = {
		scope:journal_entry = { add_modifier = { name = eafp_mgl_empire_march multiplier = 2 } }
	}

	# 우리와 종속국의 땅은 청록, 아직 얻지 못한 땅은 자주.
	map_color = {
		if = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_north
				owner ?= { OR = { is_eafp_mongolia = yes top_overlord ?= { is_eafp_mongolia = yes } } }
			}
			value = "eafp_map_ready"
		}
		else_if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_north }
			value = "eafp_map_foreign"
		}
	}
	map_tooltip = {
		if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_north }
			if = {
				limit = { owner ?= { is_eafp_mongolia = yes } }
				custom_tooltip_no_bullet = eafp_map_mgl_owned
			}
			else_if = {
				limit = { owner ?= { top_overlord ?= { is_eafp_mongolia = yes } } }
				custom_tooltip_no_bullet = eafp_map_mgl_subject
			}
			else = { custom_tooltip_no_bullet = eafp_map_mgl_foreign }
		}
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		color = "gold_positive"
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			is_subject = no
			has_modifier = eafp_mgl_relay_stations
			any_state_in_eafp_mgl_empire_north = {
				filter = { is_treaty_port = no }
				custom_tooltip = {
					text = owned_by_this_country_or_subjects_scopeless_tt
					owner ?= { OR = { this = ROOT is_subject_of = ROOT } }
				}
				percent >= 0.75
				list_scopes = yes
				show_trigger_per_scope = yes
			}
		}
		effect = {
			add_modifier = { name = eafp_mgl_empire_spoils days = normal_modifier_time }
			trigger_event = { id = eafp_mgl_empire.3 popup = yes }
		}
	}

	outcome = {
		header = je_standard_failure_header
		effect_header = je_standard_on_failure_header
		color = "blue_negative"
		conclusion_desc = je_standard_failure_conclusion_desc
		trigger = { is_subject = yes }
	}
}

je_eafp_mgl_empire_city_of_the_khan = {
	activation_description = { always = yes }

	icon = "gfx/interface/icons/event_icons/event_military.dds"
	group = je_group_eafp_mgl_steppe_empire
	dlc = dlc_eafp
	should_be_pinned_by_default_uninvolved_or_context = yes
	weight = 252
	transferable = no
	can_revolution_inherit = yes

	scripted_button = je_eafp_mgl_wall_breakers_button

	# 단계가 오를수록 군부의 힘과 군사 연구 속도가 커진다. 저널이 끝나면 사라진다.
	immediate = {
		scope:journal_entry = { add_modifier = { name = eafp_mgl_empire_march multiplier = 3 } }
	}

	# 우리와 종속국의 땅은 청록, 아직 얻지 못한 땅은 자주.
	map_color = {
		if = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_capital
				owner ?= { OR = { is_eafp_mongolia = yes top_overlord ?= { is_eafp_mongolia = yes } } }
			}
			value = "eafp_map_ready"
		}
		else_if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_capital }
			value = "eafp_map_foreign"
		}
	}
	map_tooltip = {
		if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_capital }
			if = {
				limit = { owner ?= { is_eafp_mongolia = yes } }
				custom_tooltip_no_bullet = eafp_map_mgl_owned
			}
			else_if = {
				limit = { owner ?= { top_overlord ?= { is_eafp_mongolia = yes } } }
				custom_tooltip_no_bullet = eafp_map_mgl_subject
			}
			else = { custom_tooltip_no_bullet = eafp_map_mgl_foreign }
		}
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		color = "gold_positive"
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			is_subject = no
			has_modifier = eafp_mgl_wall_breakers
			any_state_in_eafp_mgl_empire_capital = {
				filter = { is_treaty_port = no }
				custom_tooltip = {
					text = owned_by_this_country_or_subjects_scopeless_tt
					owner ?= { OR = { this = ROOT is_subject_of = ROOT } }
				}
				percent = 1
				list_scopes = yes
				show_trigger_per_scope = yes
			}
		}
		effect = {
			add_modifier = { name = eafp_mgl_empire_spoils days = normal_modifier_time }
			trigger_event = { id = eafp_mgl_empire.4 popup = yes }
		}
	}

	outcome = {
		header = je_standard_failure_header
		effect_header = je_standard_on_failure_header
		color = "blue_negative"
		conclusion_desc = je_standard_failure_conclusion_desc
		trigger = { is_subject = yes }
	}
}

je_eafp_mgl_empire_sunset_steppe = {
	activation_description = { always = yes }

	icon = "gfx/interface/icons/event_icons/event_imperial_eagle.dds"
	group = je_group_eafp_mgl_steppe_empire
	dlc = dlc_eafp
	should_be_pinned_by_default_uninvolved_or_context = yes
	weight = 253
	transferable = no
	can_revolution_inherit = yes

	scripted_button = je_eafp_mgl_great_hunt_button

	# 단계가 오를수록 군부의 힘과 군사 연구 속도가 커진다. 저널이 끝나면 사라진다.
	immediate = {
		scope:journal_entry = { add_modifier = { name = eafp_mgl_empire_march multiplier = 4 } }
	}

	# 우리와 종속국의 땅은 청록, 아직 얻지 못한 땅은 자주.
	map_color = {
		if = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_west
				owner ?= { OR = { is_eafp_mongolia = yes top_overlord ?= { is_eafp_mongolia = yes } has_variable = eafp_mgl_steppe_league_member } }
			}
			value = "eafp_map_ready"
		}
		else_if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_west }
			value = "eafp_map_foreign"
		}
	}
	map_tooltip = {
		if = {
			limit = { is_in_geographic_region = geographic_region_eafp_mgl_empire_west }
			if = {
				limit = { owner ?= { is_eafp_mongolia = yes } }
				custom_tooltip_no_bullet = eafp_map_mgl_owned
			}
			else_if = {
				limit = { owner ?= { top_overlord ?= { is_eafp_mongolia = yes } } }
				custom_tooltip_no_bullet = eafp_map_mgl_subject
			}
			else_if = {
				limit = { owner ?= { has_variable = eafp_mgl_steppe_league_member } }
				custom_tooltip_no_bullet = eafp_map_mgl_league
			}
			else = { custom_tooltip_no_bullet = eafp_map_mgl_foreign }
		}
	}

	outcome = {
		header = je_standard_completion_header
		effect_header = je_standard_on_completion_header
		color = "gold_positive"
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			is_subject = no
			has_modifier = eafp_mgl_great_hunt
			any_state_in_eafp_mgl_empire_west = {
				filter = { is_treaty_port = no }
				custom_tooltip = {
					text = eafp_mgl_empire_west_owner_tt
					owner ?= { OR = { this = ROOT is_subject_of = ROOT has_variable = eafp_mgl_steppe_league_member } }
				}
				percent >= 0.75
				list_scopes = yes
				show_trigger_per_scope = yes
			}
		}
		effect = {
			custom_tooltip = {
				text = eafp_mgl_empire_restored_tt
				set_variable = eafp_mgl_steppe_empire_restored
			}
			if = {
				limit = { is_country_type = unrecognized }
				set_country_type = recognized
			}
			trigger_event = { id = eafp_mgl_empire.5 popup = yes }
		}
	}

	outcome = {
		header = je_standard_failure_header
		effect_header = je_standard_on_failure_header
		color = "blue_negative"
		conclusion_desc = je_standard_failure_conclusion_desc
		trigger = { is_subject = yes }
	}
}
```

### 14.7 이벤트

영유권은 이미 가진 곳을 건너뛰고 준다. 비밀 목표는 AI가 다룰 때만 건다.

```
namespace = eafp_mgl_empire

# 「전 몽골의 통합」이 끝나고 90일 뒤: 제국의 길로 갈지 고른다
eafp_mgl_empire.1 = {
	dlc = dlc_eafp
	type = country_event
	placement = root
	title = eafp_mgl_empire.1.t
	desc = eafp_mgl_empire.1.d
	flavor = eafp_mgl_empire.1.f
	fire_only_once = yes
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "gfx/interface/icons/event_icons/event_portrait.dds"
	trigger = { is_subject = no }
	option = {
		name = eafp_mgl_empire.1.a
		default_option = yes
		ai_chance = {
			base = 15
		}
		add_modifier = { name = eafp_mgl_empire_loosened_reins days = long_modifier_time }
	}
	option = {
		name = eafp_mgl_empire.1.b
		ai_chance = {
			base = 1
			modifier = { trigger = { country_rank >= rank_value:unrecognized_major_power } add = 3 }
			modifier = { trigger = { has_global_variable = china_shatters } add = 3 }
			modifier = { trigger = { ig:ig_armed_forces ?= { is_in_government = yes } } add = 2 }
		}
		custom_tooltip = eafp_mgl_empire_path_tt
		change_infamy = 5
		custom_tooltip = {
			text = eafp_mgl_empire_relations_tt
			every_country = {
				limit = {
					NOT = { this = ROOT }
					NOT = { is_subject_of = ROOT }
					any_scope_state = {
						OR = {
							is_in_geographic_region = geographic_region_eafp_mgl_empire_hexi
							is_in_geographic_region = geographic_region_eafp_mgl_empire_north
							is_in_geographic_region = geographic_region_eafp_mgl_empire_capital
							is_in_geographic_region = geographic_region_eafp_mgl_empire_west
						}
					}
				}
				change_relations = { country = ROOT value = -30 }
			}
		}
		every_state_region = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_hexi
				any_scope_state = { NOT = { has_claim_by = ROOT } }
			}
			add_claim = ROOT
		}
		add_journal_entry = { type = je_eafp_mgl_empire_hexi }
		hidden_effect = {
			if = {
				limit = { is_player = no }
				every_country = {
					limit = {
						NOT = { this = ROOT }
						NOT = { is_subject_of = ROOT }
						any_scope_state = { is_in_geographic_region = geographic_region_eafp_mgl_empire_hexi }
					}
					ROOT = { set_secret_goal = { country = PREV secret_goal = conquer } }
				}
			}
		}
	}
}

# 1단계 완료: 하서를 얻음
eafp_mgl_empire.2 = {
	dlc = dlc_eafp
	type = country_event
	placement = root
	title = eafp_mgl_empire.2.t
	desc = eafp_mgl_empire.2.d
	flavor = eafp_mgl_empire.2.f
	fire_only_once = yes
	duration = 3
	event_image = { video = "ep1_ca_mountain_pass_military" }
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "gfx/interface/icons/event_icons/event_military.dds"
	option = {
		name = eafp_mgl_empire.2.a
		default_option = yes
		ai_chance = {
			base = 80
		}
		every_state_region = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_north
				any_scope_state = { NOT = { has_claim_by = ROOT } }
			}
			add_claim = ROOT
		}
		add_journal_entry = { type = je_eafp_mgl_empire_beyond_the_wall }
		hidden_effect = {
			if = {
				limit = { is_player = no }
				every_country = {
					limit = {
						NOT = { this = ROOT }
						NOT = { is_subject_of = ROOT }
						any_scope_state = { is_in_geographic_region = geographic_region_eafp_mgl_empire_north }
					}
					ROOT = { set_secret_goal = { country = PREV secret_goal = conquer } }
				}
			}
		}
	}
	option = {
		name = eafp_mgl_empire.2.b
		ai_chance = {
			base = 20
			modifier = { trigger = { infamy >= infamy_threshold:notorious } add = 60 }
		}
		add_modifier = { name = eafp_mgl_empire_halted days = normal_modifier_time }
	}
}

# 2단계 완료: 장성을 넘음
eafp_mgl_empire.3 = {
	dlc = dlc_eafp
	type = country_event
	placement = root
	title = eafp_mgl_empire.3.t
	desc = eafp_mgl_empire.3.d
	flavor = eafp_mgl_empire.3.f
	fire_only_once = yes
	duration = 3
	event_image = { video = "ep1_cossacks" }
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "gfx/interface/icons/event_icons/event_military.dds"
	option = {
		name = eafp_mgl_empire.3.a
		default_option = yes
		ai_chance = {
			base = 80
		}
		every_state_region = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_capital
				any_scope_state = { NOT = { has_claim_by = ROOT } }
			}
			add_claim = ROOT
		}
		add_journal_entry = { type = je_eafp_mgl_empire_city_of_the_khan }
		hidden_effect = {
			if = {
				limit = { is_player = no }
				every_country = {
					limit = {
						NOT = { this = ROOT }
						NOT = { is_subject_of = ROOT }
						any_scope_state = { is_in_geographic_region = geographic_region_eafp_mgl_empire_capital }
					}
					ROOT = { set_secret_goal = { country = PREV secret_goal = conquer } }
				}
			}
		}
	}
	option = {
		name = eafp_mgl_empire.3.b
		ai_chance = {
			base = 20
			modifier = { trigger = { infamy >= infamy_threshold:notorious } add = 60 }
		}
		add_modifier = { name = eafp_mgl_empire_halted days = normal_modifier_time }
	}
}

# 3단계 완료: 칸의 도시를 얻음
eafp_mgl_empire.4 = {
	dlc = dlc_eafp
	type = country_event
	placement = root
	title = eafp_mgl_empire.4.t
	desc = eafp_mgl_empire.4.d
	flavor = eafp_mgl_empire.4.f
	fire_only_once = yes
	duration = 3
	event_image = { video = "ep1_transfer_of_authority" }
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	option = {
		name = eafp_mgl_empire.4.a
		default_option = yes
		ai_chance = {
			base = 80
		}
		every_state_region = {
			limit = {
				is_in_geographic_region = geographic_region_eafp_mgl_empire_west
				any_scope_state = { NOT = { has_claim_by = ROOT } }
			}
			add_claim = ROOT
		}
		add_journal_entry = { type = je_eafp_mgl_empire_sunset_steppe }
		hidden_effect = {
			if = {
				limit = { is_player = no }
				every_country = {
					limit = {
						NOT = { this = ROOT }
						NOT = { is_subject_of = ROOT }
						any_scope_state = { is_in_geographic_region = geographic_region_eafp_mgl_empire_west }
					}
					ROOT = { set_secret_goal = { country = PREV secret_goal = conquer } }
				}
			}
		}
	}
	option = {
		name = eafp_mgl_empire.4.b
		ai_chance = {
			base = 20
			modifier = { trigger = { infamy >= infamy_threshold:notorious } add = 60 }
		}
		add_modifier = { name = eafp_mgl_empire_halted days = normal_modifier_time }
	}
}

# 4단계 완료: 제국을 무엇으로 묶을지 고른다
eafp_mgl_empire.5 = {
	dlc = dlc_eafp
	type = country_event
	placement = root
	title = eafp_mgl_empire.5.t
	desc = eafp_mgl_empire.5.d
	flavor = eafp_mgl_empire.5.f
	fire_only_once = yes
	duration = 3
	event_image = { video = "votp_monarch_holding_court" }
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "gfx/interface/icons/event_icons/event_imperial_eagle.dds"
	option = {
		name = eafp_mgl_empire.5.a
		default_option = yes
		ai_chance = {
			base = 40
		}
		add_modifier = { name = eafp_mgl_empire_majesty }
	}
	option = {
		name = eafp_mgl_empire.5.b
		ai_chance = {
			base = 30
		}
		add_modifier = { name = eafp_mgl_empire_majesty multiplier = 0.5 }
		add_modifier = { name = eafp_mgl_empire_ten_thousand days = very_long_modifier_time }
	}
	option = {
		name = eafp_mgl_empire.5.c
		ai_chance = {
			base = 30
		}
		add_modifier = { name = eafp_mgl_empire_majesty multiplier = 0.5 }
		add_modifier = { name = eafp_mgl_empire_many_faiths days = very_long_modifier_time }
	}
}
```

### 14.8 기존 저널에 거는 줄

`je_eafp_mgl_unite_the_mongols`의 두 결말에서, 각각 `eafp_mgl.307`과 `eafp_mgl.306`을 부르는 줄 바로 아래에 똑같이 넣는다.

```
trigger_event = { id = eafp_mgl_empire.1 days = 90 popup = yes }
```

### 14.9 국호

`YMU` 블록 안, 기존 「대몽골국」 앞에 넣는다. 우선순위가 10이라 조건이 맞으면 「대몽골국」(0)을 이긴다.

```
	dynamic_country_name = { # 초원 제국의 부활을 끝낸 군주정
		name = dyn_c_eafp_great_mongol_empire
		adjective = dyn_c_great_mongolian_state_adj

		is_main_tag_only = yes
		priority = 10

		trigger = {
			coa_def_monarchy_flag_trigger = yes
			scope:actor ?= { has_variable = eafp_mgl_steppe_empire_restored }
		}
	}
```

## 15. 문구 전문

언어마다 문구가 76개다. 한국어가 원문이고, 영어와 중국어 간체는 같은 뜻으로 옮긴 초벌이다. 두 번역은 원어민 감수를 거치지 않았다.

게임 한국어판은 영유권을 「명분」으로 표기하므로 문구에서는 `[concept_claim]` 링크로 적었다.

### 15.1 한국어

파일 첫 줄은 `l_korean:`이다.

**지역 이름과 저널 묶음**

```yaml
 geographic_region_eafp_mgl_empire_hexi: "하서"
 geographic_region_eafp_mgl_empire_north: "산서와 만주"
 geographic_region_eafp_mgl_empire_capital: "칸의 도시와 황하"
 geographic_region_eafp_mgl_empire_west: "서쪽 초원"
 je_group_eafp_mgl_steppe_empire: "초원 제국의 부활"
```

**저널**

```yaml
 je_eafp_mgl_empire_hexi: "하서로 가는 길"
 je_eafp_mgl_empire_hexi_reason: "고비의 서남쪽, 설산과 사막 사이로 좁고 긴 길이 뻗어 있다. 칭기즈 칸이 초원 밖에서 처음 친 나라가 이 길 위에 있었다. 이 길을 쥐면 서쪽의 대상과 남쪽의 곡식이 함께 들어온다.\n\n영하와 감숙의 모든 주를 우리나 종속국이 차지하고 군제 개혁 「달리는 포대」를 마치면 첫 단계가 끝납니다. [concept_claim]이 있는 주는 반환을 요구할 수 있어 악명이 훨씬 적게 쌓입니다. 외국의 조약항은 세지 않습니다."
 je_eafp_mgl_empire_beyond_the_wall: "장성을 넘어"
 je_eafp_mgl_empire_beyond_the_wall_reason: "장성은 우리를 막으려고 쌓은 벽이다. 그러나 벽에는 문이 있고 문에는 문지기가 있다. 대동의 고개와 요양의 길목, 만주의 숲을 차례로 얻으면 벽은 저절로 우리 등 뒤에 놓인다.\n\n산서와 성경, 길림 남부, 헤이룽장 남부의 네 곳 가운데 세 곳 이상을 우리나 종속국이 차지하고 군제 개혁 「새 역참」을 마치면 다음 단계로 나아갑니다."
 je_eafp_mgl_empire_city_of_the_khan: "칸의 도시"
 je_eafp_mgl_empire_city_of_the_khan_reason: "초원의 노래에는 이름 없는 도시가 하나 나온다. 부르는 사람마다 성문의 수는 달라도 그곳이 칸의 도시라는 말은 한결같다. 성벽을 여는 법을 익혀야 그 노래의 끝을 들을 수 있다.\n\n북경과 하북, 하남의 모든 주를 우리나 종속국이 차지하고 군제 개혁 「성벽을 여는 포」를 마치면 다음 단계로 나아갑니다. 외국의 조약항은 세지 않습니다."
 je_eafp_mgl_empire_sunset_steppe: "해 지는 초원"
 je_eafp_mgl_empire_sunset_steppe_reason: "타림의 오아시스와 일리를 지나면 풀은 다시 길어지고, 강은 바다에 닿지 못한 채 사막으로 스민다. 그 끝에 투르크스탄과 사마르칸트가 있다. 옛 제국의 말들이 물을 마시던 곳이다. 이곳까지 이어야 초원은 하나가 된다.\n\n타림 분지와 일리, 키르기즈스탄, 페르가나, 시르다리야, 우즈베키스탄에 있는 주의 75% 이상을 우리나 종속국이 차지하고 군제 개혁 「큰 몰이」를 마치면 제국이 다시 섭니다. 초원 연맹 회원국의 땅도 우리 땅으로 인정합니다."
```

**군제 개혁 버튼**

```yaml
 je_eafp_mgl_galloping_batteries_button: "군제 개혁: 달리는 포대"
 je_eafp_mgl_galloping_batteries_button_desc: "창기병과 함께 달리는 포대를 꾸린다. 말이 끄는 대포가 돌격의 앞뒤를 받치고, 징집 보병에게 가던 총과 돈은 기병에게 돌린다."
 je_eafp_mgl_relay_stations_button: "군제 개혁: 새 역참"
 je_eafp_mgl_relay_stations_button_desc: "옛 역참 자리에 전신과 창고를 세운다. 갈아탈 말과 탄약이 늘 부대보다 먼저 도착해 있다."
 je_eafp_mgl_wall_breakers_button: "군제 개혁: 성벽을 여는 포"
 je_eafp_mgl_wall_breakers_button_desc: "옛 제국은 성을 만나면 성을 쌓던 장인부터 찾았다. 이제 그 자리에 후장포와 포병 학교가 들어선다."
 je_eafp_mgl_great_hunt_button: "군제 개혁: 큰 몰이"
 je_eafp_mgl_great_hunt_button_desc: "겨울마다 온 군대가 둘러서던 몰이사냥을 되살린다. 사냥감을 세던 솜씨로 이제 말과 탄약과 시간을 센다."
```

**수정치**

```yaml
 eafp_mgl_empire_march: "대칸의 길"
 eafp_mgl_empire_march_desc: "원정이 이어지는 동안 군부의 목소리가 커지고 군사 연구에 힘이 실립니다."
 eafp_mgl_galloping_batteries: "달리는 포대"
 eafp_mgl_galloping_batteries_desc: "대포가 기병과 같은 속도로 달리며 돌격을 받칩니다. 보병 징집은 줄었습니다."
 eafp_mgl_relay_stations: "새 역참"
 eafp_mgl_relay_stations_desc: "전신과 창고로 이어진 역참이 군대를 더 빨리, 더 멀리 보냅니다."
 eafp_mgl_wall_breakers: "성벽을 여는 포"
 eafp_mgl_wall_breakers_desc: "후장포를 다루는 포병이 성벽과 진지를 차례로 무너뜨립니다."
 eafp_mgl_great_hunt: "큰 몰이"
 eafp_mgl_great_hunt_desc: "넓게 둘러싸고 천천히 좁히는 사냥의 기술이 온 군대의 기동이 되었습니다."
 eafp_mgl_empire_spoils: "대칸의 발자국"
 eafp_mgl_empire_spoils_desc: "옛길을 한 걸음 더 나아간 군대가 자부심에 차 있습니다."
 eafp_mgl_empire_halted: "멈춘 말"
 eafp_mgl_empire_halted_desc: "원정을 멈추고 얻은 땅을 돌봅니다. 장군들은 아쉬워합니다."
 eafp_mgl_empire_loosened_reins: "느슨한 고삐"
 eafp_mgl_empire_loosened_reins_desc: "정복의 꿈을 접었다는 소식에 이웃 나라들이 마음을 놓습니다."
 eafp_mgl_empire_majesty: "대칸의 위엄"
 eafp_mgl_empire_majesty_desc: "초원의 제국이 다시 섰다는 이름만으로 명령이 멀리까지 닿습니다."
 eafp_mgl_empire_ten_thousand: "만호의 군대"
 eafp_mgl_empire_ten_thousand_desc: "열에서 만까지 헤아리던 옛 편제가 새 군대의 뼈대가 되었습니다."
 eafp_mgl_empire_many_faiths: "여러 신앙의 제국"
 eafp_mgl_empire_many_faiths_desc: "사원과 모스크와 사당이 저마다의 법대로 문을 엽니다."
```

**툴팁과 국호**

```yaml
 eafp_mgl_empire_path_tt: "네 단계로 이어지는 #r 정복#!의 길을 시작함. 한 단계를 끝낼 때마다 다음 목표와 [concept_claim]을 받으며, 그때마다 멈출 수 있음"
 eafp_mgl_empire_relations_tt: "하서와 만주, 화북, 서쪽 초원의 대상 땅을 가진 모든 나라와의 [concept_relations]가 #r 30#!만큼 악화됨"
 eafp_mgl_empire_restored_tt: "초원의 제국이 다시 섬. 군주정이면 국호가 #b $dyn_c_eafp_great_mongol_empire$#!으로 바뀜"
 eafp_mgl_empire_west_owner_tt: "이 국가나 그 종속국, 초원 연맹 회원국의 소유"
 eafp_map_mgl_subject: "#b [THIS.GetState.GetName]#! · #v [THIS.GetState.GetOwner.GetName]#! 영토\n#P 우리의 종속국#!"
 eafp_map_mgl_league: "#b [THIS.GetState.GetName]#! · #v [THIS.GetState.GetOwner.GetName]#! 영토\n#P 초원 연맹 회원국#!"
 dyn_c_eafp_great_mongol_empire: "대몽골 제국"
```

**이벤트**

```yaml
 eafp_mgl_empire.1.t: "초원 제국의 부활"
 eafp_mgl_empire.1.d: "흩어진 기들이 한 나라로 모이자 오래된 이야기가 다시 사람들 입에 오르기 시작했다. 칭기즈 칸도 초원을 하나로 묶은 다음에야 말머리를 밖으로 돌렸다는 이야기다. 장군들은 하서에서 장성을 넘어 칸의 도시에 이르고, 다시 해 지는 초원으로 뻗는 길을 그려 왔다. 그 길에 들어서면 땅을 쥔 나라들이 모두 우리를 적으로 볼 것이다."
 eafp_mgl_empire.1.f: "회의가 끝나기도 전에 마구간에서는 안장이 하나둘 사라졌다. 마부가 누가 가져갔느냐고 묻자, 가장 어린 견습은 하나를 등 뒤에 감춘 채 모르겠다고 했다."
 eafp_mgl_empire.1.a: "하나가 된 나라를 지키는 것으로 충분하다."
 eafp_mgl_empire.1.b: "안장을 얹어라. 초원의 제국을 다시 세운다."
 eafp_mgl_empire.2.t: "하서의 문"
 eafp_mgl_empire.2.d: "영하와 감숙이 우리 손에 들어왔다. 난주에서 돈황까지 이어진 길로 대상이 다시 오가고, 통행세는 이제 우리 관문에서 걷는다. 장군들은 벌써 동쪽을 보고 있다. 산서의 고개와 만주의 숲을 얻으면 장성은 더는 우리를 막는 벽이 아니다."
 eafp_mgl_empire.2.f: "관문지기는 지금까지 통행세 장부를 세 번 태웠다고 했다. 네 번째 장부를 받아 든 그는 이번에는 표지를 비워 두겠다고 했다."
 eafp_mgl_empire.2.a: "장성을 넘는다."
 eafp_mgl_empire.2.b: "말을 쉬게 할 때다. 여기서 멈춘다."
 eafp_mgl_empire.3.t: "벽의 안쪽"
 eafp_mgl_empire.3.d: "북쪽의 고개와 숲이 우리에게 길을 내주었다. 장성은 이제 우리 땅 한가운데를 지나는 오래된 담일 뿐이다. 남쪽으로 며칠만 더 달리면 북경이다. 초원에서는 그곳을 오랫동안 칸의 도시라고 불러 왔다."
 eafp_mgl_empire.3.f: "장성을 넘던 날, 병사 하나가 말에서 내려 벽을 손으로 쓸어 보았다. 할머니는 이 벽이 하늘에 닿는다고 했다. 그는 말 등에 올라서서 높이를 재어 보고는, 집에 보내는 편지에는 조금 높여 적기로 했다."
 eafp_mgl_empire.3.a: "칸의 도시로 간다."
 eafp_mgl_empire.3.b: "성벽이 보이는 곳에서 멈춘다."
 eafp_mgl_empire.4.t: "칸의 도시에서"
 eafp_mgl_empire.4.d: "북경의 성문에 우리 군기가 섰다. 황하까지 이어진 들판에서는 기병이 지나간 길을 따라 농부들이 다시 밭을 갈고 있다. 이제 남은 곳은 서쪽이다. 타림의 오아시스에서 일리의 초원을 지나 사마르칸트의 성벽까지, 옛 제국의 서쪽 땅은 아직 남의 깃발 아래 있다."
 eafp_mgl_empire.4.f: "궁의 문지방이 높아 말을 들일 수 없다고 하자 병사들이 문지방을 떼어 냈다. 늙은 문지기는 그것을 장작더미가 아니라 창고로 옮겼다. 지난번에도 그렇게 해 두었다가 다시 끼웠다고 했다."
 eafp_mgl_empire.4.a: "해 지는 쪽으로 말을 몬다."
 eafp_mgl_empire.4.b: "칸의 도시에 천막을 친다."
 eafp_mgl_empire.5.t: "다시 선 제국"
 eafp_mgl_empire.5.d: "황하에서 시르다리야까지 한 깃발 아래 놓였다. 초원의 제국이 돌아왔다고 쓰는 신문도 있고, 아직 우리를 뭐라고 부를지 정하지 못한 신문도 있다. 그러나 말 위에서 얻은 땅을 말 위에서 다스릴 수는 없다. 이 넓은 나라를 무엇으로 묶을지 정해야 한다."
 eafp_mgl_empire.5.f: "사마르칸트에서 띄운 편지가 북경에 닿았다. 봉투에는 역참 도장이 서른네 개 찍혀 있었다. 받은 사람은 편지보다 봉투를 더 오래 들여다보았다."
 eafp_mgl_empire.5.a: "대칸의 이름이 온 땅을 묶을 것이다."
 eafp_mgl_empire.5.b: "만호의 군대가 나라의 뼈대다."
 eafp_mgl_empire.5.c: "저마다의 신과 법을 그대로 두라."
```

### 15.2 영어

파일 첫 줄은 `l_english:`이다.

**지역 이름과 저널 묶음**

```yaml
 geographic_region_eafp_mgl_empire_hexi: "Hexi"
 geographic_region_eafp_mgl_empire_north: "Shanxi and Manchuria"
 geographic_region_eafp_mgl_empire_capital: "The Khan's City and the Yellow River"
 geographic_region_eafp_mgl_empire_west: "The Western Steppe"
 je_group_eafp_mgl_steppe_empire: "Rebirth of the Steppe Empire"
```

**저널**

```yaml
 je_eafp_mgl_empire_hexi: "The Road to Hexi"
 je_eafp_mgl_empire_hexi_reason: "Southwest of the Gobi a long, narrow road runs between snow peaks and desert. The first country Chinggis Khan struck beyond the steppe stood upon it. Whoever holds this road receives the caravans of the west and the grain of the south together.\n\nThe first stage ends once we or our subjects hold every state in Ningxia and Gansu and the military reform “Galloping Batteries” is complete. States we claim can be demanded back at a far lower cost in infamy. Foreign treaty ports are not counted."
 je_eafp_mgl_empire_beyond_the_wall: "Beyond the Long Wall"
 je_eafp_mgl_empire_beyond_the_wall_reason: "The Long Wall was built to keep us out. But a wall has gates, and a gate has a keeper. Take the passes of Datong, the approaches to Liaoyang and the forests of Manchuria one by one, and the wall will find itself behind us.\n\nThe stage ends once we or our subjects hold at least three of the four states of Shanxi, Shengjing, Southern Jilin and Southern Heilongjiang and the military reform “The New Relay” is complete."
 je_eafp_mgl_empire_city_of_the_khan: "The City of the Khan"
 je_eafp_mgl_empire_city_of_the_khan_reason: "The songs of the steppe tell of a city without a name. Every singer gives it a different number of gates, yet all agree that it belongs to the khan. Only those who learn to open walls will hear how the song ends.\n\nThe stage ends once we or our subjects hold every state in Beijing, Hebei and Henan and the military reform “Guns That Open Walls” is complete. Foreign treaty ports are not counted."
 je_eafp_mgl_empire_sunset_steppe: "The Steppe of the Setting Sun"
 je_eafp_mgl_empire_sunset_steppe_reason: "Beyond the oases of the Tarim and the Ili the grass grows tall again, and rivers sink into the desert without ever finding a sea. At the end lie Turkestan and Samarkand, where the horses of the old empire once drank. Only when the road reaches them will the steppe be one.\n\nThe empire stands again once we or our subjects hold at least 75% of the states in the Tarim Basin, Ili, Kirghizia, Fergana, Syrdarya and Uzbekia and the military reform “The Great Hunt” is complete. Land held by members of the Steppe League also counts."
```

**군제 개혁 버튼**

```yaml
 je_eafp_mgl_galloping_batteries_button: "Reform: Galloping Batteries"
 je_eafp_mgl_galloping_batteries_button_desc: "Raise batteries that can gallop beside the lancers. Horse-drawn guns will support the charge from start to finish, and the rifles and money once spent on infantry levies will go to the cavalry."
 je_eafp_mgl_relay_stations_button: "Reform: The New Relay"
 je_eafp_mgl_relay_stations_button_desc: "Set up telegraphs and depots where the old relay stations stood. Fresh horses and ammunition will always arrive before the troops do."
 je_eafp_mgl_wall_breakers_button: "Reform: Guns That Open Walls"
 je_eafp_mgl_wall_breakers_button_desc: "When the old empire met a fortress, it first sought out the craftsmen who had built it. Breech-loading guns and an artillery school will now take their place."
 je_eafp_mgl_great_hunt_button: "Reform: The Great Hunt"
 je_eafp_mgl_great_hunt_button_desc: "Revive the winter hunt in which the whole army once closed its ring. The skill that counted game will now count horses, ammunition and hours."
```

**수정치**

```yaml
 eafp_mgl_empire_march: "The Great Khan's Road"
 eafp_mgl_empire_march_desc: "While the campaign lasts, the army speaks louder and military research gathers pace."
 eafp_mgl_galloping_batteries: "Galloping Batteries"
 eafp_mgl_galloping_batteries_desc: "Guns keep pace with the cavalry and support its charge. Fewer infantry are levied."
 eafp_mgl_relay_stations: "The New Relay"
 eafp_mgl_relay_stations_desc: "Relay stations joined by telegraph and depot send the army farther and faster."
 eafp_mgl_wall_breakers: "Guns That Open Walls"
 eafp_mgl_wall_breakers_desc: "Gunners trained on breech-loaders bring down walls and positions one after another."
 eafp_mgl_great_hunt: "The Great Hunt"
 eafp_mgl_great_hunt_desc: "The hunter’s art of circling wide and closing slowly has become the manoeuvre of an entire army."
 eafp_mgl_empire_spoils: "In the Great Khan's Footsteps"
 eafp_mgl_empire_spoils_desc: "The army takes pride in having gone one step farther along the old road."
 eafp_mgl_empire_halted: "Horses at Rest"
 eafp_mgl_empire_halted_desc: "The campaign has halted and the land already won is being tended. The generals are disappointed."
 eafp_mgl_empire_loosened_reins: "Loosened Reins"
 eafp_mgl_empire_loosened_reins_desc: "Our neighbors are relieved to hear that the dream of conquest has been set aside."
 eafp_mgl_empire_majesty: "Majesty of the Great Khan"
 eafp_mgl_empire_majesty_desc: "The name of a steppe empire reborn is enough to carry its commands to distant lands."
 eafp_mgl_empire_ten_thousand: "The Army of Ten Thousands"
 eafp_mgl_empire_ten_thousand_desc: "The old order that counted from ten to ten thousand has become the frame of a new army."
 eafp_mgl_empire_many_faiths: "An Empire of Many Faiths"
 eafp_mgl_empire_many_faiths_desc: "Temples, mosques and shrines open their doors, each according to its own law."
```

**툴팁과 국호**

```yaml
 eafp_mgl_empire_path_tt: "We set out on a path of #r conquest#! in four stages. Each completed stage brings the next goal and its [Concept('concept_claim','$concept_claims$')], and each time we may choose to stop"
 eafp_mgl_empire_relations_tt: "[concept_relations] with every country holding target land in Hexi, Manchuria, North China or the western steppe worsen by #r 30#!"
 eafp_mgl_empire_restored_tt: "The steppe empire stands again. Under a monarchy, our country is renamed the #b $dyn_c_eafp_great_mongol_empire$#!"
 eafp_mgl_empire_west_owner_tt: "Owned by this country, one of its subjects, or a member of the Steppe League"
 eafp_map_mgl_subject: "#b [THIS.GetState.GetName]#! · Held by #v [THIS.GetState.GetOwner.GetName]#!\n#P Our subject#!"
 eafp_map_mgl_league: "#b [THIS.GetState.GetName]#! · Held by #v [THIS.GetState.GetOwner.GetName]#!\n#P Member of the Steppe League#!"
 dyn_c_eafp_great_mongol_empire: "Great Mongol Empire"
```

**이벤트**

```yaml
 eafp_mgl_empire.1.t: "Rebirth of the Steppe Empire"
 eafp_mgl_empire.1.d: "Now that the scattered banners have gathered into one country, an old story is on people’s lips again: even Chinggis Khan bound the steppe together before he turned his horse outward. The generals have drawn a road that runs from Hexi over the Long Wall to the City of the Khan, and on toward the steppe of the setting sun. Once we set foot on it, every country that holds that land will see us as an enemy."
 eafp_mgl_empire.1.f: "Before the council had ended, saddles began to vanish from the stables one by one. When the groom asked who was taking them, the youngest apprentice, hiding one behind his back, said he had no idea."
 eafp_mgl_empire.1.a: "It is enough to guard the country we have made one."
 eafp_mgl_empire.1.b: "Saddle the horses. The steppe empire shall rise again."
 eafp_mgl_empire.2.t: "The Gate of Hexi"
 eafp_mgl_empire.2.d: "Ningxia and Gansu are in our hands. Caravans travel the road from Lanzhou to Dunhuang once more, and the tolls are now collected at our gates. The generals are already looking east. With the passes of Shanxi and the forests of Manchuria, the Long Wall will no longer be a wall against us."
 eafp_mgl_empire.2.f: "The gatekeeper said he had burned the toll ledgers three times so far. Handed the fourth, he decided that this time he would leave the cover blank."
 eafp_mgl_empire.2.a: "Over the Long Wall."
 eafp_mgl_empire.2.b: "The horses need rest. We stop here."
 eafp_mgl_empire.3.t: "The Inner Side of the Wall"
 eafp_mgl_empire.3.d: "The passes and forests of the north have opened a way for us. The Long Wall is now only an old fence running through the middle of our land. A few more days’ ride to the south lies Beijing. On the steppe it has long been called the City of the Khan."
 eafp_mgl_empire.3.f: "On the day they crossed the Wall, a soldier dismounted and ran his hand along it. His grandmother had told him it touched the sky. He stood on his horse’s back to measure it, and decided to make it a little taller in his letter home."
 eafp_mgl_empire.3.a: "To the City of the Khan."
 eafp_mgl_empire.3.b: "We halt within sight of its walls."
 eafp_mgl_empire.4.t: "In the City of the Khan"
 eafp_mgl_empire.4.d: "Our standard flies above the gates of Beijing. On the plains that stretch to the Yellow River, farmers are plowing again along the tracks our cavalry left. Only the west remains. From the oases of the Tarim across the steppe of the Ili to the walls of Samarkand, the western lands of the old empire still lie under other flags."
 eafp_mgl_empire.4.f: "Told that the palace thresholds were too high for horses, the soldiers pulled them out. The old doorkeeper carried them not to the woodpile but to the storeroom. He had done the same last time, he said, and put them back afterward."
 eafp_mgl_empire.4.a: "Ride toward the setting sun."
 eafp_mgl_empire.4.b: "Pitch our tents in the City of the Khan."
 eafp_mgl_empire.5.t: "The Empire Stands Again"
 eafp_mgl_empire.5.d: "From the Yellow River to the Syr Darya, the land lies under one banner. Some newspapers write that the steppe empire has returned; others have yet to decide what to call us. But land won on horseback cannot be governed from horseback. We must choose what will bind so wide a country together."
 eafp_mgl_empire.5.f: "A letter posted in Samarkand reached Beijing. Its envelope bore the stamps of thirty-four relay stations. The man who received it studied the envelope longer than the letter."
 eafp_mgl_empire.5.a: "The name of the Great Khan will bind the land."
 eafp_mgl_empire.5.b: "The army of ten thousands is the frame of the state."
 eafp_mgl_empire.5.c: "Let each keep its own gods and laws."
```

### 15.3 중국어 간체

파일 첫 줄은 `l_simp_chinese:`이다.

**지역 이름과 저널 묶음**

```yaml
 geographic_region_eafp_mgl_empire_hexi: "河西"
 geographic_region_eafp_mgl_empire_north: "山西与满洲"
 geographic_region_eafp_mgl_empire_capital: "汗之城与黄河"
 geographic_region_eafp_mgl_empire_west: "西部草原"
 je_group_eafp_mgl_steppe_empire: "草原帝国的复兴"
```

**저널**

```yaml
 je_eafp_mgl_empire_hexi: "通往河西之路"
 je_eafp_mgl_empire_hexi_reason: "戈壁西南，雪山与沙漠之间延伸着一条狭长的道路。成吉思汗在草原之外最先攻打的国家，就在这条路上。握住这条路，西方的商队与南方的粮食便会一同到来。\n\n由我国或附属国占有宁夏与甘肃的全部地区，并完成军制改革“奔驰的炮队”后，第一阶段即告结束。对拥有宣称的地区可以要求归还，产生的恶名会少得多。外国的条约港不计入。"
 je_eafp_mgl_empire_beyond_the_wall: "越过长城"
 je_eafp_mgl_empire_beyond_the_wall_reason: "长城是为阻挡我们而筑的墙。然而墙有门，门有守门人。逐一拿下大同的隘口、辽阳的要道与满洲的森林，这道墙自会落到我们身后。\n\n山西、盛京、吉林南部、黑龙江南部四地之中，由我国或附属国占有至少三地，并完成军制改革“新驿站”后，便可进入下一阶段。"
 je_eafp_mgl_empire_city_of_the_khan: "汗之城"
 je_eafp_mgl_empire_city_of_the_khan_reason: "草原的歌谣里有一座无名之城。歌者口中的城门数目各不相同，却都说那是汗的城。唯有学会打开城墙的人，才能听到这首歌的结尾。\n\n由我国或附属国占有北京、河北与河南的全部地区，并完成军制改革“破城之炮”后，便可进入下一阶段。外国的条约港不计入。"
 je_eafp_mgl_empire_sunset_steppe: "日落的草原"
 je_eafp_mgl_empire_sunset_steppe_reason: "越过塔里木的绿洲与伊犁，草又长高了，河流不等汇入大海便没入沙漠。尽头是突厥斯坦与撒马尔罕，昔日帝国的战马曾在那里饮水。道路通到那里，草原才算合而为一。\n\n塔里木盆地、伊犁、吉尔吉斯、费尔干纳、锡尔河与乌兹别克境内至少75%的地区由我国或附属国占有，并完成军制改革“大围猎”后，帝国便会重新屹立。草原联盟成员国的土地也计算在内。"
```

**군제 개혁 버튼**

```yaml
 je_eafp_mgl_galloping_batteries_button: "军制改革：奔驰的炮队"
 je_eafp_mgl_galloping_batteries_button_desc: "组建能与枪骑兵并驰的炮队。马拉的火炮支援冲锋的首尾，原本用于征召步兵的枪支与钱款转给骑兵。"
 je_eafp_mgl_relay_stations_button: "军制改革：新驿站"
 je_eafp_mgl_relay_stations_button_desc: "在旧驿站的原址设立电报与仓库。换乘的马匹与弹药总比部队先到。"
 je_eafp_mgl_wall_breakers_button: "军制改革：破城之炮"
 je_eafp_mgl_wall_breakers_button_desc: "昔日的帝国遇到城池，先去寻找筑城的工匠。如今由后膛炮与炮兵学校取而代之。"
 je_eafp_mgl_great_hunt_button: "军制改革：大围猎"
 je_eafp_mgl_great_hunt_button_desc: "恢复每年冬天全军合围的大猎。昔日清点猎物的本领，如今用来清点马匹、弹药与时间。"
```

**수정치**

```yaml
 eafp_mgl_empire_march: "大汗之路"
 eafp_mgl_empire_march_desc: "远征期间，军方的声音更加响亮，军事研究也更受重视。"
 eafp_mgl_galloping_batteries: "奔驰的炮队"
 eafp_mgl_galloping_batteries_desc: "火炮与骑兵同速奔驰，支援冲锋。步兵的征召有所减少。"
 eafp_mgl_relay_stations: "新驿站"
 eafp_mgl_relay_stations_desc: "由电报与仓库相连的驿站，让军队走得更快、更远。"
 eafp_mgl_wall_breakers: "破城之炮"
 eafp_mgl_wall_breakers_desc: "操作后膛炮的炮兵，将城墙与阵地逐一摧毁。"
 eafp_mgl_great_hunt: "大围猎"
 eafp_mgl_great_hunt_desc: "远远包围、慢慢收紧的狩猎之术，成了全军的机动战法。"
 eafp_mgl_empire_spoils: "大汗的足迹"
 eafp_mgl_empire_spoils_desc: "军队沿着古道又前进了一步，满怀自豪。"
 eafp_mgl_empire_halted: "驻足的战马"
 eafp_mgl_empire_halted_desc: "远征止步，转而经营已得的土地。将军们颇感惋惜。"
 eafp_mgl_empire_loosened_reins: "放松的缰绳"
 eafp_mgl_empire_loosened_reins_desc: "听闻我们放下了征服之梦，邻国都松了一口气。"
 eafp_mgl_empire_majesty: "大汗的威严"
 eafp_mgl_empire_majesty_desc: "仅凭草原帝国重现于世之名，号令便可传至远方。"
 eafp_mgl_empire_ten_thousand: "万户之军"
 eafp_mgl_empire_ten_thousand_desc: "由十户数至万户的旧编制，成了新军的骨架。"
 eafp_mgl_empire_many_faiths: "多信仰的帝国"
 eafp_mgl_empire_many_faiths_desc: "寺院、清真寺与祠庙，各依自己的规矩开门。"
```

**툴팁과 국호**

```yaml
 eafp_mgl_empire_path_tt: "踏上分为四个阶段的#r 征服#!之路。每完成一个阶段，便会获得下一个目标与相应的[concept_claim]，届时也可以选择止步"
 eafp_mgl_empire_relations_tt: "与在河西、满洲、华北及西部草原占有目标土地的所有国家，[concept_relations]恶化#r 30#!"
 eafp_mgl_empire_restored_tt: "草原帝国重新屹立。若为君主制，国号将改为#b $dyn_c_eafp_great_mongol_empire$#!"
 eafp_mgl_empire_west_owner_tt: "属于该国、其附属国或草原联盟成员国"
 eafp_map_mgl_subject: "#b [THIS.GetState.GetName]#! · #v [THIS.GetState.GetOwner.GetName]#!领土\n#P 我国的附属国#!"
 eafp_map_mgl_league: "#b [THIS.GetState.GetName]#! · #v [THIS.GetState.GetOwner.GetName]#!领土\n#P 草原联盟成员国#!"
 dyn_c_eafp_great_mongol_empire: "大蒙古帝国"
```

**이벤트**

```yaml
 eafp_mgl_empire.1.t: "草原帝国的复兴"
 eafp_mgl_empire.1.d: "散落的各旗聚成一国之后，一个古老的故事又挂在了人们嘴边：就连成吉思汗，也是先把草原合而为一，才拨转马头向外而去。将军们画出了一条路，从河西越过长城，抵达汗之城，再伸向日落的草原。一旦踏上这条路，占有那些土地的国家都会视我们为敌。"
 eafp_mgl_empire.1.f: "会还没开完，马厩里的马鞍便一副副不见了。马夫问是谁拿的，年纪最小的学徒把一副藏在身后，说自己不知道。"
 eafp_mgl_empire.1.a: "守住这个合而为一的国家，便已足够。"
 eafp_mgl_empire.1.b: "备鞍。我们要重建草原的帝国。"
 eafp_mgl_empire.2.t: "河西之门"
 eafp_mgl_empire.2.d: "宁夏与甘肃已入我手。从兰州到敦煌的路上商队重又往来，过路税如今由我们的关口征收。将军们已把目光投向东方。只要拿下山西的隘口与满洲的森林，长城便不再是阻挡我们的墙。"
 eafp_mgl_empire.2.f: "守关人说，过路税的账簿他已经烧过三回。接过第四本时，他说这回封面就先空着。"
 eafp_mgl_empire.2.a: "越过长城。"
 eafp_mgl_empire.2.b: "该让马歇歇了。就此止步。"
 eafp_mgl_empire.3.t: "墙的内侧"
 eafp_mgl_empire.3.d: "北方的隘口与森林为我们让开了路。长城如今不过是横贯我们土地中央的一道旧墙。再往南驰骋数日便是北京。在草原上，人们很久以来都称那里为汗之城。"
 eafp_mgl_empire.3.f: "越过长城那天，一名士兵下马，伸手抚过墙面。祖母说过，这道墙一直通到天上。他站上马背量了量高度，决定在家书里把它写得再高一些。"
 eafp_mgl_empire.3.a: "前往汗之城。"
 eafp_mgl_empire.3.b: "在望得见城墙的地方止步。"
 eafp_mgl_empire.4.t: "在汗之城"
 eafp_mgl_empire.4.d: "北京的城门上竖起了我们的军旗。在绵延至黄河的原野上，农夫们沿着骑兵走过的路重又耕起地来。剩下的只有西方。从塔里木的绿洲，经伊犁的草原，直到撒马尔罕的城墙，昔日帝国的西部土地仍在他人的旗帜之下。"
 eafp_mgl_empire.4.f: "听说宫中门槛太高，马进不去，士兵们便把门槛拆了下来。老门房没有把它们堆进柴垛，而是搬进了库房。他说上回也是这样收着，后来又装了回去。"
 eafp_mgl_empire.4.a: "策马奔向日落之处。"
 eafp_mgl_empire.4.b: "在汗之城扎下营帐。"
 eafp_mgl_empire.5.t: "重新屹立的帝国"
 eafp_mgl_empire.5.d: "从黄河到锡尔河，尽归一面旗帜之下。有的报纸写道，草原的帝国回来了；也有的报纸还没想好该怎么称呼我们。然而马上得来的土地，不能在马上治理。必须决定以什么来维系这个辽阔的国家。"
 eafp_mgl_empire.5.f: "一封从撒马尔罕寄出的信到了北京。信封上盖着三十四个驿站的戳记。收信人端详信封的时间，比读信还久。"
 eafp_mgl_empire.5.a: "大汗之名将维系整片土地。"
 eafp_mgl_empire.5.b: "万户之军便是国家的骨架。"
 eafp_mgl_empire.5.c: "让各方保留各自的神明与律法。"
```

## 16. 검증 계획

### 16.1 파일 검사

Victoria 3 1.15.3 디버그 모드에서 원정 이벤트 5개의 로드를 확인했다. 새 몽골 스크립트에 해당하는 오류는 로그에 없었다. 아래 파일 검사는 실제 구현 파일을 대상으로 했다. 16.2절의 플레이 검증은 남아 있다.

- [x] 새 게임 파일과 수정한 게임 파일이 모두 UTF-8 BOM, CRLF이고 중괄호 짝이 맞는다
- [x] 저널·이벤트·버튼·수정치·지역·묶음 이름이 정의한 곳과 부르는 곳에서 같다
- [x] 세 언어의 문구 키가 똑같고 빠지거나 겹친 키가 없다
- [x] 문구에 왕조 이름이 없다
- [x] 쓰이지 않는 수정치, 버튼, 문구가 없다
- [x] 문서의 흐름도가 모두 그려진다

### 16.2 게임에서 볼 것

```mermaid
flowchart TD
    A["디버그 모드로 통일 몽골 준비"] --> B["이벤트 1을 직접 띄움"]:::ev
    B --> C{"거절과 수락을<br/>따로 확인"}:::ch
    C --> D["1단계 저널 화면"]:::je
    D --> E["기술과 병종을 맞추고 버튼 확인"]
    E --> F["대상 주를 하나씩 넘겨받으며<br/>툴팁과 지도 확인"]
    F --> G["이벤트 2에서 5까지 반복"]:::ev
    G --> H["국호, 승인국 지위, 수정치 확인"]:::good
    H --> I["오류 로그 확인"]:::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef ch fill:#e9d5ff,stroke:#7e22ce,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 우선 | 확인할 것 | 틀리면 |
|---|---|---|
| 1 | 저널 완료 조건에 대상 주가 이름별로 나오고 달성 표시가 바뀌는가 | 주마다 `country_or_subject_owns_entire_state_region`을 한 줄씩 쓰는 방식으로 바꾼다. 이때 조약항이 있는 주는 따로 처리한다 |
| 2 | 군대 구성 비율에 징집 대대가 들어가는가 | 들어가면 비율을 5~10%p 낮춘다 |
| 3 | 개혁 수정치가 부대 공격력 툴팁에 나타나는가 | 병종별 키가 국가에서 부대로 전해지는지 다시 본다 |
| 4 | 영유권 요구의 악명이 9.2절 범위에 드는가 | 관심 단계와 게임 규칙의 악명 설정을 확인한다 |
| 5 | 저널 묶음 제목과 기병대 그림이 보이는가 | 묶음 정의의 `themed`와 그림 경로를 확인한다 |
| 6 | 4단계 완료 뒤 국호가 바뀌는가 | 우선순위와 `scope:actor` 조건을 확인한다 |
| 7 | 저널이 끝난 뒤 「대칸의 길」이 사라지는가 | 저널이 아니라 국가에 붙었는지 확인한다 |
| 8 | 혁명 뒤에도 저널이 이어지는가 | `can_revolution_inherit`를 확인한다 |
| 9 | AI가 다룬 판에서 몽골이 중국·러시아에 연달아 덤벼 멸망하지 않는가 | 선택 확률을 더 낮춘다 |

## 17. 작업 분담

구현은 서로 다른 파일을 만지는 묶음으로 나눌 수 있다. 이름과 키는 이 문서에서 이미 정해졌으므로 A부터 D까지는 동시에 진행해도 된다.

```mermaid
flowchart LR
    subgraph P1["동시에 진행"]
        A["A 저널·지역·묶음"]:::je
        B["B 이벤트·기존 저널 연결"]:::je
        C["C 버튼·수정치·국호"]:::je
        D["D 세 언어 문구"]:::je
    end
    subgraph P2["동시에 검토"]
        E["E 문법과 스코프"]:::ev
        F["F 키와 참조"]:::ev
        G["G 한국어 교열"]:::ev
        H["H 영어·중국어 감수"]:::ev
        I["I 흐름도 문서"]:::ev
    end
    P1 --> P2 --> T["게임 실행 시험"]:::good

    classDef je fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef ev fill:#fef3c7,stroke:#b45309,color:#000
    classDef good fill:#bbf7d0,stroke:#15803d,color:#000
```

| 묶음 | 만지는 파일 | 끝났다고 볼 기준 |
|---|---|---|
| A | 새 저널 파일, 지역, 저널 묶음 | 14.2, 14.3, 14.6절의 코드가 들어감 |
| B | 새 이벤트 파일, 기존 몽골 저널 파일의 두 줄 | 14.7, 14.8절의 코드가 들어감 |
| C | 몽골 버튼·수정치 파일, 중국 국호 파일 | 14.4, 14.5, 14.9절의 코드가 들어감 |
| D | 새 문구 파일 3개 | 15절의 문구가 언어마다 모두 들어감 |
| E~H | 고치지 않고 보고만 함 | 지적 사항마다 파일과 줄이 적힘 |
| I | `docs/mongolia_content.md`, `docs/journal_map_modes.md` | 새 절과 표가 들어가고 흐름도가 그려짐 |

## 18. 남은 결정과 조절할 수치

구현을 막는 결정은 없다. 아래는 시험해 보고 바꿀 만한 것들이다.

| 항목 | 지금 값 | 바꾼다면 |
|---|---|---|
| 이벤트 1이 뜨는 때 | 통합 90일 뒤 | 통일의 여운을 더 주려면 1년 |
| 제국의 길 악명 | +5 | 스페인처럼 +10으로 올리면 1단계 전쟁이 늦어진다 |
| 창기병 비율 | 20 → 30 → 40% | 번거로우면 20 → 25 → 30% |
| 2·4단계 완료 기준 | 75% | 더 어렵게 하려면 100% |
| 「멈춘 말」의 보상 | 5년 | 고르는 사람이 없으면 10년 |
| 「대칸의 위엄」 | 영구 | 너무 강하면 20년 |
| 시간 제한 | 없음 | 긴장감이 부족하면 단계마다 15년과 재도전 선택지 |
| 4단계 대상 | 여섯 곳 | 이른 시기에 끝난다면 호라즘과 메르브를 더한다 |

## 19. 부록: 근거

### 19.1 확인한 바닐라 규칙

경로는 바닐라 1.15.3 기준이다.

| 내용 | 위치 |
|---|---|
| 스페인 4단계 저널 | `common/journal_entries/06_spanish_africa.txt` |
| 스페인 단계 이벤트 | `events/iberia_events/spanish_africa_events.txt` |
| 길을 고르는 이벤트 | `events/iberia_events/spanish_new_world_events.txt`의 `.1` |
| 단계마다 누르는 버튼 | `common/scripted_buttons/06_reconquista_buttons.txt` |
| 영유권이 악명을 75% 줄임 | `common/defines/00_defines.txt:1111` |
| 악명이 해마다 5씩 줄어듦 | `common/defines/00_defines.txt:996` |
| 앞 시대 기술 추가 비용 | `common/defines/00_defines.txt:1834` |
| 휴전 60개월 | `common/defines/00_defines.txt:938` |
| 주의 악명 공식 | `common/script_values/00_infamy_values.txt` |
| 반환 요구의 책략 공식 | `common/war_goal_types/21_return_state.txt` |
| 나라 등급별 책략 | `common/country_ranks/00_country_ranks.txt` |
| 병종 능력치 | `common/combat_unit_types/00_land_combat_unit_types.txt` |
| 기술의 선행 관계 | `common/technology/technologies/20_military.txt` |
| 주별로 달성 여부를 보여 주는 문법 | `common/journal_entries/00_east_indies.txt:23-47` |
| 병종별 공격력을 국가에 주는 예 | `common/company_types/00_companies_china.txt:145` |
| 국호의 우선순위 규칙 | `common/dynamic_country_names/dynamic_country_names.md` |
| 승인국 지위를 주는 효과 | `events/soi_events/00_earn_recognition_events.txt` |

### 19.2 알아 둘 함정

1. **지역 이름이 붙은 반복자는 스크립트 값 안에서 0이 된다.** `every_state_in_<지역>`은 오류도 내지 않고 0을 돌려준다(`common/script_values/eafp_colonize_korea_values.txt:2`). 트리거와 효과에서는 쓸 수 있고, 이 모드의 만주 저널이 이미 그렇게 쓴다(`common/journal_entries/eafp_kor_manchuria_management.txt:117`).
2. **보병과 경전차용 공격력 수정치는 없다.** 엔진 목록에 있는 것은 기병 네 병종과 화포 네 병종, 중전차뿐이다. 참호 보병 등 셋은 더하기 방식만 있다. 새로 정의해도 효과가 있을지 알 수 없어 쓰지 않는다.
3. **지형 공격력 수정치 `unit_offense_developed_mult`는 쓰지 않는다.** 바닐라에서 지형 이름표에만 나온다.
4. **조약항을 빼지 않으면 막힌다.** `country_or_subject_owns_entire_state_region`은 조약항까지 포함해 판정한다. 성경의 포트 아서나 천진에 조약항이 생기면 그 나라와 전쟁해야만 단계가 끝난다.
5. **게임 한국어판의 `[concept_claim]`은 「명분」이다.** 문구에 영유권이라고 직접 쓰면 화면의 용어와 어긋난다.

### 19.3 확인 수준

| 수준 | 항목 |
|---|---|
| 게임 파일로 확인 | 문법 용례, 수정치 정의, 병종 능력치, 기술 관계, 악명·책략 공식, 영상과 그림 파일의 존재 |
| 세이브로 확인 | 시대별 소유국, 인구와 GDP, 몽골의 기술 보유 시점(1836~1882년) |
| 계산과 어림 | 단계별 악명, 군대 비교, 연표 |
| 확인하지 못함 | 실제 실행 결과, 군대 비율의 분모, 1882년 이후의 소유국과 기술, AI의 장기 행동 |
