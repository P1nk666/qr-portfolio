#!/usr/bin/env python3
"""Generate mobile/WeChat-ready portfolio video pages & high-res resume QR codes.

Zero external CDN dependencies. Free static output ready for GitHub Pages / Cloudflare Pages.
"""
from __future__ import annotations

import argparse
import functools
import html
import http.server
import io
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

I18N = {
    "zh-CN": {
        "label": "简体中文",
        "portfolio": "作品集",
        "qr_center": "二维码中心",
        "qr_sub": "高清二维码，可直接放入简历与答辩 PPT",
        "home_qr": "作品集首页",
        "all_projects": "全部项目",
        "back_home": "返回首页",
        "overview": "项目简介",
        "play_label": "播放演示视频",
        "fallback_prefix": "当前浏览器无法内嵌播放，",
        "fallback_link": "点此直接打开视频",
        "download_qr": "下载二维码",
        "copy_link": "复制链接",
        "copied": "已复制 ✓",
    },
    "zh-TW": {
        "label": "繁體中文",
        "portfolio": "作品集",
        "qr_center": "二維碼中心",
        "qr_sub": "高解析度二維碼，可直接放入履歷與簡報 PPT",
        "home_qr": "作品集首頁",
        "all_projects": "全部專案",
        "back_home": "返回首頁",
        "overview": "專案簡介",
        "play_label": "播放示範影片",
        "fallback_prefix": "目前瀏覽器無法內嵌播放，",
        "fallback_link": "點此直接開啟影片",
        "download_qr": "下載二維碼",
        "copy_link": "複製連結",
        "copied": "已複製 ✓",
    },
    "en": {
        "label": "English",
        "portfolio": "Portfolio",
        "qr_center": "QR Center",
        "qr_sub": "High-res QR codes ready for resumes and slide decks",
        "home_qr": "Portfolio Home",
        "all_projects": "All Projects",
        "back_home": "Back Home",
        "overview": "Overview",
        "play_label": "Play demo video",
        "fallback_prefix": "Inline playback unavailable. ",
        "fallback_link": "Open video directly",
        "download_qr": "Download QR",
        "copy_link": "Copy Link",
        "copied": "Copied ✓",
    },
    "ja": {
        "label": "日本語",
        "portfolio": "ポートフォリオ",
        "qr_center": "QRセンター",
        "qr_sub": "履歴書やスライドにすぐ使える高解像度QRコード",
        "home_qr": "ホーム",
        "all_projects": "すべて",
        "back_home": "ホームへ",
        "overview": "概要",
        "play_label": "デモ動画を再生",
        "fallback_prefix": "埋め込み再生に対応していません。",
        "fallback_link": "動画を直接開く",
        "download_qr": "QRを保存",
        "copy_link": "リンクをコピー",
        "copied": "コピー済み ✓",
    },
    "ko": {
        "label": "한국어",
        "portfolio": "포트폴리오",
        "qr_center": "QR 센터",
        "qr_sub": "이력서와 발표 자료에 바로 넣을 수 있는 고해상도 QR 코드",
        "home_qr": "홈",
        "all_projects": "전체 프로젝트",
        "back_home": "홈으로",
        "overview": "프로젝트 소개",
        "play_label": "데모 영상 재생",
        "fallback_prefix": "브라우저에서 바로 재생할 수 없습니다. ",
        "fallback_link": "영상 직접 열기",
        "download_qr": "QR 저장",
        "copy_link": "링크 복사",
        "copied": "복사됨 ✓",
    },
    "es": {
        "label": "Español",
        "portfolio": "Portafolio",
        "qr_center": "Centro QR",
        "qr_sub": "Códigos QR en alta resolución listos para tu CV y presentaciones",
        "home_qr": "Inicio",
        "all_projects": "Proyectos",
        "back_home": "Volver",
        "overview": "Resumen",
        "play_label": "Reproducir video demo",
        "fallback_prefix": "Reproducción integrada no disponible. ",
        "fallback_link": "Abrir video directamente",
        "download_qr": "Descargar QR",
        "copy_link": "Copiar enlace",
        "copied": "Copiado ✓",
    },
    "fr": {
        "label": "Français",
        "portfolio": "Portfolio",
        "qr_center": "Centre QR",
        "qr_sub": "Codes QR haute résolution prêts pour votre CV et vos slides",
        "home_qr": "Accueil",
        "all_projects": "Projets",
        "back_home": "Retour",
        "overview": "Présentation",
        "play_label": "Lire la vidéo démo",
        "fallback_prefix": "Lecture intégrée indisponible. ",
        "fallback_link": "Ouvrir la vidéo",
        "download_qr": "Télécharger QR",
        "copy_link": "Copier le lien",
        "copied": "Copié ✓",
    },
    "de": {
        "label": "Deutsch",
        "portfolio": "Portfolio",
        "qr_center": "QR-Zentrum",
        "qr_sub": "Hochauflösende QR-Codes für Lebenslauf und Präsentationen",
        "home_qr": "Startseite",
        "all_projects": "Projekte",
        "back_home": "Zurück",
        "overview": "Überblick",
        "play_label": "Demovideo abspielen",
        "fallback_prefix": "Direktwiedergabe nicht möglich. ",
        "fallback_link": "Video direkt öffnen",
        "download_qr": "QR laden",
        "copy_link": "Link kopieren",
        "copied": "Kopiert ✓",
    },
    "pt": {
        "label": "Português",
        "portfolio": "Portfólio",
        "qr_center": "Central QR",
        "qr_sub": "Códigos QR em alta resolução prontos para currículo e slides",
        "home_qr": "Início",
        "all_projects": "Projetos",
        "back_home": "Voltar",
        "overview": "Resumo",
        "play_label": "Reproduzir vídeo demo",
        "fallback_prefix": "Reprodução integrada indisponível. ",
        "fallback_link": "Abrir vídeo diretamente",
        "download_qr": "Baixar QR",
        "copy_link": "Copiar link",
        "copied": "Copiado ✓",
    },
    "ru": {
        "label": "Русский",
        "portfolio": "Портфолио",
        "qr_center": "QR-центр",
        "qr_sub": "QR-коды высокого разрешения для резюме и презентаций",
        "home_qr": "Главная",
        "all_projects": "Проекты",
        "back_home": "Назад",
        "overview": "О проекте",
        "play_label": "Воспроизвести демо-видео",
        "fallback_prefix": "Встроенное воспроизведение недоступно. ",
        "fallback_link": "Открыть видео напрямую",
        "download_qr": "Скачать QR",
        "copy_link": "Копировать ссылку",
        "copied": "Скопировано ✓",
    },
    "ar": {
        "label": "العربية",
        "portfolio": "معرض الأعمال",
        "qr_center": "مركز QR",
        "qr_sub": "رموز QR عالية الدقة جاهزة للسيرة الذاتية والعروض التقديمية",
        "home_qr": "الرئيسية",
        "all_projects": "المشاريع",
        "back_home": "رجوع",
        "overview": "نبذة",
        "play_label": "تشغيل الفيديو التجريبي",
        "fallback_prefix": "التشغيل المدمج غير متاح. ",
        "fallback_link": "افتح الفيديو مباشرة",
        "download_qr": "تحميل QR",
        "copy_link": "نسخ الرابط",
        "copied": "تم النسخ ✓",
    },
}

RTL_LANGS = {"ar"}

LANG_ALIASES = {
    "zh": "zh-CN",
    "zh-cn": "zh-CN",
    "zh-sg": "zh-CN",
    "zh-hans": "zh-CN",
    "zh-tw": "zh-TW",
    "zh-hk": "zh-TW",
    "zh-mo": "zh-TW",
    "zh-hant": "zh-TW",
    "en": "en",
    "en-us": "en",
    "en-gb": "en",
    "ja": "ja",
    "ja-jp": "ja",
    "jp": "ja",
    "ko": "ko",
    "ko-kr": "ko",
    "kr": "ko",
    "es": "es",
    "es-es": "es",
    "es-mx": "es",
    "fr": "fr",
    "fr-fr": "fr",
    "de": "de",
    "de-de": "de",
    "pt": "pt",
    "pt-br": "pt",
    "pt-pt": "pt",
    "ru": "ru",
    "ru-ru": "ru",
    "ar": "ar",
    "ar-sa": "ar",
    "ar-ae": "ar",
    "ar-eg": "ar",
}


def normalize_lang(code: str | None, allow_auto: bool = False) -> str:
    if code is None:
        return "zh-CN"
    if not isinstance(code, str) or not code.strip():
        raise ValueError(f"Invalid language code: {code!r} (supported: {', '.join(I18N)})")
    key = code.strip().lower().replace("_", "-")
    if allow_auto and key == "auto":
        return "auto"
    if key in LANG_ALIASES:
        return LANG_ALIASES[key]
    for supported in I18N:
        if supported.lower() == key:
            return supported
    hint = ", auto" if allow_auto else ""
    raise ValueError(f"Unsupported language {code!r}. Supported: {', '.join(I18N)}{hint}")


def normalize_i18n_map(raw: object, label: str) -> dict[str, dict]:
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ValueError(f"{label} must be a JSON object mapping language codes to objects")
    out: dict[str, dict] = {}
    for k, v in raw.items():
        if not isinstance(v, dict):
            raise ValueError(f"{label}[{k!r}] must be a JSON object")
        out[normalize_lang(k)] = v
    return out


def safe_json_for_script(obj: object) -> str:
    return (
        json.dumps(obj, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def build_lang_select(default_lang: str) -> str:
    opts = "".join(
        f'<option value="{esc(code)}"{" selected" if code == default_lang else ""}>{esc(meta["label"])}</option>'
        for code, meta in I18N.items()
    )
    return f'<select class="lang-select" aria-label="Language">{opts}</select>'


def build_i18n_script(
    default_lang: str,
    content_i18n: dict[str, dict[str, str]],
    title_i18n: dict[str, str],
    auto_detect: bool = False,
) -> str:
    payload = safe_json_for_script({
        "defaultLang": default_lang,
        "ui": I18N,
        "aliases": LANG_ALIASES,
        "rtl": sorted(RTL_LANGS),
        "autoDetect": auto_detect,
        "content": content_i18n,
        "titles": title_i18n,
    })
    return f"""
<script>
(function () {{
  var DATA = {payload};
  var STORAGE_KEY = 'qr_portfolio_lang';
  var normalize = function (raw) {{
    if (!raw) return null;
    var k = String(raw).trim().toLowerCase().replace(/_/g, '-');
    if (DATA.aliases[k]) return DATA.aliases[k];
    var keys = Object.keys(DATA.ui);
    for (var i = 0; i < keys.length; i++) {{
      if (keys[i].toLowerCase() === k) return keys[i];
    }}
    return null;
  }};
  var detectBrowserLang = function () {{
    var list = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language];
    for (var i = 0; i < list.length; i++) {{
      var raw = list[i];
      if (!raw) continue;
      var exact = normalize(raw);
      if (exact) return exact;
      var primary = normalize(String(raw).split(/[-_]/)[0]);
      if (primary) return primary;
    }}
    return null;
  }};
  var setMultiline = function (el, text) {{
    while (el.firstChild) el.removeChild(el.firstChild);
    var lines = String(text).split(/\\r?\\n/);
    lines.forEach(function (line, idx) {{
      if (idx > 0) el.appendChild(document.createElement('br'));
      el.appendChild(document.createTextNode(line));
    }});
  }};
  var defaults = {{}};
  document.querySelectorAll('[data-content-key]').forEach(function (el) {{
    var k = el.getAttribute('data-content-key');
    defaults[k] = el.hasAttribute('data-multiline')
      ? Array.prototype.map.call(el.childNodes, function (n) {{
          return n.nodeName === 'BR' ? '\\n' : n.textContent;
        }}).join('')
      : el.textContent;
  }});
  var apply = function (lang) {{
    var code = normalize(lang) || DATA.defaultLang;
    var dict = DATA.ui[code] || DATA.ui[DATA.defaultLang];
    var cMap = DATA.content[code] || {{}};
    document.documentElement.lang = code;
    document.documentElement.dir = (DATA.rtl.indexOf(code) !== -1 ? 'rtl' : 'ltr');
    window.__QR_I18N_COPIED__ = dict.copied;
    if (DATA.titles && DATA.titles[code]) {{
      document.title = DATA.titles[code];
    }}
    document.querySelectorAll('[data-i18n]').forEach(function (el) {{
      var key = el.getAttribute('data-i18n');
      if (dict[key] !== undefined) el.textContent = dict[key];
    }});
    document.querySelectorAll('[data-i18n-aria]').forEach(function (el) {{
      var key = el.getAttribute('data-i18n-aria');
      if (dict[key] !== undefined) el.setAttribute('aria-label', dict[key]);
    }});
    document.querySelectorAll('[data-copy]').forEach(function (btn) {{
      btn.setAttribute('data-label', dict.copy_link);
      if (!btn.dataset.isCopied) btn.textContent = dict.copy_link;
    }});
    document.querySelectorAll('[data-content-key]').forEach(function (el) {{
      var k = el.getAttribute('data-content-key');
      var val = Object.prototype.hasOwnProperty.call(cMap, k) ? cMap[k] : defaults[k];
      if (val === undefined) return;
      if (el.hasAttribute('data-multiline')) setMultiline(el, val);
      else el.textContent = val;
    }});
    document.querySelectorAll('.lang-select').forEach(function (sel) {{
      if (sel.value !== code) sel.value = code;
    }});
  }};
  var queryLang = null;
  try {{
    var params = new URLSearchParams(window.location.search);
    queryLang = normalize(params.get('lang'));
  }} catch (e) {{}}
  var savedLang = null;
  try {{
    savedLang = normalize(window.localStorage.getItem(STORAGE_KEY));
  }} catch (e) {{}}
  var browserLang = detectBrowserLang();
  var autoPick = (browserLang && (DATA.autoDetect || (DATA.content[browserLang] && Object.keys(DATA.content[browserLang]).length > 0)))
    ? browserLang
    : null;
  var initial = queryLang || savedLang || autoPick || normalize(document.documentElement.lang) || DATA.defaultLang;
  apply(initial);
  document.querySelectorAll('.lang-select').forEach(function (sel) {{
    sel.addEventListener('change', function () {{
      var next = normalize(sel.value) || DATA.defaultLang;
      try {{ window.localStorage.setItem(STORAGE_KEY, next); }} catch (e) {{}}
      apply(next);
    }});
  }});
}})();
</script>
"""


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


def save_qr_svg(qr, out_path: Path) -> None:
    """Save a QR SVG with an explicit white background so it stays scannable in dark mode."""
    from qrcode.image.svg import SvgPathImage
    img = qr.make_image(image_factory=SvgPathImage)
    buf = io.BytesIO()
    img.save(buf)
    svg = buf.getvalue().decode("utf-8")
    if 'fill="#ffffff"' not in svg and "<path " in svg:
        svg = svg.replace("<path ", '<rect width="100%" height="100%" fill="#ffffff"/><path ', 1)
    out_path.write_text(svg, encoding="utf-8")


def make_qr(url: str, qr_dir: Path, stem: str) -> str:
    """Create a high-res QR PNG (requires Pillow) or fall back to pure-Python white-backed SVG."""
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
        filename = f"{stem}.svg"
        save_qr_svg(qr, qr_dir / filename)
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
      var done = function () {
        btn.dataset.isCopied = '1';
        btn.textContent = window.__QR_I18N_COPIED__ || '已复制 ✓';
        clearTimeout(btn._copyTimer);
        btn._copyTimer = setTimeout(function () {
          delete btn.dataset.isCopied;
          btn.textContent = btn.getAttribute('data-label') || btn.textContent;
        }, 1500);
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


FAVICON_DATA_URI = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='16' fill='%230071e3'/%3E"
    "%3Cpath d='M26 20l20 12-20 12z' fill='%23ffffff'/%3E"
    "%3C/svg%3E"
)


def page_shell(
    title: str,
    css: str,
    body: str,
    description: str = "",
    og_image: str = "",
    extra_script: str = "",
    lang: str = "zh-CN",
    url: str = "",
) -> str:
    page_dir = "rtl" if lang in RTL_LANGS else "ltr"
    meta_desc = (
        f'<meta name="description" content="{esc(description)}">\n'
        f'<meta property="og:description" content="{esc(description)}">\n'
        f'<meta name="twitter:description" content="{esc(description)}">'
        if description else ""
    )
    meta_img = (
        f'<meta property="og:image" content="{esc(og_image)}">\n'
        f'<meta name="twitter:image" content="{esc(og_image)}">'
        if og_image else ""
    )
    meta_url = f'<meta property="og:url" content="{esc(url)}">' if url else ""
    tw_card = "summary_large_image" if og_image else "summary"
    return f"""<!DOCTYPE html>
<html lang="{esc(lang)}" dir="{page_dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
{meta_url}
<meta name="twitter:card" content="{tw_card}">
<meta name="twitter:title" content="{esc(title)}">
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
    parser.add_argument("--lang", help=f"Default UI language ({', '.join(I18N)}, or 'auto')")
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
    lang_setting = normalize_lang(args.lang if args.lang is not None else cfg.get("lang"), allow_auto=True)
    auto_detect = (lang_setting == "auto")
    default_lang = "en" if auto_detect else lang_setting
    t = I18N[default_lang]
    owner_i18n = normalize_i18n_map(owner.get("i18n"), "owner.i18n")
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
        proj_i18n = normalize_i18n_map(proj.get("i18n"), f"projects[{i}].i18n")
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
        built_projects.append({**proj, "_video": video_meta, "_i18n": proj_i18n})

    prune_stale_outputs(out_dir, active_slugs)
    lang_select = build_lang_select(default_lang)

    # Home page
    cards_html = []
    home_content_i18n: dict[str, dict[str, str]] = {}
    for code, ov in owner_i18n.items():
        slot = home_content_i18n.setdefault(code, {})
        for field in ("title", "name", "subtitle"):
            if isinstance(ov.get(field), str):
                slot[f"owner.{field}"] = ov[field]

    for p in built_projects:
        slug = p["slug"]
        thumb = ""
        if p["_video"]:
            thumb = f'<div class="card-thumb-wrap"><img class="card-thumb" src="media/{esc(slug)}.jpg" alt="{esc(p["title"])}"></div>'
        eyebrow = f'<p class="card-eyebrow" data-content-key="card:{esc(slug)}:eyebrow" data-multiline>{esc_multiline(p["eyebrow"])}</p>' if p.get("eyebrow") else ""
        sub_text = p.get("subtitle") or p.get("summary", "")
        cards_html.append(f"""
<a class="card glass" href="p/{esc(slug)}/">
  {thumb}
  <div class="card-body">
    {eyebrow}
    <h2 data-content-key="card:{esc(slug)}:title">{esc(p["title"])}</h2>
    <p data-content-key="card:{esc(slug)}:sub">{esc(sub_text)}</p>
  </div>
</a>""")
        for code, ov in p["_i18n"].items():
            slot = home_content_i18n.setdefault(code, {})
            if isinstance(ov.get("eyebrow"), str):
                slot[f"card:{slug}:eyebrow"] = ov["eyebrow"]
            if isinstance(ov.get("title"), str):
                slot[f"card:{slug}:title"] = ov["title"]
            if isinstance(ov.get("subtitle"), str):
                slot[f"card:{slug}:sub"] = ov["subtitle"]
            elif isinstance(ov.get("summary"), str):
                slot[f"card:{slug}:sub"] = ov["summary"]

    home_titles = {
        code: f'{(owner_i18n.get(code) or {}).get("name") or owner["name"]} · {meta["portfolio"]}'
        for code, meta in I18N.items()
    }
    home_eyebrow = f'<p class="eyebrow" data-content-key="owner.title" data-multiline>{esc_multiline(owner["title"])}</p>' if owner.get("title") else ""
    home_sub = f'<p class="display-sub" data-content-key="owner.subtitle">{esc(owner["subtitle"])}</p>' if owner.get("subtitle") else ""
    grid_cls = "grid is-single" if len(built_projects) == 1 else "grid"
    home_body = f"""
<header class="hero-head">
  {home_eyebrow}
  <h1 class="display-title" data-content-key="owner.name">{esc(owner["name"])}</h1>
  {home_sub}
</header>
<section class="{grid_cls}">{"".join(cards_html)}</section>
<footer class="foot"><a href="qr/" data-i18n="qr_center">{esc(t["qr_center"])}</a><span class="foot-sep" aria-hidden="true">·</span>{lang_select}</footer>
"""
    first_poster = f"{base_url}/media/{built_projects[0]['slug']}.jpg" if built_projects and built_projects[0]["_video"] else ""
    (out_dir / "index.html").write_text(
        page_shell(
            home_titles[default_lang],
            css,
            home_body,
            description=owner.get("subtitle") or owner.get("title", ""),
            og_image=first_poster,
            extra_script=build_i18n_script(default_lang, home_content_i18n, home_titles, auto_detect=auto_detect),
            lang=default_lang,
            url=f"{base_url}/",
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
            nxt_title = esc(nxt["title"])
            nav_html = f"""
<nav class="nav">
  <a class="pill" href="../../"><span class="nav-arrow" aria-hidden="true">←</span> <span data-i18n="all_projects">{esc(t["all_projects"])}</span></a>
  <a class="pill" href="../{esc(nxt["slug"])}/"><span data-content-key="next:title">{nxt_title}</span> <span class="nav-arrow" aria-hidden="true">→</span></a>
</nav>"""

        eyebrow = f'<p class="eyebrow" data-content-key="eyebrow" data-multiline>{esc_multiline(p["eyebrow"])}</p>' if p.get("eyebrow") else ""
        subtitle = f'<p class="display-sub" data-content-key="subtitle">{esc(p["subtitle"])}</p>' if p.get("subtitle") else ""

        video_block = ""
        if p["_video"]:
            stage_cls = "player-stage is-portrait" if p["_video"]["is_portrait"] else "player-stage"
            video_block = f"""
<section class="player-shell glass">
  <div class="{stage_cls}">
    <video id="demo-video" controls playsinline webkit-playsinline x5-playsinline x5-video-player-type="h5-page" preload="metadata" poster="../../media/{esc(slug)}.jpg">
      <source src="../../media/{esc(slug)}.mp4" type="video/mp4">
    </video>
    <button id="glass-play" class="glass-play" type="button" aria-label="{esc(t["play_label"])}" data-i18n-aria="play_label">
      <span class="glass-play-btn">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.14v13.72a1 1 0 0 0 1.52.85l10.8-6.86a1 1 0 0 0 0-1.7L9.52 4.29A1 1 0 0 0 8 5.14z"/></svg>
      </span>
    </button>
  </div>
  <p id="video-fallback" class="video-fallback" hidden><span data-i18n="fallback_prefix">{esc(t["fallback_prefix"])}</span><a href="../../media/{esc(slug)}.mp4" data-i18n="fallback_link">{esc(t["fallback_link"])}</a></p>
</section>"""

        metrics_block = ""
        metrics = p.get("metrics") or []
        if metrics:
            cols = max(1, min(4, len(metrics)))
            tiles = "".join(
                f'<div class="metric glass"><div class="metric-val" data-content-key="metric:{mi}:value">{esc(m.get("value", ""))}</div><div class="metric-lbl" data-content-key="metric:{mi}:label">{esc(m.get("label", ""))}</div></div>'
                for mi, m in enumerate(metrics)
            )
            metrics_block = f'<section class="metrics" style="--cols: {cols};">{tiles}</section>'

        summary_block = ""
        if p.get("summary"):
            summary_block = f"""
<section class="intro-card glass">
  <h2 data-i18n="overview">{esc(t["overview"])}</h2>
  <p data-content-key="summary">{esc(p["summary"])}</p>
</section>"""

        footer_text = p.get("footer") or owner["name"]
        detail_content_i18n: dict[str, dict[str, str]] = {}
        for code, ov in p["_i18n"].items():
            slot = detail_content_i18n.setdefault(code, {})
            for field in ("eyebrow", "title", "subtitle", "summary", "footer"):
                if isinstance(ov.get(field), str):
                    slot[field] = ov[field]
            ov_metrics = ov.get("metrics")
            if isinstance(ov_metrics, list):
                for mi, m in enumerate(ov_metrics):
                    if isinstance(m, dict):
                        if isinstance(m.get("value"), str):
                            slot[f"metric:{mi}:value"] = m["value"]
                        if isinstance(m.get("label"), str):
                            slot[f"metric:{mi}:label"] = m["label"]
        if len(built_projects) > 1:
            nxt = built_projects[(idx + 1) % len(built_projects)]
            for code, ov in nxt["_i18n"].items():
                if isinstance(ov.get("title"), str):
                    detail_content_i18n.setdefault(code, {})["next:title"] = ov["title"]

        detail_titles = {
            code: f'{(p["_i18n"].get(code) or {}).get("title") or p["title"]} · {(p["_i18n"].get(code) or {}).get("team") or p.get("team") or (owner_i18n.get(code) or {}).get("name") or owner["name"]}'
            for code in I18N
        }
        og_img = f"{base_url}/media/{slug}.jpg" if p["_video"] else ""
        desc = p.get("subtitle") or p.get("summary", "")
        detail_body = f"""
{nav_html}
<header class="hero-head">
  {eyebrow}
  <h1 class="display-title" data-content-key="title">{esc(p["title"])}</h1>
  {subtitle}
</header>
{video_block}
{metrics_block}
{summary_block}
<footer class="foot"><span data-content-key="footer">{esc(footer_text)}</span><span class="foot-sep" aria-hidden="true">·</span>{lang_select}</footer>
"""
        scripts = (PLAY_SCRIPT if p["_video"] else "") + build_i18n_script(default_lang, detail_content_i18n, detail_titles, auto_detect=auto_detect)
        (p_dir / "index.html").write_text(
            page_shell(
                detail_titles[default_lang],
                css,
                detail_body,
                description=desc,
                og_image=og_img,
                extra_script=scripts,
                lang=default_lang,
                url=f"{base_url}/p/{slug}/",
            ),
            encoding="utf-8",
        )

    # QR center
    qr_cards = []
    qr_content_i18n: dict[str, dict[str, str]] = {}
    for code, ov in owner_i18n.items():
        if isinstance(ov.get("name"), str):
            qr_content_i18n.setdefault(code, {})["owner.name"] = ov["name"]

    home_url = f"{base_url}/"
    home_qr = make_qr(home_url, qr_dir, "home")
    qr_cards.append(f"""
<div class="qr-card glass">
  <h2 data-i18n="home_qr">{esc(t["home_qr"])}</h2>
  <img src="{esc(home_qr)}" alt="{esc(t["home_qr"])}">
  <div class="qr-url">{esc(home_url)}</div>
  <div class="qr-actions">
    <a class="pill" href="{esc(home_qr)}" download="portfolio-home-qr{Path(home_qr).suffix}" data-i18n="download_qr">{esc(t["download_qr"])}</a>
    <button class="pill" type="button" data-copy="{esc(home_url)}" data-label="{esc(t["copy_link"])}" data-i18n="copy_link">{esc(t["copy_link"])}</button>
  </div>
</div>""")

    for p in built_projects:
        slug = p["slug"]
        url = f"{base_url}/p/{slug}/"
        qr_file = make_qr(url, qr_dir, slug)
        qr_cards.append(f"""
<div class="qr-card glass">
  <h2 data-content-key="qr:{esc(slug)}:title">{esc(p["title"])}</h2>
  <img src="{esc(qr_file)}" alt="{esc(p["title"])}">
  <div class="qr-url">{esc(url)}</div>
  <div class="qr-actions">
    <a class="pill" href="{esc(qr_file)}" download="{esc(slug)}-qr{Path(qr_file).suffix}" data-i18n="download_qr">{esc(t["download_qr"])}</a>
    <button class="pill" type="button" data-copy="{esc(url)}" data-label="{esc(t["copy_link"])}" data-i18n="copy_link">{esc(t["copy_link"])}</button>
  </div>
</div>""")
        for code, ov in p["_i18n"].items():
            if isinstance(ov.get("title"), str):
                qr_content_i18n.setdefault(code, {})[f"qr:{slug}:title"] = ov["title"]

    qr_titles = {
        code: f'{meta["qr_center"]} · {(owner_i18n.get(code) or {}).get("name") or owner["name"]}'
        for code, meta in I18N.items()
    }
    qr_body = f"""
<nav class="nav">
  <a class="pill" href="../"><span class="nav-arrow" aria-hidden="true">←</span> <span data-i18n="back_home">{esc(t["back_home"])}</span></a>
</nav>
<header class="hero-head">
  <p class="eyebrow" data-content-key="owner.name">{esc(owner["name"])}</p>
  <h1 class="display-title" data-i18n="qr_center">{esc(t["qr_center"])}</h1>
  <p class="display-sub" data-i18n="qr_sub">{esc(t["qr_sub"])}</p>
</header>
<section class="grid">{"".join(qr_cards)}</section>
<footer class="foot">{lang_select}</footer>
"""
    (qr_dir / "index.html").write_text(
        page_shell(
            qr_titles[default_lang],
            css,
            qr_body,
            extra_script=build_i18n_script(default_lang, qr_content_i18n, qr_titles, auto_detect=auto_detect) + COPY_SCRIPT,
            lang=default_lang,
            url=f"{base_url}/qr/",
        ),
        encoding="utf-8",
    )
    print(f"[done] Built {len(built_projects)} project(s) | theme={theme_name} | lang={lang_setting} | base_url={base_url} | out={out_dir}")

    if args.serve is not None:
        serve_dir(out_dir, args.serve)


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"[error] {exc}", file=sys.stderr)
        sys.exit(1)
