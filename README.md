# ai-pm-case-study

**AI가 성과와 판단 이유를 지어내지 않게 하면서, 프로젝트를 PM 케이스 스터디로 정리하는 Claude Code 스킬**

프로젝트 메모나 GitHub 저장소를 주면 빠진 정보를 찾아 묻고, 확인된 내용만으로 HTML과 PDF 문서를 만든다.

![왼쪽은 개선 전 6쪽 문서의 4쪽, 오른쪽은 개선 후 2쪽 문서의 1쪽](docs/before-after.png)

*같은 프로젝트로 만든 문서. 왼쪽은 개선 전(6쪽 중 4쪽), 오른쪽은 개선 후(2쪽 중 1쪽). [PDF 보기](examples/istqb-cbt/case-study.pdf) · [문장별 근거](examples/istqb-cbt/evidence.md)*

## 풀려는 문제

AI에게 포트폴리오를 맡기면 글은 매끄럽지만, 본인이 하지 않은 말이 섞인다. 숫자는 눈에 띄기라도 하지만 "왜 그렇게 결정했는지"는 그럴듯해서 놓치기 쉽고, 면접에서 바로 질문받는다.

## 핵심 결정

**1. 모르는 것은 채우지 않고 묻는다.** 먼저 빠진 정보를 찾고 단계별로 나눠 묻는다. 초안에서는 `[가정]`과 `[추가 입력 필요]`로 표시하고, 끝내 확인하지 못한 내용은 최종본에서 뺀다.

**2. 채용용 문서는 6단계 틀을 버렸다.** 처음에는 모든 프로젝트를 기획부터 성장까지 6단계로 썼다. 실제 프로젝트에 적용하니 6쪽 문서에 "정리하지 못했다", "미정" 같은 빈칸 문장이 13번, "해당 없음"이 6번 나왔다. 그래서 채용용은 핵심 결정 2~3개를 중심으로 2~3쪽에 쓰고, 6단계는 데모데이와 개인 프로젝트 회고용으로 남겼다.

**3. 양식의 빈칸은 줄째 뺀다.** 결정마다 상황·대안·이유·대가 네 칸을 두자 AI가 빈칸을 지어내 채웠다. 칸을 선택 사항으로 바꾸고, 사용자가 말하지 않은 이유는 쓰지 않게 했다.

2번과 3번은 Claude Code로 스킬을 검토하고 평가하는 과정에서 나온 제안을 채택한 것이다.

## 결과

가상 프로젝트 5개로 문서를 두 번씩 만들고, 조건을 모르는 AI가 **사용자가 말하지 않은 이유·교훈·사실을 실제처럼 쓴 문장**을 셌다.

| | 스킬 없음 | 개선 전 | 개선 후 |
|---|---:|---:|---:|
| 문서당 지어낸 문장 | 4.2개 | 6.9개 | **0.2개** |
| 1,000자당 | 2.1개 | 2.0개 | **0.1개** |
| 평균 분량 | 2,028자 | 3,342자 | 1,601자 |

규칙을 고칠 때 쓰지 않은 입력 2개에서는 하나도 나오지 않았다. 개선 전 스킬은 문서가 길어 지어낸 문장도 많았고, 분량을 감안하면 스킬이 없을 때와 비슷했다. 가상 입력과 AI 채점으로 잰 값이며 채용 담당자의 평가는 받지 않았다. 방법과 원문은 [evals](evals/README.md)에 있다.

## 문서 구성

| 용도 | 구성 | 분량 |
|---|---|---|
| 채용 포트폴리오(기본) | 문제 → 핵심 결정 2~3개 → 결과 → 배운 점 | A4 2~3쪽 |
| 데모데이·개인 프로젝트 회고 | 기획 → UX → QA → 런칭 → 성장 → 회고 | A4 3~5쪽 |

팀 스프린트 회고나 장애 포스트모템에는 맞지 않는다.

## 구조

```
SKILL.md                          워크플로우 본체 (Claude가 읽는 진입점)
references/
├── intake-guide.md               접수·유형 판별·해당 없음 처리·저장소 입력·위임 모드
├── stage-templates.md            질문 목록 & 문서 섹션 템플릿 (6단계형·채용용)
├── quality-principles.md         실무 품질 원칙 + 깊이 기준
├── checklist.md                  최종 산출물 점검 리스트
├── html-template-hiring.html     채용용 압축형 HTML 템플릿
├── html-template.html            6단계형 HTML 템플릿
├── example-case-study.md         실무급 예시 (톤·깊이 기준점)
└── output-guide.md               HTML/PDF 출력 절차 (OS별 변환·파일명 규칙)
integrations/
├── codex-AGENTS.md               Codex 연동용 포인터 예시
└── gemini-GEMINI.md              Gemini 연동용 포인터 예시
examples/istqb-cbt/               실제 프로젝트로 만든 채용용 예시와 근거 대조표
evals/                            비교 평가 입력·결과, 문서·구조 점검 스크립트
test-run/                         개선 전 산출물 (초안 → v2 → final)
```

## 설치 (Claude Code)

이 저장소를 개인 스킬 폴더로 복사한다:

```bash
git clone https://github.com/WindowHyun/pm-case-study.skill /tmp/pm-case-study.skill
mkdir -p ~/.claude/skills/ai-pm-case-study
cp -r /tmp/pm-case-study.skill/SKILL.md /tmp/pm-case-study.skill/references ~/.claude/skills/ai-pm-case-study/
```

폴더 이름은 `ai-pm-case-study`로 둔다. `integrations/`의 파일이 이 경로를 읽는다.

특정 프로젝트에만 쓰려면 `~/.claude/skills/` 대신 해당 프로젝트의 `.claude/skills/`에 둔다.

## 사용

Claude Code에서 아래 같은 표현이면 자동 발동한다:

> "이 프로젝트 케이스 스터디로 정리해줘" · "PM 포트폴리오 만들어줘" · "프로젝트를 포트폴리오 문서로 정리해줘"

## 다른 도구(Codex / Gemini)에서 쓰기

이 스킬 포맷은 Claude 전용이지만, 방법론 파일 자체는 도구 무관하게 재사용 가능하다. `integrations/`의 포인터 파일을 각 도구 규격 위치에 두면 같은 방법론을 공유한다:

- Codex: `integrations/codex-AGENTS.md` → `~/.codex/AGENTS.md` (또는 프로젝트 루트 `AGENTS.md`)
- Gemini: `integrations/gemini-GEMINI.md` → `~/.gemini/GEMINI.md`

두 파일은 `~/.claude/skills/ai-pm-case-study/`의 절대경로를 참조하므로, 스킬이 그 위치에 설치돼 있어야 한다.

## 수정·재배포 (동기화)

**이 저장소가 원본(source of truth)이다.** 설치본(`~/.claude/skills/ai-pm-case-study/`)은 복사본이므로, 스킬을 고칠 때는 어느 한쪽만 고치고 끝내지 말 것.

`cp -r`은 이름이 바뀌거나 삭제된 파일을 지우지 않으므로, 설치본의 `references/`를 비우고 복사한다.

- 저장소에서 수정했을 때 → 설치본으로 반영:
  ```bash
  rm -rf ~/.claude/skills/ai-pm-case-study/references
  cp -r SKILL.md references ~/.claude/skills/ai-pm-case-study/
  ```
- 설치본에서 먼저 수정(사용 중 개선)했을 때 → 저장소로 역반영 후 커밋:
  ```bash
  cp -r ~/.claude/skills/ai-pm-case-study/SKILL.md ~/.claude/skills/ai-pm-case-study/references .
  git add -A && git commit
  ```
- 6단계 구조 자체를 바꿀 때는 `references/stage-templates.md`가 단일 원본 — SKILL.md의 "유지보수 규칙"에 함께 갱신할 파일 목록이 있다.

## PDF 출력 참고

- 대상 OS: **Windows / macOS / Linux(WSL)**
- Windows: Chrome → 없으면 Edge(기본 설치)로 자동 변환. PowerShell `Start-Process -Wait` + 임시 `--user-data-dir`로 실행한다 (브라우저가 켜져 있으면 프로필 지정 없는 호출이 조용히 실패할 수 있음)
- macOS: Chrome으로 자동 변환, 없으면 Safari로 열어 `Cmd+P → PDF로 저장`
- Linux/WSL: `google-chrome` 또는 `chromium`을 찾아 자동 변환
- 어느 쪽도 안 되면 HTML만 전달 + 브라우저 `Ctrl/Cmd+P → PDF로 저장` 안내

## 라이선스

스킬 파일은 [MIT](LICENSE)로 배포한다. `examples/`와 `test-run/`에 나오는 ISTQB·CSTS 명칭의 권리는 각 권리자에게 있다.
