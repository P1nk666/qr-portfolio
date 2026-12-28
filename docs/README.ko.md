# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**대회·프로젝트 데모 영상을 무료 모바일 한 화면 소개 페이지와 고해상도 이력서 QR 코드로 변환합니다.**

`MIT License` · `서버 불필요` · `완전 무료` · `카메라 / 브라우저 / WeChat 스캔 바로 재생` · `11개 언어 전환` · `AI 친화적`

> GitHub Pages / Cloudflare Pages에 **0원 무료**로 배포할 수 있습니다. **단일 Python 스크립트**와 AI 실행 매뉴얼([AGENTS.md](../AGENTS.md))이 포함되어 있어 AI 에이전트에게 맡기면 자동으로 설정·배포됩니다.

---

## 빠른 시작

### 방법 1: AI 에이전트에게 맡기기 (추천)

Claude Code / Cursor / Codex / Antigravity 등에 아래 메시지를 보내세요:

```text
https://github.com/P1nk666/qr-portfolio 의 AGENTS.md 를 읽고,
내 데모 영상을 모바일에서 바로 재생되는 무료 공개 페이지와 고해상도 QR 코드로 만들어줘.
영상 경로: <영상 파일 경로>
프로젝트 정보: <PPT/PDF 또는 프로젝트명, 대회명, 핵심 지표 4개, 짧은 소개>
테마: 기본 4가지 참고 테마 소개(또는 커스텀 CSS)
기본 언어: ko (하단 11개 언어 전환 유지)
무료 GitHub Pages(또는 Cloudflare Pages)에 배포하고 HTTP 200 및 Range 206 확인 후 QR PNG를 전달해줘.
```

### 방법 2: 직접 3단계로 실행

1. **필수 도구 설치**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **설정 및 빌드**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang ko --base-url https://<username>.github.io --serve 8090
   ```
3. **무료 배포**
   - **GitHub Pages (추천)**: `site/` 내용을 공개 저장소 `<username>.github.io` 의 `main` 브랜치에 푸시합니다.
   - **Cloudflare Pages**: `site/` 폴더를 그대로 업로드합니다 (무료 플랜 파일당 25MB 제한).

### QR 코드 가져오는 방법 (AI 없이도 가능)

`build.py` 실행 후 아래 **2가지 방법**으로 바로 사용할 수 있습니다:
1. **로컬 폴더에서 바로 꺼내기**: `site/qr/` 안에 프로젝트별 `site/qr/<slug>.png` 와 홈용 `site/qr/home.png` (Pillow 미설치 시 흰 배경 `.svg`)가 생성됩니다. 이력서, PPT, PDF에 그대로 삽입하세요.
2. **QR 센터 페이지에서 다운로드 / 복사**: `--serve` 미리보기 중에는 `http://127.0.0.1:8090/qr/`, 배포 후에는 `https://<username>.github.io/qr/` (홈 하단 링크 제공)에서 **QR 저장** / **링크 복사**를 클릭하면 됩니다.

> **팁**: QR 코드에는 `--base-url` 공개 주소가 담겨 있습니다. `slug` 와 URL이 같다면 나중에 내용·테마·영상을 수정해도 **QR 코드를 다시 만들 필요가 없습니다**.

---

## 기본 4가지 참고 테마 (참고용 · 작성자 미적 감각은 평범함 · 자유롭게 수정 가능)

| 테마 이름 | 스타일 | 추천 용도 |
| :--- | :--- | :--- |
| `liquid-glass` | 반투명 글래스 스타일 (라이트/다크 자동) | 범용 기본 / 모던 포트폴리오 |
| `obsidian-cinema` | 다크 시네마 스타일 (영상 집중) | 로보틱스 / 하드웨어 / 영상 데모 |
| `academic-editorial` | 따뜻한 종이·세리프 매거진 스타일 | 대학원 진학 / 연구 발표 / 심사 자료 |
| `blueprint-tech` | 블루프린트 그리드 & 고정폭 지표 | 기계 / 전자 / 임베디드 프로젝트 |

`--lang` 옵션으로 기본 언어(`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` RTL 지원) 또는 `auto`(브라우저 언어 자동 감지)를 지정할 수 있으며, 하단 전환 메뉴, `?lang=en` 링크 공유, `projects.json` 의 선택적 `"i18n"` 번역 필드를 모두 지원합니다.

---

도움이 되셨다면 ⭐ Star 한 번 눌러주세요!

## License

[MIT](../LICENSE)
