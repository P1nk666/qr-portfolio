#!/usr/bin/env python3
"""Generate mobile/WeChat-ready portfolio video pages & high-res resume QR codes.

Zero external CDN dependencies. Free static output ready for GitHub Pages / Cloudflare Pages.
"""
import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path

import qrcode

ROOT = Path(__file__).resolve().parent
THEMES_DIR = ROOT / "themes"
DEFAULT_MAX_MB = 22.0


def list_themes() -> list[str]:
    if not THEMES_DIR.is_dir():
        return []
    return sorted(p.stem for p in THEMES_DIR.glob("*.css"))


def load_theme_css(theme: str) -> str:
    candidate = Path(theme)
    if candidate.suffix == ".css" and candidate.is_file():
        return candidate.read_text(encoding="utf-8")
    builtin = THEMES_DIR / f"{theme}.css"
    if builtin.is_file():
        return builtin.read_text(encoding="utf-8")
    available = ", ".join(list_themes())
    raise FileNotFoundError(f"Theme {theme!r} not found. Built-in themes: {available} (or pass a .css file path).")


def probe_duration(video_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    try:
        return max(1.0, float(out))
    except ValueError:
        return 60.0


def transcode_video(src: Path, dst_mp4: Path, dst_jpg: Path, max_mb: float, force: bool = False) -> None:
    if not src.exists():
        raise FileNotFoundError(f"Source video not found: {src}")

    need_mp4 = force or (not dst_mp4.exists()) or (src.stat().st_mtime > dst_mp4.stat().st_mtime)
    if need_mp4:
        duration = probe_duration(src)
        max_total_kbps = int((max_mb * 8192) / duration)
        audio_kbps = 128
        video_kbps = max(500, min(3500, max_total_kbps - audio_kbps))
        print(f"[transcode] {src.name} ({duration:.1f}s) -> {dst_mp4.name} @ {video_kbps}k video + {audio_kbps}k audio")
        cmd = [
            "ffmpeg", "-y", "-i", str(src),
            "-vf", "scale='min(1280,iw)':-2",
            "-c:v", "libx264", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
            "-b:v", f"{video_kbps}k",
            "-maxrate", f"{int(video_kbps * 1.5)}k",
            "-bufsize", f"{int(video_kbps * 2)}k",
            "-c:a", "aac", "-b:a", f"{audio_kbps}k", "-ac", "2",
            "-movflags", "+faststart",
            str(dst_mp4),
        ]
        subprocess.run(cmd, check=True)
    else:
        print(f"[skip] {dst_mp4.name} is up to date")

    need_jpg = force or (not dst_jpg.exists()) or (dst_mp4.stat().st_mtime > dst_jpg.stat().st_mtime)
    if need_jpg:
        duration = probe_duration(dst_mp4)
        ts = "00:00:01" if duration >= 2.0 else "00:00:00"
        cmd = [
            "ffmpeg", "-y", "-ss", ts, "-i", str(dst_mp4),
            "-frames:v", "1", "-q:v", "3",
            str(dst_jpg),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[poster] {dst_jpg.name}")


def make_qr(url: str, out_path: Path) -> None:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=3,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1d1d1f", back_color="#ffffff")
    img.save(out_path)


PLAY_SCRIPT = """
<script>
(function () {
  var video = document.getElementById('demo-video');
  var overlay = document.getElementById('glass-play');
  if (!video || !overlay) return;
  overlay.addEventListener('click', function () {
    overlay.classList.add('is-hidden');
    var p = video.play();
    if (p && typeof p.catch === 'function') {
      p.catch(function () { overlay.classList.remove('is-hidden'); });
    }
  });
  video.addEventListener('play', function () { overlay.classList.add('is-hidden'); });
  video.addEventListener('ended', function () { overlay.classList.remove('is-hidden'); });
})();
</script>
"""


def esc(v: str) -> str:
    return html.escape(str(v or ""))


def esc_multiline(v: str) -> str:
    return "<br>".join(esc(line) for line in str(v or "").splitlines())


def page_shell(title: str, css: str, body: str, extra_script: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>{esc(title)}</title>
<style>
{css}
</style>
</head>
<body>
<div class="ambient" aria-hidden="true"><span></span><i></i></div>
<main class="wrap">
{body}
</main>
{extra_script}
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build mobile/WeChat-ready portfolio site & QR codes")
    parser.add_argument("--config", default="projects.json", help="Path to projects.json config file")
    parser.add_argument("--theme", help="Theme name from themes/ or path to a custom .css file")
    parser.add_argument("--base-url", help="Override owner.base_url (e.g. https://user.github.io)")
    parser.add_argument("--out", default="site", help="Output directory (default: site)")
    parser.add_argument("--max-mb", type=float, default=DEFAULT_MAX_MB, help="Target max video size in MB (default: 22)")
    parser.add_argument("--force-transcode", action="store_true", help="Force re-transcoding all videos")
    parser.add_argument("--list-themes", action="store_true", help="List built-in reference themes and exit")
    args = parser.parse_args()

    if args.list_themes:
        for t in list_themes():
            print(t)
        return

    cfg_path = Path(args.config).resolve()
    if not cfg_path.is_file():
        raise FileNotFoundError(f"Config not found: {cfg_path} (copy projects.example.json to projects.json first)")

    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cfg_dir = cfg_path.parent
    owner = cfg["owner"]
    base_url = (args.base_url or owner["base_url"]).rstrip("/")
    theme_name = args.theme or cfg.get("theme") or "liquid-glass"
    css = load_theme_css(theme_name)
    projects = cfg["projects"]

    out_dir = Path(args.out).resolve()
    media_dir = out_dir / "media"
    qr_dir = out_dir / "qr"
    out_dir.mkdir(parents=True, exist_ok=True)
    media_dir.mkdir(parents=True, exist_ok=True)
    qr_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / ".nojekyll").touch()

    built_projects = []
    for proj in projects:
        slug = proj["slug"]
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            raise ValueError(f"Invalid slug: {slug!r} (use lowercase letters, digits, hyphens)")
        src_raw = proj.get("source_video")
        has_video = False
        if src_raw:
            src_path = Path(src_raw)
            if not src_path.is_absolute():
                src_path = cfg_dir / src_path
            dst_mp4 = media_dir / f"{slug}.mp4"
            dst_jpg = media_dir / f"{slug}.jpg"
            transcode_video(src_path, dst_mp4, dst_jpg, max_mb=args.max_mb, force=args.force_transcode)
            has_video = True
            size_mb = dst_mp4.stat().st_size / (1024 * 1024)
            if size_mb > 25.0:
                print(f"[WARN] {dst_mp4.name} is {size_mb:.1f} MB (>25MB Cloudflare Pages limit)", file=sys.stderr)
        built_projects.append({**proj, "_has_video": has_video})

    cards_html = []
    for p in built_projects:
        slug = p["slug"]
        thumb = ""
        if p["_has_video"]:
            thumb = f'<div class="card-thumb-wrap"><img class="card-thumb" src="media/{esc(slug)}.jpg" alt="{esc(p["title"])}"></div>'
        eyebrow = f'<p class="card-eyebrow">{esc_multiline(p["eyebrow"])}</p>' if p.get("eyebrow") else ""
        sub_text = p.get("subtitle") or p.get("summary", "")
        cards_html.append(f"""
<a class="card glass" href="p/{esc(slug)}/">
  {thumb}
  <div class="card-body">
    {eyebrow}
    <h2>{esc(p["title"])}</h2>
    <p>{esc(sub_text)}</p>
  </div>
</a>""")

    home_body = f"""
<header class="hero-head">
  <p class="eyebrow">{esc_multiline(owner.get("title", ""))}</p>
  <h1 class="display-title">{esc(owner["name"])}</h1>
  <p class="display-sub">{esc(owner.get("subtitle", ""))}</p>
</header>
<section class="grid">{"".join(cards_html)}</section>
<footer class="foot"><a href="qr/">二维码中心</a></footer>
"""
    (out_dir / "index.html").write_text(page_shell(f'{owner["name"]} · 作品集', css, home_body), encoding="utf-8")

    for idx, p in enumerate(built_projects):
        slug = p["slug"]
        p_dir = out_dir / "p" / slug
        p_dir.mkdir(parents=True, exist_ok=True)

        nav_html = ""
        if len(built_projects) > 1:
            nxt = built_projects[(idx + 1) % len(built_projects)]
            nav_html = f"""
<nav class="nav">
  <a class="pill" href="../../">← 全部项目</a>
  <a class="pill" href="../{esc(nxt["slug"])}/">{esc(nxt["title"])} →</a>
</nav>"""

        eyebrow = f'<p class="eyebrow">{esc_multiline(p["eyebrow"])}</p>' if p.get("eyebrow") else ""
        subtitle = f'<p class="display-sub">{esc(p["subtitle"])}</p>' if p.get("subtitle") else ""

        video_block = ""
        if p["_has_video"]:
            video_block = f"""
<section class="player-shell glass">
  <div class="player-stage">
    <video id="demo-video" controls playsinline webkit-playsinline preload="metadata" poster="../../media/{esc(slug)}.jpg">
      <source src="../../media/{esc(slug)}.mp4" type="video/mp4">
    </video>
    <button id="glass-play" class="glass-play" type="button" aria-label="播放演示视频">
      <span class="glass-play-btn">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.14v13.72a1 1 0 0 0 1.52.85l10.8-6.86a1 1 0 0 0 0-1.7L9.52 4.29A1 1 0 0 0 8 5.14z"/></svg>
      </span>
    </button>
  </div>
</section>"""

        metrics_block = ""
        metrics = p.get("metrics") or []
        if metrics:
            tiles = "".join(
                f'<div class="metric glass"><div class="metric-val">{esc(m.get("value", ""))}</div><div class="metric-lbl">{esc(m.get("label", ""))}</div></div>'
                for m in metrics
            )
            metrics_block = f'<section class="metrics">{tiles}</section>'

        summary_block = ""
        if p.get("summary"):
            summary_block = f"""
<section class="intro-card glass">
  <h2>项目简介</h2>
  <p>{esc(p["summary"])}</p>
</section>"""

        footer_text = p.get("footer") or owner["name"]
        page_title = f'{p["title"]} · {p.get("team") or owner["name"]}'
        detail_body = f"""
{nav_html}
<header class="hero-head">
  {eyebrow}
  <h1 class="display-title">{esc(p["title"])}</h1>
  {subtitle}
</header>
{video_block}
{metrics_block}
{summary_block}
<footer class="foot">{esc(footer_text)}</footer>
"""
        (p_dir / "index.html").write_text(
            page_shell(page_title, css, detail_body, PLAY_SCRIPT if p["_has_video"] else ""),
            encoding="utf-8",
        )

    qr_cards = []
    home_url = f"{base_url}/"
    make_qr(home_url, qr_dir / "home.png")
    qr_cards.append(f"""
<div class="qr-card glass">
  <h2>作品集首页</h2>
  <img src="home.png" alt="首页二维码">
  <div class="qr-url">{esc(home_url)}</div>
  <a class="pill" href="home.png" download="portfolio-home-qr.png">下载 PNG</a>
</div>""")

    for p in built_projects:
        slug = p["slug"]
        url = f"{base_url}/p/{slug}/"
        make_qr(url, qr_dir / f"{slug}.png")
        qr_cards.append(f"""
<div class="qr-card glass">
  <h2>{esc(p["title"])}</h2>
  <img src="{esc(slug)}.png" alt="{esc(p["title"])} 二维码">
  <div class="qr-url">{esc(url)}</div>
  <a class="pill" href="{esc(slug)}.png" download="{esc(slug)}-qr.png">下载 PNG</a>
</div>""")

    qr_body = f"""
<nav class="nav">
  <a class="pill" href="../">← 返回首页</a>
</nav>
<header class="hero-head">
  <p class="eyebrow">{esc(owner["name"])}</p>
  <h1 class="display-title">二维码中心</h1>
  <p class="display-sub">高清 PNG，可直接放入简历与答辩 PPT</p>
</header>
<section class="grid">{"".join(qr_cards)}</section>
"""
    (qr_dir / "index.html").write_text(page_shell(f'二维码中心 · {owner["name"]}', css, qr_body), encoding="utf-8")
    print(f"[done] Built {len(built_projects)} project(s) | theme={theme_name} | base_url={base_url} | out={out_dir}")


if __name__ == "__main__":
    main()
