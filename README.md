# qr-portfolio

**简体中文** · [繁體中文](docs/README.zh-TW.md) · [English](docs/README.en.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Português](docs/README.pt.md) · [Русский](docs/README.ru.md) · [العربية](docs/README.ar.md)

**把任意比赛 / 项目演示视频，免费变成「正常扫码都能直接看」的一屏展示页 + 高清简历二维码。**

`MIT License` · `0 服务器` · `0 费用` · `手机相机 / 浏览器 / 微信扫码都能看` · `AI 友好`

> 全程 **0 元免费**（GitHub Pages / Cloudflare Pages），无需自建或购买服务器。**单文件、零前端依赖的 Python 构建脚本**，并附完整 AI 操作手册（`AGENTS.md` / `CLAUDE.md` / `SKILL.md`）——把仓库和视频交给任意 AI 就能自动配好。

---

## 快速开始

### 方式一：交给 AI 一句话搞定（推荐）

打开 Claude Code / Cursor / Codex / Antigravity 等支持本地文件的 AI 助手，直接发送：

```text
请读取 https://github.com/P1nk666/qr-portfolio （或我克隆的本地目录）里的 AGENTS.md，
帮我把我的演示视频制作成一个「任何人用手机正常扫码就能直接看」的免费公网页面和高清二维码。
视频路径：<你的视频文件路径>
项目信息来源：<PPT/PDF/或直接粘贴项目名、比赛名称、4个核心参数和100字简介>
界面风格：先给我介绍内置的 4 套参考主题（或按我想要的风格直接自定义 CSS），
部署到我的免费 GitHub Pages（或 Cloudflare Pages），验证 HTTP 200 和视频断点续传 206 后把二维码 PNG 发我。
```

### 方式二：自己 3 步手动生成

1. **安装依赖**
   - Ubuntu / Debian：`sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS：`brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows：`winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **配置并构建**
   ```bash
   cp projects.example.json projects.json
   # 编辑 projects.json，填入视频路径、项目名、0～4 个参数和精简简介
   python3 build.py --theme liquid-glass --base-url https://<你的用户名>.github.io --serve 8090
   ```
3. **免费上线**
   - **GitHub Pages（推荐）**：把生成的 `site/` 内容推到公开仓库 `<你的用户名>.github.io` 的 `main` 分支，等 30～60 秒即可访问 `https://<你的用户名>.github.io/p/<slug>/`。
   - **Cloudflare Pages**：直接把 `site/` 文件夹拖上去即可（免费版单文件上限 25MB，`build.py` 默认自动压到 22MB 以内）。

输出目录 `site/`：`index.html`（总首页）、`p/<slug>/index.html`（扫码直达页）、`media/`（H.264 视频与封面）、`qr/`（高清二维码 PNG + 一键复制链接页）。

### 如何获取二维码（不用 AI 也能直接拿）

跑完 `build.py` 后，你有 **2 种最直接的获取方式**：
1. **直接去本地文件夹拿**：打开 `site/qr/`：
   - `site/qr/<slug>.png`：对应某个项目的扫码直达二维码
   - `site/qr/home.png`：对应作品集总首页的二维码
   - *（如果没装 `Pillow`，会自动生成带白底的 `.svg` 矢量图，同样高清可直接放进简历、PPT 或 PDF。）*
2. **在「二维码中心」网页一键下载 / 复制**：
   - 本地预览时打开 `http://127.0.0.1:8090/qr/`（配合 `--serve 8090`），上线后打开 `https://<你的用户名>.github.io/qr/`（首页页脚也有入口）。
   - 页面里可以直接点 **下载二维码** 或 **复制链接**。

> **小提示**：二维码里编码的就是你传的 `--base-url`（公网网址）。只要 `--base-url` 填对，生成后就能直接用；以后改文字、换主题、换视频，只要不改 `slug` 和网址，**二维码不用重新生成**。

---

## 内置 4 套参考主题（仅供参考，作者审美一般，可自由魔改）

所有主题均在 `themes/` 下，**零外部 CDN 依赖**，默认适配**手机一屏展示 + 参数同行 + iOS 安全区 + 竖屏自适应**。

| 主题名 | 风格特点 | 适用场景 |
| :--- | :--- | :--- |
| `liquid-glass` | Apple 液态毛玻璃风（弥散光、折射高光、深浅色自适应） | 通用首选 / 现代感作品展示 |
| `obsidian-cinema` | 暗夜影院极客风（深黑底色、冰蓝微光、强视频焦点） | 机器人 / 硬件 / 影像演示 |
| `academic-editorial` | 学术极简杂志风（暖白纸感、衬线标题、细线排版） | 保研 / 高校评审 / 科研报告 |
| `blueprint-tech` | 硬件工程蓝图风（深蓝网格、等宽仪表感） | 机械 / 电子 / 嵌入式竞赛 |

> 以上主题**仅供参考**。你可以直接改 `themes/*.css`，或通过 `--theme /path/to/custom.css` 传入自定义样式，或让 AI 按你的喜好重新设计。

---

<details>
<summary><b>常用参数与自检命令</b></summary>

- `--list-themes`：查看内置 4 套参考主题
- `--theme /path/to/custom.css`：使用自定义样式文件
- `--lang zh-CN`：设置默认界面语言（内置 **11 种全球常用语言**：`zh-CN` / `zh-TW` / `en` / `ja` / `ko` / `es` / `fr` / `de` / `pt` / `ru` / `ar`，支持阿拉伯语 RTL）；传 `--lang auto` 可自动跟随访客浏览器语言；页面页脚自带切换菜单，也支持直接用 `?lang=en` 链接分享
- `projects.json` 可选字段 `"i18n"`：在 `owner` 或单个项目里按语言填翻译（如 `"i18n": { "en": { "title": "...", "summary": "..." } }`），当访客浏览器匹配已配置翻译的语言时会自动切换，未填字段自动回退默认文字
- `--max-mb 22`：目标视频体积上限（默认 22MB）
- `--hdr-to-sdr`：若原片是 iPhone HLG/PQ HDR 且旧电脑偏灰，自动做 BT.709 SDR 色调映射
- `--serve [PORT]`：内置 **HTTP 206 断点续传**预览服务器（默认端口 `8090`），无需 Nginx/Docker
- `projects.json` 可选字段 `"poster_time": 2.5`：手动指定封面帧秒数（默认自动跳过黑屏淡入帧）
- 无 `Pillow` 时二维码自动回退为纯矢量 SVG，不会报错中断

修改代码或新增主题后运行自检：
```bash
bash scripts/verify.sh
```

</details>

<details>
<summary><b>已提前解决的兼容性与格式坑（FAQ）</b></summary>

- **HEVC/H.265、60fps/VFR、奇数尺寸、内嵌封面流**：统一转码为恒定 30fps、`H.264 (yuv420p) + AAC + faststart`，自动跳过封面流并剥离字幕/QuickTime 时间码数据流（`-map 0:V:0 -sn -dn`），强制偶数宽高且竖屏自动适配。
- **无音轨视频 / 中文空格文件名 / Windows UTF-8 BOM 配置**：均已原生兼容；转码采用临时文件原子替换，避免中断留下损坏视频。
- **微信 X5 内嵌与转发预览**：内置 `playsinline webkit-playsinline x5-playsinline x5-video-player-type="h5-page"`、`og:title`/`og:image` 与 `<source>` 加载失败直链兜底。
- **旧浏览器无毛玻璃**：`liquid-glass` / `blueprint-tech` 自带 `@supports not (backdrop-filter)` 高对比度兜底。
- **微信扫出旧页面？** GitHub Pages 默认缓存约 10 分钟（`max-age=600`），二维码无需重生成；测试时点微信右上角 `...` → **刷新**即可。
- **原视频超长 / 超 22MB？** `build.py` 会按时长自动计算码率压到 22MB 以内；简历二维码推荐剪辑 30～90 秒精华片段，审核老师观感最好。
- **删除或重命名项目**：自动清理 `site/` 里遗留的旧页面、旧视频、旧二维码和残留临时文件，并拒绝 `--out .` 误写仓库根目录。

</details>

*(如果 GitHub 上已经有同类更完善的开源项目，欢迎直接用更好的；本项目只是把实际踩过的坑整理成最轻量的 AI 友好模板。)*

---

如果这个模板帮你省了事，欢迎顺手点个 ⭐ Star 支持一下！

## License

[MIT](LICENSE)
