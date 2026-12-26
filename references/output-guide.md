# 출력 가이드 (HTML + PDF)

SKILL.md STEP 6(완성도 체크 & 출력)에서 참고한다. 출력은 기본적으로 **HTML + PDF** 두 가지.

## 저장 위치 & 파일명

- 현재 작업 디렉토리(또는 사용자가 지정한 폴더)에 저장한다.
- 파일명: `<프로젝트명>_case-study.html` / `<프로젝트명>_case-study.pdf` (프로젝트명은 공백 대신 하이픈, 한글 가능).

## 1. HTML 작성

구성에 맞는 템플릿을 고른다: 채용용 압축형은 `references/html-template-hiring.html`, 6단계형은 `references/html-template.html`. 복사한 뒤 `{{...}}` 자리표시자를 채운다. 필요한 컴포넌트와 인라인 CSS가 이미 들어간 자체 완결형 단일 파일이다.

- **한글 폰트**: 템플릿은 Noto Sans KR 웹폰트를 우선 쓰고, 오프라인/로컬 폰트 부재 시 시스템 CJK 폰트로 폴백하도록 `font-family` 스택이 짜여 있다. **이 폰트 설정을 지우지 말 것** — 지우면 한글 폰트 없는 환경에서 PDF 글자가 깨진다.
- **이미지**: 채용용이면 제품 화면 1~2장을 사용자에게 먼저 요청한다. 화면이 없으면 제품이 실재하는지 알기 어렵다. 없으면 빈 자리를 남기지 말고 `<figure>`를 뺀다. 사용자가 스크린샷을 주면 `<figure><img>`로 넣되, PDF에 안전하게 포함되도록 가능하면 base64 data URI로 인라인한다.
- **인쇄 여백·쪽 나눔**: 인쇄 시에는 `@page` 여백(16mm)만 쓰고 본문 padding은 0이다(화면용 padding이 겹치면 여백이 이중이 된다). `<section>` 전체에는 `break-inside: avoid`를 걸지 않는다 — 큰 섹션이 통째로 다음 쪽으로 밀려 큰 공백이 생긴다. 표·카드·플로우·목록 항목에만 건다. 인쇄 글자 크기는 12px이다(14px에서는 같은 원문이 약 1쪽 더 길어졌다). (6단계형) 사이드바는 화면에서는 스크롤을 따라가는 목차(현재 챕터 강조, 소제목 목록 자동 생성)이고, 인쇄에서는 모든 쪽 왼쪽에 반복되는 챕터 레일이 된다 — 그만큼 본문 폭이 줄어드니 쪽수를 꼭 확인한다. 제목과 바로 뒤 문단은 같은 쪽에 두고, 쪽 번호는 `@page` 여백 박스로 넣는다(Edge에서 확인). 사이드바 각 챕터의 한 줄 핵심(`.kp`)과 챕터별 핵심 3줄 박스(`.tldr`)는 본문 요지만 쓴다(박스는 쪽수를 약 0.5쪽 늘린다). 디자인 요소는 템플릿 주석에 설명돼 있다.

## 2. PDF 변환

대상 OS는 **Windows, macOS, Linux(WSL 포함)**다. Chrome·Edge·Chromium은 같은 엔진이라 헤드리스 자동 변환이 되고, Safari는 CLI 헤드리스 변환을 지원하지 않으므로 수동 저장 폴백으로만 쓴다.

**자동 변환 명령 형식** (Chrome·Edge·Chromium 공통):

```
"<실행파일>" --headless --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 --user-data-dir="<임시 프로필 폴더>" --print-to-pdf="출력.pdf" "file:///절대경로/문서.html"
```

- A4·배경색 포함해 렌더된다.
- `--virtual-time-budget=10000`은 웹폰트(Noto Sans KR) 로딩을 기다리게 하는 옵션이지만 항상 보장되지는 않는다. 한글이 깨지지 않게 하는 것은 템플릿의 한글 폴백 글꼴이다.
- **`--no-sandbox`는 붙이지 않는다** — 불필요하고 보안상 권장되지 않는다. Linux 컨테이너나 root 실행에서 sandbox 오류가 날 때만 예외로 붙인다.
- **HTML 경로는 절대경로 `file://` URL로 준다.** Windows에서는 역슬래시를 `/`로 바꾼다: `file:///C:/Users/me/문서.html`. 공백이 있으면 URL 전체를 따옴표로 감싼다.
- **`--user-data-dir`로 임시 프로필 폴더를 지정한다.** 같은 브라우저가 이미 켜져 있을 때 프로필 지정 없는 헤드리스 호출이 **오류 없이 끝나고 PDF가 안 생기는** 일이 있었다(Windows·Edge에서 확인, macOS는 미확인이지만 같은 이유로 권장). 프로필 폴더는 작업 폴더가 아닌 임시 위치에 둔다.
- **Windows에서는 PowerShell `Start-Process -Wait`로 실행한다.** Git Bash에서 `msedge.exe`를 직접 부르면 위 증상이 재현된 적이 있다.

  ```powershell
  $pdfArgs = @("--headless","--disable-gpu","--no-pdf-header-footer","--virtual-time-budget=10000",
               "--user-data-dir=$env:TEMP\pm-case-pdf-profile","--print-to-pdf=$out","file:///C:/경로/문서.html")
  Start-Process -FilePath $edge -ArgumentList $pdfArgs -Wait -NoNewWindow
  ```

**Windows** — 아래에서 존재하는 첫 실행 파일로 자동 변환:
1. Chrome: `C:\Program Files\Google\Chrome\Application\chrome.exe` (없으면 `C:\Program Files (x86)\Google\Chrome\Application\chrome.exe`)
2. Edge: `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` (없으면 `C:\Program Files\Microsoft\Edge\Application\msedge.exe`) — Edge는 윈도우에 기본 설치돼 있어 Chrome이 없어도 대부분 성공한다.

**macOS** — Chrome이 있으면 자동 변환, 없으면 Safari 수동 폴백:
1. Chrome: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` 로 자동 변환
2. Chrome이 없으면 HTML을 Safari로 열어(`open -a Safari 문서.html`) 사용자에게 **`Cmd+P → PDF로 저장`**(또는 파일 → PDF로 내보내기)을 안내한다. Safari는 맥에 항상 있다.

**Linux / WSL** — 아래에서 먼저 찾은 실행 파일로 자동 변환:

```bash
command -v google-chrome || command -v google-chrome-stable || command -v chromium || command -v chromium-browser
```

- 한글 글꼴이 없는 환경이면 네트워크가 막혔을 때 글자가 네모로 나올 수 있다. 변환 뒤 PDF를 열어 한글을 확인한다.
- WSL에서 Windows의 Chrome을 부르면 HTML 경로도 Windows 형식(`file:///C:/...`)으로 준다.

**모두 안 되면**: HTML만 전달하고 브라우저에서 `Ctrl/Cmd+P → PDF로 저장`을 안내한다. 인쇄 설정에서 "배경 그래픽"을 켜야 표 강조색이 나온다.

### 변환 후 확인 (반드시)

1. **파일이 실제로 생겼는지** 경로와 크기로 확인한다. 오류 메시지가 없어도 파일이 없으면 실패다 → 프로필 지정·PowerShell 방식으로 다시 시도하고, 그래도 안 되면 HTML만 전달한다.
2. **쪽수를 확인한다.** Edge가 만든 PDF는 `/Count N` 항목 중 **마지막 값이 총 쪽수**다(이번 점검에서 Edge로 확인). Python이 없으면 PDF를 열어 직접 센다.

   ```
   python -c "import re;print(re.findall(rb'/Count (\d+)',open('문서.pdf','rb').read()))"
   ```
3. HTML에 이중 중괄호 자리표시자가 남지 않았는지 확인한다(`grep -c '{{' 문서.html`이 0이어야 한다).
4. 쪽수가 목표(압축형 2~3쪽, 6단계형 3~5쪽)를 넘으면 `quality-principles.md`의 "분량 기준"으로 줄여 다시 만든다. 쪽 사이에 큰 공백이 보이면 템플릿의 `break-inside`·여백 설정을 의심한다.

## 3. 전달

두 파일 모두 사용자에게 전달한다 — HTML은 화면 확인·수정용, PDF는 제출·공유용. 사용자가 마크다운이나 다른 형식을 원하면 그에 따른다.
