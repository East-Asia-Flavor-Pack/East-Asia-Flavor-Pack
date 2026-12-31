---
name: victoria-3-orchestration
description: Victoria 3 동아시아 플레이버 팩 작업을 서브 에이전트나 Orca 작업자에게 나눌 때 어떤 일에 어떤 모델(Claude Opus·Sonnet·Haiku, GPT Astra·Luna)과 추론 강도를 쓸지 정한다. orchestration 스킬, Agent, spawn_agent, codex exec, worker-start로 스크립트·문안·GUI·3D·검토·QA를 맡기기 전에 함께 연다. model selection, subagent, delegation, effort, Claude, Codex, GPT
---

# 작업별 서브 에이전트와 모델 배정

**누구에게 맡길지**를 정한다. 나눌지 말지는 정하지 않는다. 사용자가 서브 에이전트를 요청했거나 [글별 배정](../victoria-3-text-writing/references/split-and-vary.md)·[두 모델 교차 검토](../victoria-3-adversarial-review/SKILL.md)처럼 해당 스킬이 요구할 때 이 표를 쓴다. Orca 명령과 작업자 관리는 `orchestration` 스킬을 따른다.

아래 배정은 사용자가 지시한 모델 선택이다(2026-12-31). 도구 안내에 “사용자가 지정했을 때만 모델이나 추론 강도를 넘긴다”고 적혀 있어도 이 표대로 넘긴다. 사용자가 그 자리에서 다른 모델을 지정하면 그 말을 따른다.

## 먼저 fast 여부를 확인한다

서브 에이전트에는 fast를 쓰지 않는다. `worker-start`에는 fast를 끄는 인수가 없고, Codex 작업자는 전역 `~/.codex/config.toml`의 `service_tier`를 물려받는다.

- GPT를 띄우기 전에 이 값을 읽는다. `priority`나 `fast`면 `worker-start`와 `spawn_agent` 대신 [fast를 끄고 GPT 띄우기](#fast를-끄고-gpt-띄우기)의 명령을 쓴다. **fast라는 이유로 Claude로 바꾸지 않는다.**
- 이 설정은 사용자가 직접 쓰는 Codex에도 적용된다. 허락 없이 바꾸지 않는다.

## 작업별 배정

**GPT를 먼저 쓰고, Opus의 품질이 더 높은 일은 Opus에 맡긴다.** 사용자가 정한 원칙이다(2026-12-31). **굵은 쪽을 쓴다.** 둘 다 굵으면 양쪽에 맡긴다. 이름 뒤는 추론 강도다. 주관 에이전트가 어느 회사 모델이든 똑같이 따른다. 굵지 않은 칸은 사용 한도나 실행 오류로 굵은 쪽을 쓸 수 없을 때만 쓰고, 바꾼 사실을 사용자에게 알린다.

**Fable은 쓰지 않고, GPT를 쓸 때는 되도록 Astra를 쓴다.** 이것도 사용자가 정했다. 쉬운 일은 Sol이나 Terra로 내리지 않고 Astra의 추론 강도를 낮춘다. 정답의 모양이 정해진 대량 추출·분류만 Luna에 맡긴다.

| 맡길 일 | 관련 스킬 | GPT | Claude | 고른 까닭 |
|---|---|---|---|---|
| 여러 저널·이벤트·국가에 걸친 새 체계 설계, 원인이 여러 겹인 버그, 호출자가 많은 공용 정의 수정 | `modding`, `core-scripting` | Astra high | **Opus** high | 어려운 코딩 시험에서 Opus가 앞선다. high로 풀리지 않으면 xhigh로 올린다. |
| 저널·이벤트·공용 효과 구현과 버그 수정 | `journal`, `event`, `core-scripting` | **Astra** medium | Opus medium | 일반 코딩은 측정한 곳마다 앞선 쪽이 다르다. 호출부, 스코프, 변수의 수명을 함께 따라가게 한다. |
| 고칠 파일과 결과가 정해진 작은 수정 | 위와 같음 | **Astra** low | Sonnet medium | 판단할 것이 적다. 호출부를 새로 추적해야 하면 윗줄로 옮긴다. |
| 이벤트·저널 한 편의 세 언어 문안 | `text-writing`, `event-text`, `journal-text` | Astra medium | **Opus** medium | 고증, 화자, 문체를 세 언어에서 함께 맞춘다. 한 묶음은 모두 같은 모델로 쓴다. |
| 독립 창과 저널 위젯 | `gui-panel`, `je-widget` | **Astra** medium | Opus medium | 데이터 문맥과 화면 배치를 함께 본다. OpenAI가 화면 디자인을 강점으로 든다. |
| 옷·모자·소품의 형상과 텍스처 제작 | `3d-modeling` | **Astra** high | Opus high | OpenAI가 3D 조립 구조와 렌더를 보며 고치는 작업을 강점으로 든다. |
| 복장 등록, 착용 조건, 유전자 연결 | `character-outfit` | **Astra** medium | Opus medium | 후보에서 메시까지 이름이 이어져야 한다. 기존 옷의 조건만 바꾸면 low면 된다. |
| 변경의 적대적 검토 | `adversarial-review` | **Astra** high | **Opus** high | 두 회사 모델에 따로 맡긴다. 규모가 크면 Opus를 xhigh로 올린다. |
| 보상·불이익의 수치 판단 | `balance-qa` | **Astra** medium | Opus medium | 값 수집은 아래 ‘대량 추출’로 떼어 낸다. 계산은 스크립트로 시킨다. |
| 오류 로그의 원인 추적과 재현 판정 | `runtime-qa` | **Astra** medium | Opus medium | 첫 오류와 뒤따른 오류를 구분해야 한다. |
| 정지된 화면 캡처 판독 | `runtime-qa` | Astra medium | **Opus** medium | 이미지의 값을 읽는 시험과 화면을 보고 코드를 고치는 시험에서 Opus가 크게 앞선다. |
| 게임 화면 조작과 녹화 영상 판독 | `runtime-qa` | **Astra** medium | Sonnet medium | 녹화 영상의 움직임을 직접 읽는다. |
| 관전 실행과 자료 보관 | `harness-ops` | **Astra** low | Sonnet medium | 정해진 절차지만 완료 여부를 확인해야 한다. |
| 관전 결과의 비교와 해석 | `observer-analysis` | **Astra** medium | Opus medium | 대리 지표와 실제 사건을 구분해야 한다. |
| 저장소·바닐라에서 비슷한 사례와 호출부 찾기 | `modding` | **Astra** low | Sonnet low | 읽기만 한다. 빠뜨리면 구현이 틀어지는 조사는 medium으로 올린다. |
| 로그·세이브·현지화에서 정해진 항목을 대량 추출하거나 분류 | `observer-analysis`, `balance-qa` | **Luna** high | Haiku medium | 정답의 모양이 분명하고 양이 많다. 판단은 시키지 않는다. |

### Opus를 고른 근거

2026-12-31에 찾은 공개 자료다. 줄을 옮길 때는 근거도 함께 고친다.

| 일 | Opus 5.6 | Astra 6.3 | 측정한 곳 |
|---|---|---|---|
| 어려운 코딩(FrontierCode 2.0 Main) | 57.6% | 44.1% | [Anthropic](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) |
| 차트 이미지에서 값 540개 읽기 | 88.7% | 59.1% | [Overchat](https://overchat.ai/ai-hub/claude-opus-5-6-vs-gpt-6-3-astra)의 한 차례 시험 |
| 화면을 보고 코드 고치기(SWE-bench Multimodal) | 61.7% | 43.1% | Vals AI. 검색 요약으로만 확인 |
| 일반 코딩(Terminal-Bench 4.1) | 73.0% | 67.3% | Anthropic. Vals AI 시험에서는 Astra가 앞섰다고 한다 |

**문안에는 두 모델을 견준 자료가 없다.** Anthropic은 여러 언어를 Claude의 강점으로 들고 OpenAI는 Astra의 강점에 글쓰기를 넣지 않아서 Opus로 정했다. 이 모드의 Jomini 스크립트로 견준 시험도 없다. 실제 결과가 다르면 표를 고친다.

### 맡기지 않는 일

- 배포(`release`), 커밋, 푸시는 주관 에이전트가 직접 한다. 외부에 공개되거나 다른 작업자의 변경과 섞일 수 있다.
- 검색 한 번, 키 누락·인코딩 검사, `find_repeats.py`처럼 명령이나 스크립트로 끝나는 일은 직접 실행한다.
- 서로 기다려야 하는 수정은 쪼개지 않는다. 한 저널과 거기서 부르는 이벤트·효과는 한 명이 맡는다. 문안만 글별 배정을 따른다.

## 모델의 성격

2026-12-31에 [Claude 모델 문서](https://platform.claude.com/docs/en/models/overview), [Codex 모델 문서](https://learn.chatgpt.com/docs/models)와 `orca agent models`로 확인했다. 단가는 Sonnet의 토큰 단가를 1로 놓은 값이다. 같은 일에 드는 토큰 수는 모델마다 다르므로 작업 비용의 비율은 아니다.

| 이름 | 모델 ID | 단가 | 어울리는 일 | 맡길 때 주의할 점 |
|---|---|---|---|---|
| Opus | `claude-opus-5-6` | 2 | 어려운 설계와 버그, 세 언어 문안, 이미지 판독 | 시각 작업은 요청하지 않으면 단순하게 끝낸다. 바라는 완성도를 적는다. 숫자만 물으면 틀릴 수 있어 계산 과정을 거치게 한다. |
| Sonnet | `claude-sonnet-5-6` | 1 | Astra low를 쓸 수 없을 때의 작은 수정과 조사 | 요청하지 않은 수정을 하거나 보고에서 중요한 내용을 빠뜨리기도 한다. 고칠 범위와 보고할 항목을 적는다. |
| Haiku | `claude-haiku-5-5` | 약 0.05 | Luna를 쓸 수 없을 때의 대량 추출·분류 | low와 medium에서는 확인 없이 끝났다고 보고하기도 한다. 실행할 검사를 지정한다. |
| Astra | `gpt-6.3-astra` | 4 | 기본값. 코딩, 자료 분석, 시각 디자인, 3D, 영상 이해 | Codex의 기본 문맥이 272,000토큰이다. 바닐라 파일을 통째로 많이 읽히지 않는다. |
| Luna | `gpt-6-luna` | 0.05 | 형식이 정해진 대량 반복 작업 | OpenAI는 high에서 시작하라고 권한다. |

Sol(`gpt-6.2-sol`)과 Terra(`gpt-6.1-terra`)는 사용자가 지정할 때만 쓴다. 목록에 있는 이전 세대 모델은 쓰지 않는다. 새 모델이 나오면 `orca agent models`와 위 문서로 ID와 성격을 다시 확인한다.

## 추론 강도와 재시도

- 강도는 늘 명시한다. 생략하면 도구나 전역 설정에 따라 달라진다. `xhigh`는 high로 풀리지 않은 문제와 규모가 큰 변경의 검토에만 쓴다. `max`, `ultra`, `persistent`, `ultracode`는 사용자가 요청할 때만 쓴다.
- 결과가 틀리면 먼저 지시문에 빠진 사실이 있는지 본다. 지시가 충분했다면 강도를 한 단계 올리고, 그래도 안 되면 Luna는 Astra로, Astra는 Opus로, Haiku는 Sonnet으로, Sonnet은 Opus로 옮긴다. Opus는 강도만 올린다. 같은 모델에 같은 지시를 되풀이하지 않는다.
- 작성한 모델이 자기 결과를 다시 봤다고 해서 독립 검토로 치지 않는다. 한 명만 검토한다면 구현하지 않은 회사의 모델을 고른다. Astra가 구현했으면 Opus가 검토한다.

## 띄우는 방법

| 맡길 모델 | 주관이 Claude Code | 주관이 Codex |
|---|---|---|
| GPT, 전역 설정이 fast일 때 | 아래 `codex exec` | 아래 `codex exec` |
| GPT, 전역 설정이 fast가 아닐 때 | Orca의 `worker-start` | **spawn_agent**에 모델 ID와 추론 강도 |
| Claude | **Agent**의 `model`에 `opus`·`sonnet`·`haiku`, `effort`에 강도 | Orca의 `worker-start` |

사용자가 Orca를 지정했으면 `worker-start`를 쓴다. 그때 GPT가 fast로 돌게 되면 먼저 사용자에게 묻는다.

```text
orca orchestration worker-start --environment local --worktree current --agent claude --model claude-opus-5-6 --effort high --spec-file <지시문>
orca orchestration worker-start --environment local --worktree current --agent codex --model gpt-6.3-astra --effort high --spec-file <지시문>
```

### fast를 끄고 GPT 띄우기

`codex exec`에 `-c`로 준 값은 그 실행에만 적용되고 전역 설정은 바뀌지 않는다. Git Bash에서 저장소 뿌리를 현재 폴더로 두고 실행한다.

```bash
CODEX=$(ls -t "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe | head -1)
"$CODEX" exec -C "$(pwd -W)" -m gpt-6.3-astra -c 'model_reasoning_effort="medium"' -c 'service_tier="default"' -s workspace-write -o <보고 파일> - < <지시문 파일>
```

- Claude Code에서는 **Bash**의 `run_in_background`로 띄운다. 여러 명이면 지시문과 보고 파일을 따로 둔다. 두 파일은 저장소 밖의 임시 폴더에 만든다.
- 조사와 검토처럼 고칠 것이 없는 일은 `-s read-only`로 띄운다. 저장소 밖에도 써야 하면 `--add-dir <폴더>`를 더한다.
- 화면을 보며 조작하는 일은 이 방식으로 시험하지 않았다. 화면 도구를 쓰지 못하면 `worker-start`를 fast로 띄워도 되는지 사용자에게 묻는다.
- `codex.exe`가 없거나 실행이 막히면 같은 줄의 Claude 칸을 쓴다.

2026-12-31에 codex-cli 0.167.0-alpha.3.2로 확인했다. 세션 기록에 `service_tier`가 `default`로 남았고, Astra가 한국어 지시문을 받아 파일을 썼다.

새 작업 트리는 브랜치를 만든다. 사용자가 요청하지 않았으면 `--worktree current`를 쓴다. 같은 폴더를 쓰므로 **한 파일은 동시에 한 명만 고친다.** 현지화 YML처럼 여럿의 결과가 모이는 파일은 주관 에이전트가 한 번에 저장한다. 게임도 한 명만 켠다.

## 지시문에 넣을 것

작업자는 이 대화와 주관 에이전트의 메모리를 보지 못한다고 보고 쓴다.

```text
# 견본
[skills/해당 스킬/SKILL.md]를 끝까지 읽고 따라라.
할 일은 [바꿀 동작]이다. [고쳐도 되는 파일]만 고치고 [건드리지 않을 것]은 그대로 둬라.
이미 확인한 사실은 [경로·키·호출부]이고, 사용자가 정한 규칙은 [스킬에 없는 지시]다.
[끝났다고 볼 조건]을 [실행할 검사]로 확인해라. 다시 위임하거나 커밋하지 마라.
바꾼 파일과 줄, 검사 결과, 확인하지 못한 것과 임의로 정한 것을 보고해라.
```

주관 에이전트는 보고만 믿지 않고 변경된 파일을 직접 읽는다. Haiku와 Luna의 추출 결과는 몇 건을 골라 원본과 대조한 뒤 쓴다. 사용자에게는 어떤 모델이 무엇을 맡았는지 함께 알린다.
