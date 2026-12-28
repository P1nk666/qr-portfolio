# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Turn any competition or project demo video into a free, instant-play mobile showcase page + high-res resume QR code.**

`MIT License` · `Zero Server` · `Free Forever` · `Any Camera / Browser / WeChat Ready` · `11 Languages` · `AI-Agent Friendly`

> **100% free** on GitHub Pages or Cloudflare Pages—no server or hosting bill required. Ships as a **single zero-frontend-dependency Python script** plus an AI runbook ([AGENTS.md](../AGENTS.md)) so any coding agent can configure, build, verify, and deploy it for you.

---

## Quick Start

### Option 1: Let an AI Agent Do It (Recommended)

Open Claude Code, Cursor, Codex, or Antigravity and paste:

```text
Read AGENTS.md from https://github.com/P1nk666/qr-portfolio (or my local clone),
and turn my demo video into a free showcase page with a high-res QR code that plays right away from any normal scan.
Video path: <path to your video>
Project details: <PPT/PDF or project title, event name, 4 key metrics, and a short summary>
Theme: Show me the 4 reference themes (or create a custom CSS theme)
Default language: en (keep the 11-language footer switcher)
Deploy to free GitHub Pages (or Cloudflare Pages), verify HTTP 200 and video Range 206, and send me the QR PNG.
```

### Option 2: Manual 3-Step Setup

1. **Install dependencies**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **Configure & build**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang en --base-url https://<your-username>.github.io --serve 8090
   ```
3. **Deploy for free**
   - **GitHub Pages (Recommended)**: Push the contents of `site/` to `main` in a public `<your-username>.github.io` repository.
   - **Cloudflare Pages**: Drag and drop the `site/` folder (25 MB per-file free limit; `build.py` targets ≤ 22 MB automatically).

### How to Get Your QR Code (No AI Needed)

After running `build.py`, grab your QR code in either of **2 simple ways**:
1. **From your local folder**: Open `site/qr/` — `site/qr/<slug>.png` links directly to a project page, and `site/qr/home.png` links to your portfolio home (or a white-backed `.svg` if Pillow isn't installed). Ready to drop straight into resumes, slide decks, or PDFs.
2. **From the QR Center web page**: Open `http://127.0.0.1:8090/qr/` during `--serve` preview, or `https://<your-username>.github.io/qr/` after deployment (also linked in the homepage footer), and click **Download QR** or **Copy Link**.

> **Tip**: QR codes encode your `--base-url` public URL. As long as your `slug` and URL stay the same, updating text, theme, or video later does **not** require regenerating the QR code.

---

## 4 Built-in Reference Themes (Reference-Only — author's design taste is average, customize freely)

| Theme | Style | Best For |
| :--- | :--- | :--- |
| `liquid-glass` | Frosted Apple-inspired glass (light/dark adaptive) | General default / modern portfolios |
| `obsidian-cinema` | Dark cinema look with video focus | Robotics / hardware / film demos |
| `academic-editorial` | Warm paper serif editorial style | Grad admissions / research / reviews |
| `blueprint-tech` | Blueprint grid with monospace specs | Mechanical / EE / embedded projects |

Use `--lang` to pick the default language (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` with RTL) or `auto` to follow the visitor's browser language. Every page includes a compact footer language switcher, supports `?lang=<code>` links, and accepts optional `"i18n"` fields in `projects.json` for translated titles, metrics, and summaries.

---

If this template saved you time, feel free to leave a ⭐ Star!

## License

[MIT](../LICENSE)
