# qr-portfolio

[简体中文](../README.md) · **繁體中文** · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**把任意比賽 / 專案示範影片，免費變成「正常掃碼都能直接看」的一屏展示頁 + 高解析度履歷二維碼。**

`MIT License` · `0 伺服器` · `0 費用` · `手機相機 / 瀏覽器 / 微信掃碼都能看` · `11 種語言切換` · `AI 友善`

> 全程 **0 元免費**（GitHub Pages / Cloudflare Pages），無需自建或購買伺服器。**單一檔案、零前端依賴的 Python 建置腳本**，並附完整 AI 操作手冊（[AGENTS.md](../AGENTS.md)）——把倉庫與影片交給任意 AI 就能自動設定完成。

---

## 快速開始

### 方式一：交給 AI 一句話搞定（推薦）

開啟 Claude Code / Cursor / Codex / Antigravity 等支援本地檔案的 AI 助手，直接貼上：

```text
請讀取 https://github.com/P1nk666/qr-portfolio 中的 AGENTS.md，
幫我把示範影片製作成手機掃碼就能秒開的免費公開展示頁與高解析度二維碼。
影片路徑：<你的影片路徑>
專案資訊：<簡報/PDF/或直接貼上專案名、比賽名稱、4 個核心數據與 100 字簡介>
介面風格：介紹內建 4 套參考主題（或依我喜歡的風格自訂 CSS），
預設語言：zh-TW（並保留頁腳 11 語言切換）
部署到免費的 GitHub Pages（或 Cloudflare Pages），驗證 HTTP 200 與影片 Range 206 後把二維碼 PNG 給我。
```

### 方式二：手動 3 步生成

1. **安裝依賴**
   - Ubuntu / Debian：`sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS：`brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows：`winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **設定並建置**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang zh-TW --base-url https://<你的帳號>.github.io --serve 8090
   ```
3. **免費上線**
   - **GitHub Pages（推薦）**：將 `site/` 內容推送到公開倉庫 `<你的帳號>.github.io` 的 `main` 分支。
   - **Cloudflare Pages**：直接拖曳上傳 `site/` 資料夾（免費版單檔上限 25MB）。

### 如何取得二維碼（不用 AI 也能直接拿）

執行完 `build.py` 後，有 **2 種最直接的方式**：
1. **直接到本機資料夾拿**：開啟 `site/qr/`，`site/qr/<slug>.png` 是單一專案二維碼、`site/qr/home.png` 是總首頁二維碼（未安裝 `Pillow` 時會自動產生白底 `.svg` 向量檔，可直接放入履歷、PPT 或 PDF）。
2. **在「二維碼中心」網頁下載 / 複製**：本機預覽開啟 `http://127.0.0.1:8090/qr/`，上線後開啟 `https://<你的帳號>.github.io/qr/`（首頁頁腳也有連結），可一鍵點擊 **下載二維碼** 或 **複製連結**。

> **小提示**：二維碼編碼的是你的 `--base-url` 公開網址。之後只要不改 `slug` 與網址，更新文字、主題或影片都**不需要重新產生二維碼**。

---

## 內建 4 套參考主題（僅供參考，作者審美一般，可自由修改）

| 主題名稱 | 風格特色 | 適用場景 |
| :--- | :--- | :--- |
| `liquid-glass` | Apple 液態毛玻璃風（深淺色自適應） | 通用首選 / 現代作品展示 |
| `obsidian-cinema` | 暗夜影院極客風（強影片焦點） | 機器人 / 硬體 / 影像示範 |
| `academic-editorial` | 學術極簡雜誌風（襯線標題、暖白紙感） | 推甄 / 高校評審 / 研究報告 |
| `blueprint-tech` | 硬體工程藍圖風（深藍網格、等寬數據） | 機械 / 電子 / 嵌入式競賽 |

支援 `--lang` 指定預設語言（`zh-CN` / `zh-TW` / `en` / `ja` / `ko` / `es` / `fr` / `de` / `pt` / `ru` / `ar`，支援 RTL）或 `auto` 自動跟隨瀏覽器語言，頁腳內建切換選單並支援 `?lang=en` 網址分享，也可在 `projects.json` 加上選填的 `"i18n"` 欄位提供多語內容。

---

如果這個範本幫你省了時間，歡迎順手點個 ⭐ Star 支持一下！

## License

[MIT](../LICENSE)
