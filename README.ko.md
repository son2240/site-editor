<h1 align="center">사이트 편집기</h1>

<p align="center">
  <b>웹사이트를 클릭해서 고치고, 바뀐 내용을 눈으로 확인한 뒤, 안전하게 공개</b><br>
  HTML을 몰라도 이미 있는 사이트를 고칠 수 있게 만든, 내 PC에서 돌아가는 편집기
</p>

<p align="center">
  <a href="https://github.com/son2240/site-editor/actions/workflows/test.yml"><img alt="tests" src="https://github.com/son2240/site-editor/actions/workflows/test.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="dependencies: standard library only" src="https://img.shields.io/badge/dependencies-stdlib%20only-2ea44f">
  <img alt="Windows, macOS, Linux" src="https://img.shields.io/badge/runs%20on-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-555">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-blue"></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>한국어</b></p>

![예시 카페 사이트를 고치는 화면: 고른 제목 둘레에 크기 손잡이, 그 위에 작은 막대, 왼쪽에 그 제목의 설정](docs/img/ko-design.jpg)

## 기능

- **클릭해서 고치기.** 페이지에서 바꿀 곳을 클릭하고, 손잡이를 끌어 크기 조절(절반·전체 같은 자리에 자석처럼 붙음). 상자를 끌어 순서 변경. 글자는 두 번 클릭해 그 자리에서 고치고, 떠 있는 막대로 글꼴·크기·굵기·색·줄 맞춤 변경.
- **내 파일은 그대로.** 꾸민 내용은 CSS 규칙으로 `site-editor.css` 한 파일에만 저장하고, 원래 디자인 파일은 건드리지 않음. 글자·순서를 바꾸면 HTML에서 그 부분만 바뀌고, 주석·들여쓰기·줄바꿈 방식은 유지.
- **작업을 잃지 않게.** 자동 저장, 저장한 뒤에도 되는 되돌리기·다시 하기, 파일마다 남는 이전 버전.
- **어디서든 시작.** 예시 사이트, 빈 페이지, 내 PC의 폴더, 올린 폴더나 zip, 인터넷 주소로 복사해 온 사이트.
- **안전하게 공개.** 올릴 수 있는 곳은 GitHub Pages, SFTP·FTP/FTPS 서버, 폴더. 올리기 전에 항상 바뀐 파일 목록과 바뀐 내용을 보여 주고 비밀값 검사. 확인란에 직접 체크해야 올라감. 백업, 올린 뒤 확인, 한 번에 되돌리기 포함.
- **쉬운 말, 두 언어.** 화면은 한국어 또는 영어. "공개하기", "바뀐 내용 보기", "이것만 / 비슷한 것 모두" 같은 쉬운 말 사용. 크기는 CSS 단위 대신 "보통 글자의 몇 배"로 표시.

## 화면

**그 자리에서 고치기.** 글자 일부만 골라 따로 꾸미기 가능. 그 밖의 설정은 왼쪽 칸에서 정확한 값으로 조절.

![소개 글을 그 자리에서 고치는 화면: 고른 글자 몇 개와 그 위에 뜬 글자 막대](docs/img/ko-text.jpg)

**모든 프로젝트를 한눈에.** 사이트마다 실제 모습을 찍어 카드로 표시. 프로젝트는 곧 폴더. PC에 있는 폴더를 그 자리에서 열거나, 편집기 보관함에 사본을 둘 수 있음.

![처음 화면: 새로 만들기·인터넷 주소로 가져오기·열기 버튼과, 미리보기가 있는 최근 프로젝트 세 개](docs/img/ko-home.jpg)

## 설치와 시작

필요한 것은 **Python 3.10 이상**뿐. 편집기는 표준 라이브러리만 사용.

있으면 좋은 것:

- **git**: GitHub Pages로 공개할 때
- **OpenSSH 클라이언트**: SFTP로 올릴 때. Windows 10 이상·macOS·대부분의 Linux에는 이미 들어 있음.
- **Edge 또는 Chrome**: 프로젝트 미리보기를 볼 때, 자바스크립트가 내용을 그리는 사이트를 가져올 때
- [`keyring`](https://pypi.org/project/keyring/): 서버 비밀번호를 운영체제의 자격 증명 저장소에 둘 때

```bash
git clone https://github.com/son2240/site-editor.git
cd site-editor
```

| | |
|---|---|
| **Windows** | **`install.cmd`를 한 번 더블클릭.** 바탕화면과 시작 메뉴에 바로가기를 만들고 편집기 실행.<br>그다음부터는 바로가기 한 번이면 실행. 이미 열려 있으면 그 창을 맨 앞에 표시. 검은 명령 창은 뜨지 않음.<br>바로가기 없이 열 때는 `py launcher.py`. |
| **macOS** | `python3 launcher.py` 실행. Edge나 Chrome의 앱 창으로 열림(없으면 기본 브라우저). |
| **Linux** | macOS와 같은 방법: `python3 launcher.py` |

화면 언어는 오른쪽 위 **English / 한국어** 버튼으로 전환

사이트 폴더 하나를 바로 열 때: `python3 editor.py --site 사이트/폴더/경로`

- 그 폴더가 처음 화면에 추가되고 편집기에서 열림
- Windows에서는 폴더를 `start.cmd` 위에 끌어다 놓아도 같은 결과
- `--no-browser`를 붙이면 실행할 때마다 바뀌는 열쇠가 든 주소만 출력: `http://127.0.0.1:8770/p/1a2b3c4d5e/?t=…`

**처음 5분:** 처음 화면에서 **새로 만들기 → 예시 사이트**를 고른 뒤

1. 큰 제목을 클릭하고, 오른쪽 손잡이를 끌어 폭 줄이기
2. 제목을 두 번 클릭해 글자를 고치고, 한 단어를 골라 **A+** 누르기
3. 메뉴 카드 하나를 다른 카드 앞으로 끌어 옮기기
4. **↶** 버튼으로 되돌리고, **바뀐 내용 보기**로 코드가 어떻게 바뀌는지 확인하기
5. **공개하기…** 버튼을 누르고 공개할 곳 추가하기(예: GitHub Pages 저장소, SFTP 서버)

## 공개가 안전한 이유

![공개하기 화면: 올릴 곳, 바뀐 파일 두 개, 색으로 구분한 바뀐 내용, 메모, "위 내용을 인터넷에 올려도 됩니다" 확인란](docs/img/ko-publish.jpg)

직접 보고 확인하기 전에는 인터넷에 아무것도 올라가지 않음. 어느 단계든 되돌리기 가능.

1. **확인.** 바뀌는 파일을 모두 보여 주고, 지금 인터넷에 있는 것과 무엇이 다른지 표시. GitHub Pages는 올라가 있는 브랜치와, SFTP·FTP·폴더는 편집기가 지난번에 올린 파일 기록과 비교.
2. **비밀값 검사.** 비밀번호나 열쇠처럼 보이는 내용(API 토큰, 개인 키, `.env`, 인증 정보 파일)이 있으면 공개 차단. 그 값은 화면에도 표시하지 않음.
3. **눈으로 본 내용에만 유효한 확인.** "위 내용을 인터넷에 올려도 됩니다" 확인란은 방금 본 그 변경에만 해당. 확인한 뒤에 파일이 하나라도 바뀌면 올리지 않고 다시 확인을 요청.
4. **먼저 백업.** SFTP·FTP 서버나 폴더에서 덮어쓰거나 지울 파일은 올리기 전에 내려받아 내 PC에 보관. GitHub Pages는 git에 기록이 남음.
5. **올리기.** git은 커밋한 뒤 push. SFTP는 이 PC의 OpenSSH로 전송. FTPS는 로그인뿐 아니라 파일 전송까지 암호화.
6. **올린 뒤 확인.** 올린 파일을 사이트 주소에서 다시 받아 한 바이트씩 비교. GitHub Pages는 GitHub CLI(`gh`)에 로그인돼 있으면 Pages 빌드가 끝날 때까지 대기.
7. **한 번에 되돌리기.** "지난번 공개 되돌리기"를 누르면 백업해 둔 파일을 다시 업로드. GitHub Pages는 마지막 커밋을 되돌리는 커밋을 push.

## 보안

- **이 PC에서만.** 서버는 `127.0.0.1`에서만 열리고, `Host`가 그 포트의 `127.0.0.1`이나 `localhost`인 요청만 허용. 다른 컴퓨터나 DNS 리바인딩 페이지는 접근 불가.
- **실행할 때마다 새 열쇠.** 런처가 열쇠를 넣은 주소로 창을 열고, 그 열쇠를 `HttpOnly`·`SameSite=Strict` 쿠키로 교환. 모든 API 요청에도 열쇠를 헤더로 붙여야 해서, 다른 웹사이트가 내 브라우저를 통해 편집기를 조작할 수 없음.
- **서버 비밀번호와 SSH 키 암호를 두는 곳**
  - `keyring`이 설치돼 있으면 운영체제의 자격 증명 저장소(Windows 자격 증명 관리자, macOS 키체인, Linux의 Secret Service)
  - 없으면 `~/.site-editor/secrets.json` 파일. `0700` 폴더 안에 `0600` 권한(나만 읽기)으로 생성.
  - 어느 쪽이든 비밀번호는 브라우저로 돌아가지 않고, 로그나 사이트 파일에 남지 않음. OpenSSH에는 명령줄이 아니라 `SSH_ASKPASS`로만 전달.
  - 지금 어느 방식을 쓰는지는 설정 화면에 표시
- **편집기 폴더.** `~/.site-editor`에 접속 열쇠, 공개 설정, 서버 백업, 이전 버전 보관. 내 사용자 계정만 읽기 가능.
- **가져오기와 업로드.** 사이트를 가져올 때는 그 사이트 안의 링크와 이동(리다이렉트)만 따라가고, 페이지 수·파일 크기·전체 크기에 한도 적용. 올린 폴더나 zip은 프로젝트 폴더 밖에 파일을 쓸 수 없고(zip-slip 차단), 최대 200MB.
- **믿을 수 있는 사이트만.** 편집하는 사이트의 자바스크립트는 편집 화면 안, 편집기와 같은 출처(origin)에서 실행. 내 사이트나 스크립트를 믿을 수 있는 사이트만 열 것. 처음 화면의 미리보기는 격리된 상태로 표시.
- **SFTP 서버 지문.** 처음 접속할 때 기억해 두고, 그 뒤로는 매번 같은 서버인지 확인(`StrictHostKeyChecking=accept-new`).

## 구성

```mermaid
flowchart LR
  A[편집기 창<br/>처음 화면 · 꾸미기 · 내용 · 코드] -- 열쇠로 보호된 API --> S[로컬 서버<br/>127.0.0.1]
  S -- 표시를 단 페이지 --> F[iframe 속 내 페이지<br/>+ bridge.js 손잡이]
  F -- 크기 · 끌기 · 입력 --> A
  S -- CSS 규칙 --> C[site-editor.css]
  S -- 바뀐 부분만 정확히 --> H[내 HTML / content.js]
  S -- 확인 → 동의 → 백업 → 올리기 → 확인 --> P[(GitHub Pages · SFTP · FTP · 폴더)]
```

| 파일 | 하는 일 |
|---|---|
| `editor.py` | 로컬 앱 서버: 처음 화면, 프로젝트, 꾸미기 미리보기, 자동 저장, 공개 작업 |
| `htmlmap.py` | 모든 요소가 원본의 어디에 있는지 정확히 기억해, 고쳐도 HTML 코드 모양이 흐트러지지 않음 |
| `static/bridge.js` | 고르기, 자석처럼 붙는 크기 손잡이와 안내선, 끌어서 순서 바꾸기, 그 자리 글자 고치기(shadow DOM 안이라 사이트에 섞이지 않음) |
| `styles.py` | 꾸민 내용을 검사해 CSS 규칙으로 저장, 작은 화면에서 모양을 깨뜨릴 크기는 경고 |
| `jsdata.py` | 내용 탭이 쓰는 사이트 데이터 파일 `content.js` 읽기와 쓰기 |
| `importer.py`, `cdp.py` | 인터넷의 사이트 가져오기: 같은 사이트 안의 링크를 따라가며 파일 받기, 링크를 상대 경로로 바꾸기, 자바스크립트로 그려지는 페이지를 위한 화면 없는 브라우저 모드 |
| `targets.py`, `deploy.py` | 공개할 곳, 확인과 비교, 비밀값 검사, 서버 백업, 되돌리기, 올린 뒤 확인 |
| `credstore.py`, `askpass.py` | 비밀번호를 두는 곳, 그리고 OpenSSH에 비밀번호를 건네는 방법 |
| `projects.py`, `thumbs.py`, `launcher.py` | 프로젝트 목록, 업로드, 예시 사이트, 미리보기, 바로가기, 사용자당 서버 하나 |
| `static/home.html`, `static/editor.html`, `static/i18n.js` | 쉬운 한국어와 영어로 된 화면(번역이 빠진 문구가 하나라도 있으면 테스트 실패) |
| `examples/` | 한국어·영어 예시 카페 사이트 |
| `tests/` | 테스트(아래) |

## 테스트

```bash
python3 -m unittest discover -s tests -v      # 또는: python3 -m pytest -q
```

테스트 110개, 네트워크 없이 10초쯤. CI에서는 Ubuntu와 Windows에서 Python 3.10과 3.13으로 실행.

가짜 사이트, 가짜 FTP 서버, 로컬 git 원격 저장소를 상대로 확인하는 것:

- HTML을 바이트 단위로 정확히 고치는지, 줄바꿈이 보존되는지
- CSS 검사, 저장한 뒤의 되돌리기
- 가져오기: 링크 바꾸기, 리다이렉트, 페이지 한도
- 업로드: zip-slip, 손상된 zip
- 모든 공개 방식: 백업, 되돌리기, 비밀값 차단, SFTP 명령
- 열쇠·쿠키·호스트 검사, 런처, 번역 누락

110개 중 3개(페이지 안 편집, 미리보기, 자바스크립트로 그려지는 페이지 가져오기)는 Edge나 Chrome 사용. 둘 다 없으면 건너뜀.

버전마다 바뀐 점: [CHANGELOG.md](CHANGELOG.md)

## 라이선스

[MIT](LICENSE). `examples/` 예시 사이트의 내용은 지어낸 것, 그림은 이 프로젝트를 위해 그린 것.
