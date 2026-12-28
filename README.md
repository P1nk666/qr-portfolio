# qr-portfolio

**把任意比赛 / 项目演示视频，免费变成「微信扫码秒开」的一屏展示页 + 高清简历二维码。**

> Zero server · Zero cost (GitHub Pages / Cloudflare Pages) · WeChat / iOS / Android instant-play · **AI-Agent Friendly**
>
> 全程 **0 元免费**，不需要树莓派、不需要云服务器、不需要买域名；而且专门为 **AI 编程助手**（Claude Code / Cursor / Codex / Antigravity / Windsurf 等）写好了完整指令（`AGENTS.md` / `CLAUDE.md` / `SKILL.md`）——**你不需要自己照着步骤敲命令，把仓库链接和视频交给 AI 就自动配好了。**

---

## 为什么做这个？

写简历、做保研材料、打比赛答辩时，想放一段实机演示视频让审核老师扫码就看，通常会被一堆小坑劝退：
- 手机拍的 **HEVC/H.265** 视频在微信或部分安卓浏览器里直接黑屏或提示不支持；
- 原始视频没有 `-movflags +faststart`，必须整包下完才能播、不能拖进度条；
- 免费平台（如 Cloudflare Pages）有单文件 **25MB** 限制；
- 现成网盘链接要么弹登录、要么强制下 App、要么带广告。

这个项目把整条流程收成了一个 200 行零冗余的 Python 脚本 + 4 套参考样式 + 一份给 AI 读的完整操作手册。

*(如果 GitHub 上已经有同类更完善的开源项目，欢迎直接用更好的；本项目只是把实际踩过的坑打包成最轻量的 AI 友好模板，随时可以按自己需要魔改。)*

---

## 最省事用法：让 AI 一句话帮你搞定

打开任意支持本地文件的 AI 编程助手（Claude Code、Cursor、Antigravity、Codex 等），直接复制下面这段话发给它：

```text
请读取 https://github.com/P1nk666/qr-portfolio （或我刚克隆的本地目录）里的 AGENTS.md，
帮我把我的演示视频制作成一个「所有人用微信扫码就能秒看」的免费公网页面和高清二维码。
视频路径：<你的视频文件路径>
项目信息来源：<PPT/PDF/或直接粘贴项目名、比赛名称、4个核心参数和100字简介>
界面风格：先给我介绍内置的 4 套参考主题（或者按我想要的风格直接自定义 CSS），
部署到我的免费 GitHub Pages（或 Cloudflare Pages），验证 HTTP 200 和视频断点续传 206 后把二维码 PNG 发我。
```

---

## 内置 4 套参考界面主题（仅供参考，可自由魔改）

所有内置主题均位于 `themes/` 目录，**零外部 CDN 依赖**，默认适配**手机一屏展示 + 4 个参数同行 + 顶部赛事自动换行 + 居中磨砂播放按钮 + iOS 底部安全区**。

| 主题名 | 风格特点 | 适用场景 |
| :--- | :--- | :--- |
| `liquid-glass` | Apple 液态毛玻璃风（流动弥散光、折射高光描边、深浅色自适应） | 通用首选 / 现代感作品展示 |
| `obsidian-cinema` | 暗夜影院极客风（深邃纯黑、柔和冰蓝微光、强视频焦点） | 视频为主的机器人/硬件/影像演示 |
| `academic-editorial` | 学术极简杂志风（暖白纸感、衬线标题、细分割线、克制稳重） | 保研 / 高校评审 / 科研报告 |
| `blueprint-tech` | 硬件工程蓝图风（深蓝坐标网格、等宽参数仪表感） | 机械 / 电子 / 嵌入式竞赛 |

> **说明**：以上 4 套主题**仅供参考**。你可以直接改 `themes/*.css`，也可以通过 `--theme /path/to/custom.css` 传入自己的样式，或者直接告诉 AI 你想要的配色与布局让它帮你重新写一套。

---

## 免费托管方案（不需要任何服务器）

- **GitHub Pages（最推荐）**：新建公开仓库 `<你的GitHub用户名>.github.io`，把生成的 `site/` 内容推到 `main` 分支，立刻获得永久免费 HTTPS 网址 `https://<你的用户名>.github.io/`（实测国内 5G/微信直连可开）。
- **Cloudflare Pages**：同样永久免费，把 `site/` 文件夹拖上去即可，适合单视频 ≤ 25MB（`build.py` 默认自动把目标体积压在 22MB 以内）。

---

## 手动使用（3 步）

### 1. 安装依赖
- **Ubuntu / Debian**: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
- **macOS**: `brew install ffmpeg && pip3 install -r requirements.txt`
- **Windows**: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`

*(如果没有安装 `Pillow`，二维码会自动无痛回退为纯矢量 SVG，不会报错中断。)*

### 2. 配置并构建（支持本地一键预览）
```bash
cp projects.example.json projects.json
# 编辑 projects.json，填入你的视频路径、项目名称、1～4 个指标和精简简介
python3 build.py --theme liquid-glass --base-url https://<你的用户名>.github.io --serve 8090
```

常用可选参数：
- `--list-themes`：查看内置 4 套参考主题
- `--theme /path/to/custom.css`：使用你自己的样式文件
- `--hdr-to-sdr`：若原片是 iPhone HLG/PQ HDR 且在旧电脑上发灰，自动做色调映射转 SDR
- `--serve [PORT]`：内置支持 **HTTP 206 断点续传**的轻量预览服务器（默认端口 `8090`），不装 Nginx/Docker 也能在电脑上测视频拖动进度条
- 项目配置里支持可选字段 `"poster_time": 2.5` 手动指定封面帧秒数（默认自动跳过黑屏淡入帧）

输出全在 `site/` 目录里：
- `site/index.html`：作品集总首页
- `site/p/<slug>/index.html`：单个项目扫码直达页
- `site/media/<slug>.mp4` & `.jpg`：H.264 `faststart` 视频与封面图
- `site/qr/<slug>.png`：高清简历二维码 PNG（可直接插入 PDF / PPT）

### 3. 推送上线并验证
把 `site/` 内的文件推送到你的 `<你的用户名>.github.io` 仓库 `main` 分支，等约 30～60 秒即可通过 `https://<你的用户名>.github.io/p/<slug>/` 访问。

---

## 自检脚本

修改 `build.py` 或新增主题后，运行：
```bash
bash scripts/verify.sh
```
会自动生成一个 3 秒测试视频，跑通全部 4 套内置主题的转码、封面、HTML 与二维码校验。

## 已提前解决的兼容性与格式坑
- **手机拍的 HEVC/H.265、60fps/VFR、奇数分辨率录屏**：统一转成恒定 30fps、`H.264 (yuv420p) + AAC + faststart`，强制偶数宽高并等比缩放至 `1280×1280` 内，竖屏视频自动加 `is-portrait` 适配一屏。
- **无音轨视频**（仿真录屏 / CAD 动画）：自动识别并使用 `-an`，不会报错。
- **中文路径与带空格文件名**：完整支持（如 `测试 演示 视频.mov`）。
- **安卓微信 X5 劫持弹窗播放 & iOS 自动全屏**：内置 `playsinline webkit-playsinline x5-playsinline x5-video-player-type="h5-page"`，并保留直链播放兜底。
- **转发微信聊天卡片预览**：自动生成 `og:title` / `og:description` / `og:image`。
- **老浏览器不支持毛玻璃**：`liquid-glass` / `blueprint-tech` 自带 `@supports not (backdrop-filter)` 不透明高对比度兜底。
- **重命名或删除项目**：自动清理 `site/` 里遗留的旧页面、旧视频和旧二维码，避免仓库越积越大。
- **微信扫出旧页面？** GitHub Pages 默认带 `max-age=600`（10 分钟缓存），二维码本身不用重生成；测试时点微信右上角 `...` → **刷新**即可，首次扫码的人永远直接看到最新版。
- **原视频是 iPhone HLG HDR？** 大多数现代手机播放色彩正常；若在部分旧电脑上觉得偏灰，加上 `--hdr-to-sdr` 重跑即可（需 `ffmpeg` 支持 `zscale`/`tonemap`）。
- **视频超过 22MB 怎么办？** `build.py` 会按时长自动计算码率压到 22MB 以内（1～2 分钟 720p/1080p 很清晰）；如果视频很长，建议剪辑出 30～90 秒精华演示片段放在简历二维码里，审核老师看得更舒服。

## License
[MIT](LICENSE)
