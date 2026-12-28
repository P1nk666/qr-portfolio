---
name: qr-portfolio
description: Turn project or competition demo videos into a 100% free, zero-server, WeChat/mobile-ready one-screen showcase page with high-res resume QR codes hosted on GitHub Pages or Cloudflare Pages. Use whenever a user wants a scannable QR code for their resume, PPT, or competition portfolio video.
---

Read and follow [AGENTS.md](./AGENTS.md) in this directory end-to-end:

1. Check `ffmpeg`, `ffprobe`, `python3`, `qrcode`, `PIL`, and `git`.
2. Extract real project details (eyebrow, title, subtitle, 4 metrics, concise 80–130 char summary, team/footer) from the user's files without fabricating metrics.
3. Let the user pick one of the 4 reference themes in `themes/` (`liquid-glass`, `obsidian-cinema`, `academic-editorial`, `blueprint-tech`) or create a custom `.css` file via `--theme`.
4. Run `python3 build.py --config projects.json --theme <theme> --lang <lang|auto> --base-url <https-url>` (11 built-in languages: `zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` with RTL; supports `?lang=<code>`, browser language auto-detection, and optional per-project `"i18n"` fields; add `--hdr-to-sdr` for washed-out HDR clips, or `--serve 8090` for local Range-seek preview).
5. Deploy `site/` to free GitHub Pages or Cloudflare Pages (never require a private server).
6. Verify live `HTTP 200` on the page and `HTTP 206` Range seek on the `.mp4`, then share the final public URL and high-res QR PNG path.
