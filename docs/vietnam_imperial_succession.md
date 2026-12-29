# 후에의 옥새 · 응우옌 황실의 계승

**베트남 콘텐츠 기획안 · 1836~1936**　[대남과 남월의 길](./vietnam_content.md)

새 황제가 오르면 러시아처럼 즉위 소식과 함께 다음 후계자가 정해진다. **플레이어가 고르는 것은 건복제의 뒤를 이을 형제 두 명 중 한 명뿐이다.** 별도 일지나 계승 점수, 섭정 관리, 반복 결정은 없다. 실제로 황제가 되지 못한 사람이 대통을 잇는 경우에도 [실존 황족 명부](#princes)에서 한 명을 자동으로 세운다.

## 1. 프랑스가 개입하지 않는 대남

```mermaid
flowchart TD
    A["1836 명명제"] --> B["소치제 · 장남"]
    B --> C["사덕제 · 차남"]
    C -->|"1883 유조"| D["육덕제 · 사덕제의 양자"]
    D -->|"사흘 만에 폐위"| E["협화제 · 사덕제의 아우"]
    E -->|"보정대신의 정변"| F["건복제 · 사덕제의 양자"]
    F -->|"1884 병환"| G{"누구를 세울 것인가"}
    G ==>|"가 · 아우"| H["함의제"]
    G -->|"나 · 형"| I["동경제"]
    H -->|"1885 강제 폐위 없음"| J["함의제 계속 재위"]
    J -->|"사망 또는 양위할 때"| K["아들 브우짝<br/>부재 시 민득 등 검토"]
    I -->|"사망 또는 양위할 때"| L["계정제 · 동경제의 아들"]
    L --> M["보대제 · 계정제의 아들"]
    style G fill:#FFF2D8,stroke:#996013,color:#583A0A
    style J fill:#DCF5E8,stroke:#277456,color:#134B38
```

### 유일한 선택 사건 ‘건복제의 두 형제’

> 건복제에게는 아직 자식이 없다. 병이 깊어지자 보정대신들은 어린 아우 응릭을 궁으로 모셔 오자고 청했다. 형 응끼는 사덕제의 양자로 일찍부터 궁에서 자랐다.

| 선택지 | 건복제 승하 시 | 프랑스가 개입하지 않으면 |
|---|---|---|
| **가. 아우 응릭을 맞아들이라.** | 함의제 즉위. 역사상 조정의 선택이자 AI 기본값 | 1936년까지 재위할 수 있다. 사망·양위 시 브우짝 → 민득 → 적격 종친 순으로 잇는다 |
| **나. 형 응끼에게 대통을 맡기라.** | 동경제가 한 해 일찍 즉위 | 장남 브우다오가 1885년에 태어나면 후계자로 정한다. 뒤에 계정제로 즉위하고, 아들 빈투이가 보대제로 잇는다 |

선택 즉시 건복제가 승하하고 선택한 사람이 즉위한다. 두 사람 중 한 명만 적격이면 자동으로 그를 세운다. 둘 다 없으면 [실존 황족 명부](#princes)에서 홍흐우부터 검토한다. 어느 선택에도 보상이나 불이익은 붙이지 않는다.

**역사와 가정**　1883년 육덕제와 협화제를 차례로 끌어내린 주체는 후에의 보정대신들이었다. 협화제와 대신들의 갈등에는 프랑스와의 관계도 얽혔다. 독립국에서도 같은 정변이 일어난다는 것은 짧은 재위들을 살리기 위한 게임상의 가정이다. 독립국 문안에서는 프랑스에 보낸 밀서 대신 황제와 대신들의 권력 다툼만 다룬다. [육덕제 폐위][reading] · [협화제와 보정대신][hiep] · [건복제의 급서][kien]

후에 조정은 1884년 프랑스 측의 반대에도 함의제를 먼저 세웠다. 그가 1885년 자리를 떠난 것은 후에에서 프랑스군과 싸우다 패했기 때문이다. 실제 함의제는 게임이 끝나는 1936년 이후까지 살았다. 그래서 **독립 상태에서는 1885년에 황제를 바꾸지 않는다.** 사망이나 양위로 자리가 비면 그때 태어나 있는 황족이 잇는다. [1884년 옹립 과정][candidates] · [1885년 파천과 동경제 추대][seal] · [함의제의 생애][duy]

## 2. 프랑스가 개입한 경우에만 달라지는 네 장면

각 장면에서 **프랑스가 현재 직접 또는 최상위 지배국인지** 한 번 확인한다. 청의 조공국, 독립 대남·남월, 프랑스 조약항만 있는 국가는 1장의 흐름을 따른다. 후에 조정에 대한 프랑스의 역사적 영향력을 게임의 종속 관계로 단순화한 기준이다. [1883~1884년 보호 조약][treaty]

```mermaid
flowchart TD
    A["함의제"] ==>|"1885 후에 조정의 옹립"| B["동경제"]
    B ==>|"승하 · 역사상 1889"| C["성태제 · 육덕제의 아들"]
    C ==>|"1907 강제 퇴위"| D["유신제 · 성태제의 아들"]
    D ==>|"1916 거사 발각과 폐위"| E["계정제 · 동경제의 아들"]
    E -->|"통상 승계"| F["보대제"]
    A -.->|"개입 없음"| G["함의제 유임"]
    B -.->|"승하 때 개입 없음"| E
    C -.->|"개입 없음"| H["성태제 유임"]
    D -.->|"개입 없음"| I["유신제 유임"]
    style G fill:#DCF5E8,stroke:#277456,color:#134B38
    style H fill:#DCF5E8,stroke:#277456,color:#134B38
    style I fill:#DCF5E8,stroke:#277456,color:#134B38
```

| 시점과 현직 | 프랑스가 개입할 때 | 개입하지 않을 때 |
|---|---|---|
| [1885년 함의제][seal] | 파천과 동경제 옹립을 사건 하나로 처리한다. 함의제는 살아서 항전을 이어 간다 | 함의제 유임. 이미 동경제를 골랐다면 이 사건은 건너뛴다 |
| [동경제 승하][1889] | 역사상 세 살이던 장남 대신 육덕제의 아들 성태제를 세운다. 장남은 훗날 계정제가 될 수 있다 | 지명한 장남이 잇는다 |
| [1907년 성태제][thanh] | 퇴위하고 아들 유신제가 즉위한다 | 성태제 유임. 이후 사망·양위하면 아들 유신제가 잇는다 |
| [1916년 유신제][duy] | 거사가 발각되어 폐위되고 동경제의 아들 계정제가 즉위한다 | 유신제 유임. 이후 아들이 아직 없으면 아우 빈응오안부터 검토한다 |

**도중에 독립한 예**　1907년에 유신제가 즉위하고 1910년에 독립했다면 1916년에도 유신제가 재위한다. 반대로 1907년이 지나서 프랑스의 지배를 받게 되어도 이미 지나간 성태제의 퇴위를 소급하지 않는다.

## 3. 계보로 확인하는 후계자

실선은 친부와 자녀, 점선은 사덕제가 들인 양자다. [황실 종인부의 1942년 가계도][pedigree]와 [국립역사박물관의 양자 명단][adoption]을 바탕으로 사건에 나오는 사람만 남겼다.

```mermaid
flowchart TD
    A["명명제"] --> B["소치제"]
    B --> T["사덕제"]
    B --> Y["홍이"]
    B --> C["홍까이"]
    B --> H["협화제"]
    Y --> D["육덕제"]
    D --> S["성태제"]
    S --> U["유신제"]
    C --> K["동경제"]
    C --> P["건복제"]
    C --> N["함의제"]
    K --> R["계정제"]
    R --> V["보대제"]
    T -.-> D
    T -.-> K
    T -.-> P
    classDef sons fill:#E3EEFF,stroke:#3966AC,color:#183B6D
    class D,K,P sons
```

함의제는 동경제와 건복제의 친동생이다. 사덕제의 양자는 육덕제·동경제·건복제 세 명이다. 1889년에 밀려난 동경제의 장남과 1916년에 즉위한 계정제는 같은 인물이다. [동경제의 가족 관계][dong] · [함의제의 생가][ham] · [계정제의 신원][khai]

<details>
<summary>황제 12명의 이름과 실제 재위 시기</summary>

| 황제와 베트남어 명칭 | 인물명 · 생년 | 실제 재위 |
|---|---|---|
| [명명제 明命 · Minh Mạng][minh] | Đảm · 1791 | 1820~1841 |
| [소치제 紹治 · Thiệu Trị][thieu] | Miên Tông · 1807 | 1841~1847 |
| [사덕제 嗣德 · Tự Đức][adoption] | Hồng Nhậm · 1829 | 1847~1883 |
| [육덕제 育德 · Dục Đức][thanh] | Ưng Chân · 1852 | 1883년 7월 사흘 |
| [협화제 協和 · Hiệp Hòa][hiep] | Hồng Dật · 1847 | 1883년 7~11월 |
| [건복제 建福 · Kiến Phúc][kien] | Ưng Đăng · 1869 | 1883.12~1884.7 |
| [함의제 咸宜 · Hàm Nghi][ham] | Ưng Lịch · 1871 | 1884.8~1885.9 |
| [동경제 同慶 · Đồng Khánh][dong] | Ưng Kỷ · 1864 | 1885.9~1889.1 |
| [성태제 成泰 · Thành Thái][thanh] | Bửu Lân · 1879 | 1889~1907 |
| [유신제 維新 · Duy Tân][duy] | Vĩnh San · 1900 | 1907~1916 |
| [계정제 啟定 · Khải Định][khai] | Bửu Đảo · 1885 | 1916~1925 |
| [보대제 保大 · Bảo Đại][bao] | Vĩnh Thụy · 1913 | 1926~1945 |

</details>

<a id="princes"></a>

## 4. 실제로는 즉위하지 않은 황족이 대통을 이을 때

**가상인 것은 즉위다. 인물과 이름은 족보와 후손의 기록에서 가져온다.** 예를 들어 함의제가 독립을 지키고 1905년에 양위하면, 이 기획에서는 당시 열여섯 살 무렵인 아들 브우짝이 잇는다. 즉위창에는 **‘응우옌푹 브우짝의 즉위’**, 인물란에는 **‘황제 응우옌푹 브우짝’**이라고 쓴다. 창작 연호나 묘호를 붙이지 않는다.

### 독립을 지킨 두 집안

아래 실선은 부자 관계다. 연황색 칸은 실제로 즉위하지 않은 황족이다. 표에서 앞에 적힌 적격자를 자동으로 세운다. **추가 선택창은 없다.**

```mermaid
flowchart TD
    H["함의제 · Ưng Lịch"] --> B["브우짝 · Bửu Trắc<br/>1889년생"]
    H --> M["민득 · Minh Đức<br/>1910년생"]
    T["성태제 · Bửu Lân"] --> D["유신제 · Vĩnh San"]
    T --> N["빈응오안 · Vĩnh Ngoạn<br/>유신제의 아우"]
    D --> G["바오응옥 · Bảo Ngọc<br/>1933년생"]
    D --> V["바오방 · Bảo Vàng<br/>1934년생"]
    classDef prince fill:#FFF2D8,stroke:#996013,color:#583A0A
    class B,M,N,G,V prince
```

| 직전 황제 | 프랑스의 폐위가 없을 때 자동 계승 순서 |
|---|---|
| 함의제 | 아들 **브우짝** → 아들 **민득** → 형 동경제의 아들 브우다오(계정제) → 육덕제의 아들 브우런(성태제) |
| 성태제 | 아들 빈산(유신제) → 그 아우 **빈응오안** → 성태제의 아우 **브우리엠** |
| 유신제 | 아들 **바오응옥** → 아들 **바오방** → 아우 **빈응오안** → 숙부 **브우리엠** |

황족이 태어나면 다음 월간 판정에서 후계 순위를 갱신하고, 황제가 승하할 때 한 번 더 확인한다. 본편의 자발적 양위는 사건을 열 때 지명된 후계자가 받는다. 아직 태어나지 않았거나 사망한 사람, 폐위·퇴위·유배된 사람과 현직 황제는 건너뛴다. **1920년**에 유신제가 후사 없이 죽으면 생존한 아우 빈응오안을 먼저 보고, **1935년**에 승하한다면 장남 바오응옥이 우선이다. 두 살인 바오응옥에게는 본편의 평상시 양위를 할 수 없다. 황위를 넘긴 뒤 더 앞선 후보가 태어나도 새 황제를 끌어내리지 않는다.

### 실존 후보 명부

평소에는 이름만 쓰고, 즉위할 때는 황실의 성명 표기에 맞춰 **응우옌푹(Nguyễn Phúc)**을 붙인다. 다만 명명제와 소치제의 인물란에는 본편의 이름 표기인 응우옌 푸옥, 푹 담, 미엔 똥을 그대로 쓴다. 연도와 친족 관계는 사료를 따르고, 우선순위는 이 기획에서 정했다.

| 인물명 | 계보와 등장 시점 | 자동으로 검토하는 경우 |
|---|---|---|
| [Nguyễn Phúc Miên Định][miendinh] · 미엔딘 | 명명제의 셋째 아들, 소치제의 아우. 1810~1886 | 명명제 승하 전 소치제가 먼저 사망한 경우 |
| [Nguyễn Phúc Hồng Bảo][hongbao] · 홍바오 | 소치제의 장남. [1825~1854][hue171] | 1847년 차남 사덕제가 잇지 못한 경우. 즉위했다면 옥사 사건은 생략한다 |
| [Nguyễn Phúc Hồng Hưu][hue171] · 홍흐우 | 소치제의 아들, 사덕제의 아우. 1835~1885 | 1884년 건복제의 두 형제가 모두 부재하고 홍흐우가 작위를 잃기 전인 경우. [당시 후보로 거론된 기록][candidates] |
| [Nguyễn Phúc Bửu Liêm][hue173] · 브우리엠 | 육덕제의 열째 아들, 성태제의 아우. 1884~1940 | 성태제 계통에서 직계가 끊기거나 계정제·보대제에게 적격 후계자가 없는 경우 |
| [Nguyễn Phúc Bửu Tủng][registry] · 브우뚱 | 동경제의 차남. [1886~1900][hue173] | 독립국에서 동경제의 장남 브우다오가 없을 때. 1916년에 새로 생성할 수 없다 |
| [Nguyễn Phúc Bửu Trắc][trac] · 브우짝 | 함의제와 판티호아의 아들로 전하는 인물. 1889~1966 | 함의제가 후에에 남은 경우의 첫 후보. 후손 조사에 근거한 가상 지명 |
| [Nguyễn Phúc Minh Đức][minhduc] · 민득 | 함의제와 마르셀 랄로에의 아들. 1910~1990 | 함의제의 뒤를 브우짝이 잇지 못하면 검토한다. 브우짝이 즉위하면 그 아우로서 후계자 1순위다. 기록에 없는 Bửu를 덧붙이지 않는다 |
| [Nguyễn Phúc Vĩnh Ngoạn][thanhsons] · 빈응오안 | 성태제의 아들, 유신제의 아우. [1907년 퇴위 당시 명단][1907] 기준 | 1907년부터 형 대신, 또는 형에게 적격 아들이 없을 때 검토한다. 생몰일은 미확정 |
| [Nguyễn Phúc Bảo Ngọc][sons] · 바오응옥 | 유신제의 아들 Guy Georges Vinh-San. [1933년 1월 31일생][births] | 유신제의 장남. 서양 이름으로 별도 인물을 만들지 않는다 |
| [Nguyễn Phúc Bảo Vàng][sons] · 바오방 | 유신제의 아들 Yves Claude Vinh-San. [1934년 4월 8일생][births] | 형 바오응옥이 잇지 못할 때나 형이 즉위한 뒤에 지명한다. 1938년생 동생은 게임 기간 밖이다 |
| [Nguyễn Phúc Vĩnh Giao][liem] · 빈자오 | 브우리엠의 아들. 1913~1982 | 브우리엠이 황제가 되면 먼저 지명한다 |
| [Nguyễn Phúc Vĩnh Xương][liem] · 빈쓰엉 | 브우리엠의 아들. 1935~2023 | 1935년 출생 뒤에만 형 빈자오를 대신할 수 있다 |

**이름과 기록의 차이**

- 명명제 후손의 [항렬][naming]은 이 시기에 Miên → Hồng(Hường) → Ưng → Bửu → Vĩnh → Bảo로 내려간다. 항렬은 친족을 대조하는 데 쓴다. 같은 세대라는 이유로 이름을 새로 조합하지 않는다. [황실의 제계시][poem]
- [동경제 가계][dongsons]의 Bửu Tung은 Bửu Tủng, 육덕제 계통의 Bửu Kiêm·Bửu Khiêm은 Bửu Liêm, 일부 자료의 Bảo Vang은 [Bảo Vàng][family2]으로 통일한다. 인물마다 하나의 초상과 이력을 유지한다.
- **브우짝의 계보**는 1995년 편찬 족보에 빠져 있다. [하노이 연구기관이 전한 연구자 설명][trac2]과 [후에의 가족 제향 및 후손 취재][trac]를 근거로 국내 계통에 포함했다. 함의제가 아들을 알았거나 공식 후계자로 지명했다는 기록은 확인되지 않는다. 독립국에서 종인부가 그를 인정하는 설정이며 별도 사건은 띄우지 않는다.
- 민득은 알제리에서 맺은 혼인의 자녀이고, [유신제의 두 아들][duysons]은 레위니옹에서 태어났다. 유신제 자녀의 친자 관계를 레위니옹 법원이 인정한 해는 [1946년][births]이다. **황위가 그 집안에 이어지는 동안** 실제 출생일이 된 아들부터 후보로 삼는다. 본편의 혁명 중 양위로 생부가 망명해도 브우짝이 함의제를 이으면 민득을, 바오응옥이 유신제를 이으면 바오방을 후계자로 지명한다.

## 5. 구현 기준

- **러시아식 즉위 사건**　설치본 `common/scripted_effects/00_victoria_royal_successions.txt`와 `events/russia_events.txt`처럼 새 군주의 신원을 확인하고 다음 후계자를 준비한다. 명명제와 소치제는 시작 인물을 재사용한다. 아직 태어나지 않은 후계자는 출생 뒤에만 지정한다.
- **통상 승계**　사망·양위로 황위를 넘긴다. 게임의 기본 수명대로면 동경제가 1907년에도 재위해 성태제와 유신제의 사건이 모두 지나갈 수 있다. 러시아의 니콜라이 1세·알렉산드르 3세처럼 병사 확률을 적용한다. 명명제는 1841년 1월, 소치제는 1847년 11월, 동경제는 1889년 1월, 계정제는 1925년 11월부터 각각 2년간 매월 25%로 판정한다. 해당 황제가 재위하고 적격 황족이 후계자일 때만 적용한다. 동경제 승하 시의 프랑스 개입 여부는 실제 승하 시점에 결정한다.
- **궁중 정변**　해당 인물이 없으면 지나간 교체를 소급하지 않는다. 1883년에도 사덕제가 재위하면 그해 병환부터 이듬해 건복제 급서까지 짧은 사건으로 잇는다. 육덕제와 협화제 모두 실제 군주로 표시하고 중간에 결정을 요구하지 않는다. 건복제의 병환 때 두 형제 중 한 명을 후계자로 정한다.
- **예외 처리**　현직이 다르거나 후임자가 없으면 강제 폐위를 건너뛴다. 이미 죽은 후보는 되살리지 않는다. 예정된 역사 인물이 없으면 위 명부를 적용한다. 사료상 사망 시점을 지난 미생성 인물은 후보에 넣지 않는다. 새로 즉위한 황족의 후대도 같은 집안의 적격자부터 찾는다. 가령 브우짝은 민득, 바오응옥은 바오방, 미엔딘은 조카 홍바오와 사덕제 순으로 잇는다. 미성년자의 섭정에는 별도 조작을 추가하지 않는다.
- **생부의 조기 사망**　게임에서 생부가 자녀의 출생일보다 9개월을 넘겨 앞서 사망했다면 그 자녀와 그 계통의 후손은 새로 생성하지 않는다. 생부가 외국에서 사망해도 본국에 같은 제외 기록을 남긴다. 사망 뒤 9개월 이내에 태어난 유복자는 허용한다. 다만 황위가 다른 계통으로 넘어가면 함의제·유신제의 아들은 유복자라도 새로 후보에 넣지 않는다. 이 판정은 생부에게만 적용한다. 가령 건복제 형제의 생가는 [홍까이 가계](https://honguyen.info/vi/nhan-vat-ho-nguyen/hoang-toc-nha-nguyen/ngai-nguyen-phuc-hong-cai-chu-han-26.html)로 따진다. 1905년에 함의제가 양위하면 나중에 민득이 태어날 수 있지만, 그해 승하하면 1910년생 민득은 나오지 않는다.
- **후보 소진**　해당 계통의 후보가 모두 없으면 남은 실존 황족 중 가장 가까운 혈족을 고른다. 촌수가 같으면 연장자를 앞세운다. 가령 협화제와 5촌인 두 황족 중에는 1913년 1월생 빈자오가 그해 10월생 보대제보다 앞선다. 해당 가계와 무관한 무작위 생성 인물에게 황족의 이름을 씌우지 않는다. 실존 후보가 전부 소진된 경우에만 전용 계승을 마치고 본편으로 넘긴다.
- **대상과 종료**　대남에서 [남월을 형성](../common/country_formation/eafp_vietnam_formations.txt)해도 이어진다. 군주제가 끝나거나 다른 왕조가 들어서면 남은 사건을 닫는다. 보대제의 1926년 즉위와 1932년 친정은 한 사람의 재위로 센다. [보대제 약력][bao]

[reading]: https://visithue.vn/Cuoc-doi-bi-kich-cua-%E2%80%9Cong-vua-3-ngay%E2%80%9D-Duc-Duc.html/?pid=MTc2ODd8Y3NkbGRs0
[hiep]: https://baotanglichsu.vn/vi/Articles/3096/8971/nhung-cai-chet-tham-cua-vua-chua-viet-nam.html
[kien]: https://luutru.moha.gov.vn/chu-de-trien-lam.htm?exhibitionId=759ace2d-34a4-44e0-a53b-deeb9eb60c28&themeId=3e0cbac9-cec0-4bbb-826f-32d6673f0abb
[candidates]: https://thanhnien.vn/giai-mat-nhung-ton-nghi-trieu-nguyen-trieu-chinh-roi-ren-vua-ham-nghi-len-ngoi-185985535.htm
[seal]: https://archives.org.vn/gioi-thieu-tai-lieu-nghiep-vu/mot-chiec-an-hoang-gia-duoc-tim-thay-o-phap.htm
[duy]: https://baotanglichsu.vn/vi/Articles/3098/14161/nhung-vi-hoang-dje-con-nit-noi-danh-trong-su-viet-3.html
[treaty]: https://archives.org.vn/gioi-thieu-tai-lieu-nghiep-vu/tro-lai-cau-chuyen-chieu-can-vuong-va-nhung-van-de-%E2%80%9Cdang-ngo%E2%80%9D-ve-van-ban-hoc-ky-1.htm
[1889]: https://baotanglichsu.vn/VI/Articles/3098/15571/hoang-dje-thanh-thai-vi-vua-yeu-nuoc-cua-vuong-trieu-nguyen.html
[thanh]: https://baotanglichsu.vn/VI/Articles/3101/71576/nhung-kim-bao-djoi-vua-thanh-thai-1889-1907.html
[pedigree]: https://upload.wikimedia.org/wikipedia/commons/1/14/Constitution_de_la_Famille_Imp%C3%A9riale_d%27Annam_%281942%29.pdf#page=32
[adoption]: https://baotanglichsu.vn/vi/Articles/3101/71504/nhung-kim-bao-djoi-vua-tu-djuc-1848-1883.html
[dong]: https://baotanglichsu.vn/vi/Articles/3096/12064/su-nghiep-dang-do-cua-vi-vua-len-ngoi-nho-may-man.html
[ham]: https://baotanglichsu.vn/vi/Articles/2004/68393/bao-vat-djoi-vua-ham-nghi-luu-giu-tai-bao-tang-lich-su-quoc-gia.html
[khai]: https://luutru.gov.vn/lang-khai-dinh-%E2%80%93-qua-chau-ban-trieu-nguyen.htm
[minh]: https://baotanglichsu.vn/vi/Articles/3101/71338/nhung-kim-bao-djoi-vua-minh-menh-1820-1840.html
[thieu]: https://baotanglichsu.vn/VI/Articles/3101/71447/nhung-kim-bao-djoi-vua-thieu-tri-1841-1847.html
[bao]: https://baotanglichsu.vn/vi/Articles/3098/19511/bao-djai-vi-hoang-dje-cuoi-cung-trong-lich-su-phong-kien-viet-nam.html
[miendinh]: https://tuoitre.vn/plo/kham-pha-phu-tho-xuan-vuong-nghe-ke-ve-vi-hoang-tu-co-144-nguoi-con-109885233.htm
[hongbao]: https://baotanglichsu.vn/vi/Articles/3096/6676/an-xua-mat-ho-vi-phan-nghich.html
[hue171]: https://hueuni.edu.vn/portal/vi/data/bandtdhlocal/20200706_101456_NOIDUNGLA_TRANVANDUNG.pdf#page=171
[hue173]: https://hueuni.edu.vn/portal/vi/data/bandtdhlocal/20200706_101456_NOIDUNGLA_TRANVANDUNG.pdf#page=173
[dongsons]: https://nguyenphuc.nguyenphuoctoc.info/29dkhanh.htm
[trac]: https://cand.vn/Tu-lieu-van-hoa/vua-ham-nghi-nhung-bi-an-moi-he-lo-i778120/
[trac2]: https://vienktxh.hanoi.gov.vn/nghien-cuu-trao-doi/nhung-nam-thang-luu-day-cua-vua-ham-nghi-102906.html
[minhduc]: https://baotanglichsu.vn/VI/Articles/3098/14994/hoang-dje-ham-nghi-vi-vua-yeu-nuoc-cua-vuong-trieu-nguyen.html
[thanhsons]: https://nguyenphuc.nguyenphuoctoc.info/30tthai.htm
[1907]: https://www.persee.fr/doc/befeo_0336-1519_1977_num_64_1_4895
[sons]: https://danviet.vn/nhung-nam-cuoi-doi-bi-luu-day-cua-vua-duy-tan-chuyen-bay-gio-moi-ke-7777897775-d640361.html
[births]: https://vietnamnet.vn/gap-nhung-nguoi-con-vua-duy-tan-57835.html
[naming]: https://baotangphunu.com/ban-them-ve-cach-xac-dinh-de-he-nha-nguyen/
[duysons]: https://nguyenphuc.nguyenphuoctoc.info/31dtan.htm
[registry]: https://tonpha.nguyenphuoctoc.info/ChanhHe.aspx
[poem]: https://nguyenphuc.nguyenphuoctoc.info/11-baitho.htm
[family2]: https://www.vietnamplus.vn/trien-lam-cuu-hoang-duy-tan-cuoc-doi-va-hanh-trinh-post216109.vnp
[liem]: https://tapchisonghuong.com.vn/tin-tuc/p2/c15/n33916/Tim-lai-phu-Hoai-An-Vuong-o-pho-Gia-Hoi.html
