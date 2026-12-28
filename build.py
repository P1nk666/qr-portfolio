#!/usr/bin/env python3
"""Generate mobile/WeChat-ready portfolio video pages & high-res resume QR codes.

Zero external CDN dependencies. Free static output ready for GitHub Pages / Cloudflare Pages.
"""
import argparse
import functools
import html
import http.server
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THEMES_DIR = ROOT / "themes"
DEFAULT_MAX_MB = 22.0
HDR_TRANSFERS = {"arib-std-b67", "smpte2084"}


def ensure_ffmpeg() -> None:
    missing = [tool for tool in ("ffmpeg", "ffprobe") if shutil.which(tool) is None]
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(
            f"Missing required tool(s): {joined}. Install via:\n"
            "  Ubuntu/Debian: sudo apt install -y ffmpeg\n"
            "  macOS:         brew install ffmpeg\n"
            "  Windows:       winget install Gyan.FFmpeg"
        )


def list_themes() -> list[str]:
    if not THEMES_DIR.is_dir():
        return []
    return sorted(p.stem for p in THEMES_DIR.glob("*.css"))


def load_theme_css(theme: str) -> str:
    candidate = Path(theme)
    if candidate.suffix == ".css" and candidate.is_file():
        return candidate.read_text(encoding="utf-8-sig")
    builtin = THEMES_DIR / f"{theme}.css"
    if builtin.is_file():
        return builtin.read_text(encoding="utf-8-sig")
    available = ", ".join(list_themes())
    raise FileNotFoundError(f"Theme {theme!r} not found. Built-in themes: {available} (or pass a .css file path).")


def ffmpeg_has_filter(name: str) -> bool:
    try:
        out = subprocess.check_output(
            ["ffmpeg", "-hide_banner", "-filters"],
            text=True, encoding="utf-8", errors="replace",
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return False
    return bool(re.search(rf"\b{re.escape(name)}\b", out))


def probe_video(video_path: Path) -> dict:
    ensure_ffmpeg()
    if not video_path.exists():
        raise FileNotFoundError(f"Source video not found: {video_path}")
    if not video_path.is_file():
        raise ValueError(f"Source video path is not a file: {video_path}")
    if video_path.stat().st_size == 0:
        raise ValueError(f"Source video is empty (0 bytes): {video_path}")

    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=codec_type,width,height,color_transfer:stream_disposition=attached_pic",
        "-of", "json",
        str(video_path),
    ]
    raw = subprocess.check_output(cmd, text=True, encoding="utf-8", errors="replace")
    data = json.loads(raw)
    streams = data.get("streams") or []
    vstreams = [
        s for s in streams
        if s.get("codec_type") == "video" and (s.get("disposition") or {}).get("attached_pic") != 1
    ]
    if not vstreams:
        raise ValueError(f"No video stream found in: {video_path}")

    v = vstreams[0]
    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    try:
        duration = max(0.5, float((data.get("format") or {}).get("duration") or 0))
    except (TypeError, ValueError):
        duration = 60.0

    return {
        "duration": duration,
        "width": int(v.get("width") or 0),
        "height": int(v.get("height") or 0),
        "has_audio": has_audio,
        "color_transfer": (v.get("color_transfer") or "").lower(),
    }


def transcode_video(
    src: Path,
    dst_mp4: Path,
    dst_jpg_stem: Path,
    max_mb: float,
    hdr_to_sdr: bool = False,
    poster_time: float | None = None,
    force: bool = False,
) -> dict:
    ensure_ffmpeg()
    info = probe_video(src)
    duration = info["duration"]
    has_audio = info["has_audio"]
    is_hdr = info["color_transfer"] in HDR_TRANSFERS

    need_mp4 = force or (not dst_mp4.exists()) or (src.stat().st_mtime > dst_mp4.stat().st_mtime)
    if need_mp4:
        max_total_kbps = int((max_mb * 8192) / max(duration, 1.0))
        audio_kbps = (96 if max_total_kbps < 800 else 128) if has_audio else 0
        video_kbps = max(250, min(3500, max_total_kbps - audio_kbps))

        # Fit inside 1280x1280 bounding box preserving aspect ratio; always force even dimensions for yuv420p.
        vf_parts = [
            "scale=w='trunc(if(gte(iw,ih),min(1280,iw),iw*min(1280,ih)/ih)/2)*2':"
            "h='trunc(if(gte(iw,ih),ih*min(1280,iw)/iw,min(1280,ih))/2)*2'",
            "setsar=1",
        ]
        color_flags: list[str] = []
        if hdr_to_sdr and is_hdr:
            if ffmpeg_has_filter("zscale") and ffmpeg_has_filter("tonemap"):
                vf_parts.append(
                    "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                    "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
                )
                color_flags = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
                print(f"[hdr->sdr] Applying Hable tone-mapping for {src.name} ({info['color_transfer']})")
            else:
                print(f"[warn] --hdr-to-sdr skipped for {src.name}: ffmpeg lacks zscale/tonemap filters", file=sys.stderr)

        print(
            f"[transcode] {src.name} ({duration:.1f}s, audio={'yes' if has_audio else 'no'}) "
            f"-> {dst_mp4.name} @ {video_kbps}k video + {audio_kbps}k audio"
        )
        tmp_mp4 = dst_mp4.with_suffix(".tmp.mp4")
        cmd = [
            "ffmpeg", "-y", "-nostdin", "-i", str(src),
            "-map", "0:V:0",
        ]
        if has_audio:
            cmd += ["-map", "0:a:0"]
        cmd += [
            "-sn", "-dn",
            "-vf", ",".join(vf_parts),
            "-r", "30",
            "-c:v", "libx264", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
            "-b:v", f"{video_kbps}k",
            "-maxrate", f"{int(video_kbps * 1.5)}k",
            "-bufsize", f"{int(video_kbps * 2)}k",
            *color_flags,
        ]
        if has_audio:
            cmd += ["-c:a", "aac", "-b:a", f"{audio_kbps}k", "-ac", "2", "-ar", "44100"]
        else:
            cmd += ["-an"]
        cmd += ["-movflags", "+faststart", str(tmp_mp4)]
        try:
            subprocess.run(cmd, check=True)
            tmp_mp4.replace(dst_mp4)
        finally:
            if tmp_mp4.exists():
                tmp_mp4.unlink()
    else:
        print(f"[skip] {dst_mp4.name} is up to date")

    out_info = probe_video(dst_mp4)
    dst_jpg = dst_jpg_stem.with_suffix(".jpg")
    need_jpg = force or (not dst_jpg.exists()) or (dst_mp4.stat().st_mtime > dst_jpg.stat().st_mtime)
    if need_jpg:
        tmp_jpg = dst_jpg.with_suffix(".tmp.jpg")
        try:
            if poster_time is not None:
                ts = max(0.0, min(float(poster_time), max(0.0, out_info["duration"] - 0.1)))
                cmd = [
                    "ffmpeg", "-y", "-nostdin", "-ss", f"{ts:.2f}", "-i", str(dst_mp4),
                    "-frames:v", "1", "-q:v", "3", str(tmp_jpg),
                ]
            else:
                # Skip fade-in black frames automatically using thumbnail filter; fall back to fixed timestamp.
                cmd = [
                    "ffmpeg", "-y", "-nostdin", "-i", str(dst_mp4),
                    "-vf", "thumbnail=30", "-frames:v", "1", "-q:v", "3", str(tmp_jpg),
                ]
            res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if res.returncode != 0 or not tmp_jpg.exists() or tmp_jpg.stat().st_size == 0:
                ts = min(1.5, out_info["duration"] * 0.15)
                fallback_cmd = [
                    "ffmpeg", "-y", "-nostdin", "-ss", f"{ts:.2f}", "-i", str(dst_mp4),
                    "-frames:v", "1", "-q:v", "3", str(tmp_jpg),
                ]
                subprocess.run(fallback_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            tmp_jpg.replace(dst_jpg)
        finally:
            if tmp_jpg.exists():
                tmp_jpg.unlink()
        print(f"[poster] {dst_jpg.name}")

    size_mb = dst_mp4.stat().st_size / (1024 * 1024)
    if size_mb > 100.0:
        print(f"[WARN] {dst_mp4.name} is {size_mb:.1f} MB (>100MB GitHub file limit!)", file=sys.stderr)
    elif size_mb > 25.0:
        print(f"[WARN] {dst_mp4.name} is {size_mb:.1f} MB (>25MB Cloudflare Pages limit)", file=sys.stderr)

    return {
        "width": out_info["width"],
        "height": out_info["height"],
        "is_portrait": out_info["height"] > out_info["width"],
        "size_mb": size_mb,
        "has_audio": out_info["has_audio"],
        "is_hdr_source": is_hdr,
    }


def make_qr(url: str, qr_dir: Path, stem: str) -> str:
    """Create a high-res QR PNG (requires Pillow) or fall back to pure-Python SVG."""
    try:
        import qrcode
    except ImportError as exc:
        raise RuntimeError(
            "Missing Python dependency 'qrcode'. Install via:\n"
            "  pip install -r requirements.txt\n"
            "  (or Ubuntu/Debian: sudo apt install -y python3-qrcode python3-pil)"
        ) from exc
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=3,
    )
    qr.add_data(url)
    qr.make(fit=True)
    try:
        import PIL  # noqa: F401
        filename = f"{stem}.png"
        img = qr.make_image(fill_color="#1d1d1f", back_color="#ffffff")
        img.save(qr_dir / filename)
        return filename
    except ImportError:
        from qrcode.image.svg import SvgPathImage
        filename = f"{stem}.svg"
        img = qr.make_image(image_factory=SvgPathImage)
        img.save(qr_dir / filename)
        return filename


def prune_stale_outputs(out_dir: Path, active_slugs: set[str]) -> None:
    p_root = out_dir / "p"
    if p_root.is_dir():
        for d in p_root.iterdir():
            if d.is_dir() and d.name not in active_slugs:
                shutil.rmtree(d)
                print(f"[prune] removed stale page: p/{d.name}/")

    media_dir = out_dir / "media"
    if media_dir.is_dir():
        for f in media_dir.iterdir():
            if not f.is_file():
                continue
            if f.name.endswith((".tmp.mp4", ".tmp.jpg")):
                f.unlink()
                print(f"[prune] removed stale temp media: media/{f.name}")
            elif f.suffix in {".mp4", ".jpg", ".jpeg", ".png"} and f.stem not in active_slugs:
                f.unlink()
                print(f"[prune] removed stale media: media/{f.name}")

    qr_dir = out_dir / "qr"
    if qr_dir.is_dir():
        for f in qr_dir.iterdir():
            if f.is_file() and f.suffix in {".png", ".svg"} and f.stem not in (active_slugs | {"home"}):
                f.unlink()
                print(f"[prune] removed stale qr: qr/{f.name}")


PLAY_SCRIPT = """
<script>
(function () {
  var video = document.getElementById('demo-video');
  var overlay = document.getElementById('glass-play');
  var fallback = document.getElementById('video-fallback');
  if (!video || !overlay) return;
  var showFallback = function () {
    overlay.classList.add('is-hidden');
    if (fallback) fallback.hidden = false;
  };
  overlay.addEventListener('click', function () {
    overlay.classList.add('is-hidden');
    var p = video.play();
    if (p && typeof p.catch === 'function') {
      p.catch(function () { overlay.classList.remove('is-hidden'); });
    }
  });
  video.addEventListener('play', function () { overlay.classList.add('is-hidden'); });
  video.addEventListener('ended', function () { overlay.classList.remove('is-hidden'); });
  video.addEventListener('error', showFallback);
  var src = video.querySelector('source');
  if (src) src.addEventListener('error', showFallback);
})();
</script>
"""

COPY_SCRIPT = """
<script>
(function () {
  var legacyCopy = function (text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
  };
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy') || '';
      var orig = btn.getAttribute('data-label') || btn.textContent;
      btn.setAttribute('data-label', orig);
      var done = function () {
        btn.textContent = '已复制 ✓';
        clearTimeout(btn._copyTimer);
        btn._copyTimer = setTimeout(function () { btn.textContent = orig; }, 1500);
      };
      if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
        navigator.clipboard.writeText(text).then(done, function () { legacyCopy(text); done(); });
      } else {
        legacyCopy(text);
        done();
      }
    });
  });
})();
</script>
"""


def esc(v: str) -> str:
    return html.escape(str(v or ""), quote=True)


def esc_multiline(v: str) -> str:
    return "<br>".join(esc(line) for line in str(v or "").splitlines())


def page_shell(
    title: str,
    css: str,
    body: str,
    description: str = "",
    og_image: str = "",
    extra_script: str = "",
) -> str:
    meta_desc = f'<meta name="description" content="{esc(description)}">\n<meta property="og:description" content="{esc(description)}">' if description else ""
    meta_img = f'<meta property="og:image" content="{esc(og_image)}">' if og_image else ""
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
{meta_desc}
{meta_img}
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


class RangeHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static files with HTTP 206 Byte-Range support for iOS/Safari/WeChat video seeking."""

    def send_head(self):
        self._range_remaining = None
        path = self.translate_path(self.path)
        if os.path.isdir(path) or not os.path.isfile(path):
            return super().send_head()

        range_header = self.headers.get("Range")
        if not range_header or not range_header.startswith("bytes="):
            return super().send_head()

        f = None
        try:
            file_size = os.path.getsize(path)
            range_spec = range_header.split("=", 1)[1].split(",", 1)[0].strip()
            if "-" not in range_spec:
                return super().send_head()
            start_s, end_s = range_spec.split("-", 1)
            start_s, end_s = start_s.strip(), end_s.strip()
            if not start_s and not end_s:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{file_size}")
                self.end_headers()
                return None
            if not start_s:
                suffix = int(end_s)
                if suffix <= 0 or file_size == 0:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.end_headers()
                    return None
                start = max(0, file_size - suffix)
                end = file_size - 1
            else:
                start = int(start_s)
                end = int(end_s) if end_s else file_size - 1
            if start >= file_size or start < 0 or end < start:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{file_size}")
                self.end_headers()
                return None
            end = min(end, file_size - 1)
            length = end - start + 1
            f = open(path, "rb")
            f.seek(start)
            ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
            self.send_response(206)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            self.send_header("Content-Length", str(length))
            self.end_headers()
            self._range_remaining = length
            return f
        except Exception:
            if f is not None:
                f.close()
            self._range_remaining = None
            return super().send_head()

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def copyfile(self, source, outputfile):
        remaining = getattr(self, "_range_remaining", None)
        if remaining is None:
            return super().copyfile(source, outputfile)
        self._range_remaining = None
        bufsize = 64 * 1024
        while remaining > 0:
            chunk = source.read(min(bufsize, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)


def serve_dir(directory: Path, port: int) -> None:
    handler = functools.partial(RangeHTTPRequestHandler, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"[serve] Previewing {directory} at http://127.0.0.1:{port}/ (HTTP 206 Range enabled, Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[serve] Stopped.")
    finally:
        server.server_close()


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Build mobile/WeChat-ready portfolio site & QR codes")
    parser.add_argument("--config", default="projects.json", help="Path to projects.json config file")
    parser.add_argument("--theme", help="Theme name from themes/ or path to a custom .css file")
    parser.add_argument("--base-url", help="Override owner.base_url (e.g. https://user.github.io)")
    parser.add_argument("--out", default="site", help="Output directory (default: site)")
    parser.add_argument("--max-mb", type=float, default=DEFAULT_MAX_MB, help="Target max video size in MB (default: 22)")
    parser.add_argument("--hdr-to-sdr", action="store_true", help="Tone-map HLG/PQ HDR videos to BT.709 SDR (if ffmpeg supports zscale/tonemap)")
    parser.add_argument("--force-transcode", action="store_true", help="Force re-transcoding all videos")
    parser.add_argument("--list-themes", action="store_true", help="List built-in reference themes and exit")
    parser.add_argument("--serve", nargs="?", const=8090, type=int, metavar="PORT", help="Serve output directory locally with HTTP 206 Range support (default port: 8090)")
    args = parser.parse_args()

    if args.list_themes:
        for t in list_themes():
            print(t)
        return

    if args.max_mb <= 0:
        raise ValueError(f"--max-mb must be greater than 0 (got {args.max_mb})")

    out_dir = Path(args.out).resolve()
    if out_dir == ROOT:
        raise ValueError(f"Refusing to write generated output into repository root: {out_dir} (use --out site or another subfolder)")

    if args.serve is not None and not Path(args.config).is_file() and (out_dir / "index.html").is_file():
        serve_dir(out_dir, args.serve)
        return

    cfg_path = Path(args.config).resolve()
    if not cfg_path.is_file():
        raise FileNotFoundError(f"Config not found: {cfg_path} (copy projects.example.json to projects.json first)")

    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    if not isinstance(cfg, dict):
        raise ValueError("Config root must be a JSON object")
    owner = cfg.get("owner")
    if not isinstance(owner, dict) or not isinstance(owner.get("name"), str) or not owner["name"].strip():
        raise ValueError("Config 'owner' must be an object with a non-empty string 'name'")

    raw_base_url = args.base_url if args.base_url is not None else owner.get("base_url")
    if not isinstance(raw_base_url, str) or not raw_base_url.strip().startswith(("http://", "https://")):
        raise ValueError(f"owner.base_url (or --base-url) must start with http:// or https:// (got {raw_base_url!r})")
    base_url = raw_base_url.strip().rstrip("/")
    if "<" in base_url or ">" in base_url:
        print(f"[warn] base_url still contains placeholder characters: {base_url}", file=sys.stderr)

    projects = cfg.get("projects")
    if not isinstance(projects, list) or not projects:
        raise ValueError("Config 'projects' must be a non-empty list")

    cfg_dir = cfg_path.parent
    theme_name = args.theme or cfg.get("theme") or "liquid-glass"
    css = load_theme_css(theme_name)

    media_dir = out_dir / "media"
    qr_dir = out_dir / "qr"
    out_dir.mkdir(parents=True, exist_ok=True)
    media_dir.mkdir(parents=True, exist_ok=True)
    qr_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / ".nojekyll").touch()

    active_slugs: set[str] = set()
    built_projects = []
    for i, proj in enumerate(projects):
        if not isinstance(proj, dict):
            raise ValueError(f"projects[{i}] must be a JSON object")
        slug = proj.get("slug")
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9-]+", slug):
            raise ValueError(f"Invalid slug at projects[{i}]: {slug!r} (use lowercase letters, digits, hyphens)")
        if slug in active_slugs:
            raise ValueError(f"Duplicate slug: {slug!r}")
        title = proj.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Project {slug!r} must have a non-empty string 'title'")
        metrics = proj.get("metrics")
        if metrics is not None and (not isinstance(metrics, list) or not all(isinstance(m, dict) for m in metrics)):
            raise ValueError(f"Project {slug!r} 'metrics' must be a list of objects")
        poster_time = proj.get("poster_time")
        if poster_time is not None and (isinstance(poster_time, bool) or not isinstance(poster_time, (int, float)) or poster_time < 0):
            raise ValueError(f"Project {slug!r} 'poster_time' must be a non-negative number (got {poster_time!r})")
        active_slugs.add(slug)

        src_raw = proj.get("source_video")
        video_meta = None
        if src_raw:
            src_path = Path(src_raw)
            if not src_path.is_absolute():
                src_path = cfg_dir / src_path
            dst_mp4 = media_dir / f"{slug}.mp4"
            dst_jpg_stem = media_dir / slug
            video_meta = transcode_video(
                src_path,
                dst_mp4,
                dst_jpg_stem,
                max_mb=args.max_mb,
                hdr_to_sdr=args.hdr_to_sdr,
                poster_time=poster_time,
                force=args.force_transcode,
            )
        built_projects.append({**proj, "_video": video_meta})

    prune_stale_outputs(out_dir, active_slugs)

    # Home page
    cards_html = []
    for p in built_projects:
        slug = p["slug"]
        thumb = ""
        if p["_video"]:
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

    home_eyebrow = f'<p class="eyebrow">{esc_multiline(owner["title"])}</p>' if owner.get("title") else ""
    home_sub = f'<p class="display-sub">{esc(owner["subtitle"])}</p>' if owner.get("subtitle") else ""
    grid_cls = "grid is-single" if len(built_projects) == 1 else "grid"
    home_body = f"""
<header class="hero-head">
  {home_eyebrow}
  <h1 class="display-title">{esc(owner["name"])}</h1>
  {home_sub}
</header>
<section class="{grid_cls}">{"".join(cards_html)}</section>
<footer class="foot"><a href="qr/">二维码中心</a></footer>
"""
    first_poster = f"{base_url}/media/{built_projects[0]['slug']}.jpg" if built_projects and built_projects[0]["_video"] else ""
    (out_dir / "index.html").write_text(
        page_shell(
            f'{owner["name"]} · 作品集',
            css,
            home_body,
            description=owner.get("subtitle") or owner.get("title", ""),
            og_image=first_poster,
        ),
        encoding="utf-8",
    )

    # Project detail pages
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
        if p["_video"]:
            stage_cls = "player-stage is-portrait" if p["_video"]["is_portrait"] else "player-stage"
            video_block = f"""
<section class="player-shell glass">
  <div class="{stage_cls}">
    <video id="demo-video" controls playsinline webkit-playsinline x5-playsinline x5-video-player-type="h5-page" preload="metadata" poster="../../media/{esc(slug)}.jpg">
      <source src="../../media/{esc(slug)}.mp4" type="video/mp4">
    </video>
    <button id="glass-play" class="glass-play" type="button" aria-label="播放演示视频">
      <span class="glass-play-btn">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.14v13.72a1 1 0 0 0 1.52.85l10.8-6.86a1 1 0 0 0 0-1.7L9.52 4.29A1 1 0 0 0 8 5.14z"/></svg>
      </span>
    </button>
  </div>
  <p id="video-fallback" class="video-fallback" hidden>当前浏览器无法内嵌播放，<a href="../../media/{esc(slug)}.mp4">点此直接打开视频</a></p>
</section>"""

        metrics_block = ""
        metrics = p.get("metrics") or []
        if metrics:
            cols = max(1, min(4, len(metrics)))
            tiles = "".join(
                f'<div class="metric glass"><div class="metric-val">{esc(m.get("value", ""))}</div><div class="metric-lbl">{esc(m.get("label", ""))}</div></div>'
                for m in metrics
            )
            metrics_block = f'<section class="metrics" style="--cols: {cols};">{tiles}</section>'

        summary_block = ""
        if p.get("summary"):
            summary_block = f"""
<section class="intro-card glass">
  <h2>项目简介</h2>
  <p>{esc(p["summary"])}</p>
</section>"""

        footer_text = p.get("footer") or owner["name"]
        page_title = f'{p["title"]} · {p.get("team") or owner["name"]}'
        og_img = f"{base_url}/media/{slug}.jpg" if p["_video"] else ""
        desc = p.get("subtitle") or p.get("summary", "")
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
            page_shell(page_title, css, detail_body, description=desc, og_image=og_img, extra_script=PLAY_SCRIPT if p["_video"] else ""),
            encoding="utf-8",
        )

    # QR center
    qr_cards = []
    home_url = f"{base_url}/"
    home_qr = make_qr(home_url, qr_dir, "home")
    qr_cards.append(f"""
<div class="qr-card glass">
  <h2>作品集首页</h2>
  <img src="{esc(home_qr)}" alt="首页二维码">
  <div class="qr-url">{esc(home_url)}</div>
  <div class="qr-actions">
    <a class="pill" href="{esc(home_qr)}" download="portfolio-home-qr{Path(home_qr).suffix}">下载二维码</a>
    <button class="pill" type="button" data-copy="{esc(home_url)}">复制链接</button>
  </div>
</div>""")

    for p in built_projects:
        slug = p["slug"]
        url = f"{base_url}/p/{slug}/"
        qr_file = make_qr(url, qr_dir, slug)
        qr_cards.append(f"""
<div class="qr-card glass">
  <h2>{esc(p["title"])}</h2>
  <img src="{esc(qr_file)}" alt="{esc(p["title"])} 二维码">
  <div class="qr-url">{esc(url)}</div>
  <div class="qr-actions">
    <a class="pill" href="{esc(qr_file)}" download="{esc(slug)}-qr{Path(qr_file).suffix}">下载二维码</a>
    <button class="pill" type="button" data-copy="{esc(url)}">复制链接</button>
  </div>
</div>""")

    qr_body = f"""
<nav class="nav">
  <a class="pill" href="../">← 返回首页</a>
</nav>
<header class="hero-head">
  <p class="eyebrow">{esc(owner["name"])}</p>
  <h1 class="display-title">二维码中心</h1>
  <p class="display-sub">高清二维码，可直接放入简历与答辩 PPT</p>
</header>
<section class="grid">{"".join(qr_cards)}</section>
"""
    (qr_dir / "index.html").write_text(
        page_shell(f'二维码中心 · {owner["name"]}', css, qr_body, extra_script=COPY_SCRIPT),
        encoding="utf-8",
    )
    print(f"[done] Built {len(built_projects)} project(s) | theme={theme_name} | base_url={base_url} | out={out_dir}")

    if args.serve is not None:
        serve_dir(out_dir, args.serve)


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"[error] {exc}", file=sys.stderr)
        sys.exit(1)
