# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**コンテストや制作物のデモ動画を、無料ですぐ再生できるスマホ1画面のショーケースと高解像度QRコードに変換します。**

`MIT License` · `サーバー不要` · `完全無料` · `カメラ / ブラウザ / WeChat 等でスキャン再生対応` · `11言語切替` · `AI対応`

> GitHub Pages / Cloudflare Pages 上で **完全無料** に公開できます。**単一ファイルの Python スクリプト**と AI 用手順書（[AGENTS.md](../AGENTS.md)）を同梱しているため、任意の AI エージェントに渡すだけで自動構築・公開まで完了します。

---

## クイックスタート

### 方法1：AI エージェントに任せる（おすすめ）

Claude Code / Cursor / Codex / Antigravity などに以下を送ってください：

```text
https://github.com/P1nk666/qr-portfolio の AGENTS.md を読み、
私のデモ動画をスマホで即再生できる無料公開ページと高解像度QRコードにしてください。
動画パス：<動画ファイルのパス>
作品情報：<スライド/PDF、または作品名・大会名・4つの指標・短い概要>
テーマ：内蔵4テーマを紹介して選択（またはカスタムCSS）
デフォルト言語：ja（フッターの11言語切替を保持）
無料の GitHub Pages（または Cloudflare Pages）へ公開し、HTTP 200 と Range 206 を確認後 QR PNG を渡してください。
```

### 方法2：手動3ステップ

1. **依存関係のインストール**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **設定とビルド**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang ja --base-url https://<username>.github.io --serve 8090
   ```
3. **無料で公開**
   - **GitHub Pages（推奨）**：`site/` の中身を公開リポジトリ `<username>.github.io` の `main` ブランチへプッシュ。
   - **Cloudflare Pages**：`site/` フォルダをドラッグ＆ドロップ（無料枠 1ファイル25MB上限）。

### QRコードの取得方法（AI不要）

`build.py` 実行後、**2通りの方法**でそのまま取得できます：
1. **ローカルフォルダから直接取得**：`site/qr/` を開くと、各作品用 `site/qr/<slug>.png` とホーム用 `site/qr/home.png`（Pillow 未導入時は白背景 `.svg`）が入っています。そのまま履歴書やスライド、PDFに貼れます。
2. **QRセンター画面から保存 / コピー**：`--serve` 中は `http://127.0.0.1:8090/qr/`、公開後は `https://<username>.github.io/qr/`（フッターからも遷移可）を開いて **QRを保存** / **リンクをコピー** を押します。

> **ヒント**：QRコードの中身は `--base-url` の公開URLです。`slug` とURLが変わらなければ、文章・テーマ・動画を入れ替えても**QRコードの再生成は不要**です。

---

## 内蔵4テーマ（参考用・作者のセンスは普通です・自由に改変可能）

| テーマ名 | 特徴 | 向いている用途 |
| :--- | :--- | :--- |
| `liquid-glass` | 半透明ガラス風（ライト/ダーク自動対応） | 汎用デフォルト / モダンな作品紹介 |
| `obsidian-cinema` | ダークシネマ風（動画重視） | ロボット / ハードウェア / 映像デモ |
| `academic-editorial` | 紙面風ミニマル（明朝体見出し） | 進学審査 / 研究発表 / 学術資料 |
| `blueprint-tech` | 設計図グリッド風（等幅数値表示） | 機械 / 電子 / 組込み開発 |

`--lang` でデフォルト言語（`zh-CN` / `zh-TW` / `en` / `ja` / `ko` / `es` / `fr` / `de` / `pt` / `ru` / `ar`、RTL対応）または `auto`（ブラウザ言語自動判定）を指定でき、フッターからいつでも切替可能です。`?lang=en` のような共有URLや、`projects.json` の `"i18n"` 翻訳フィールドにも対応しています。

---

このテンプレートが役に立ったら、よろしければ ⭐ Star を押していただけると嬉しいです！

## License

[MIT](../LICENSE)
