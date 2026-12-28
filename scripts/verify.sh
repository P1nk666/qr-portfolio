#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
SERVER_PID=""
cleanup() {
  if [ -n "$SERVER_PID" ] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null || true
    wait "$SERVER_PID" 2>/dev/null || true
  fi
  rm -rf "$TMP"
}
trap cleanup EXIT

echo "=== 1. Generate synthetic test media ==="
# Landscape video with audio
ffmpeg -y -nostdin -f lavfi -i "testsrc2=size=1280x720:rate=30:duration=3" \
  -f lavfi -i "sine=frequency=440:duration=3" \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest \
  "$TMP/demo.mp4" >/dev/null 2>&1

# Odd-dimension portrait silent video (no audio track, yuv444p allows odd dimensions!) + fade-in from black
ffmpeg -y -nostdin -f lavfi -i "color=c=black:s=721x1281:d=0.4:r=60" \
  -f lavfi -i "testsrc2=size=721x1281:rate=60:duration=2" \
  -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv444p" \
  -c:v libx264 -pix_fmt yuv444p -an \
  "$TMP/测试 演示 视频.mov" >/dev/null 2>&1

cat > "$TMP/projects.json" <<'EOF'
{
  "owner": {
    "name": "Demo Author",
    "title": "Project Showcase",
    "subtitle": "Scan to watch live demo",
    "base_url": "https://example.github.io"
  },
  "projects": [
    {
      "slug": "demo-bot",
      "eyebrow": "2026 National Engineering Contest\nRobotics Track",
      "title": "Demo Robot",
      "subtitle": "Autonomous sorting gantry prototype",
      "summary": "A concise demonstration project used by scripts/verify.sh to confirm H.264 transcoding, poster extraction, single-screen HTML rendering, and QR code generation.",
      "metrics": [
        { "value": "±1 mm", "label": "Accuracy" },
        { "value": "1200 g", "label": "Payload" },
        { "value": "12.5 kg", "label": "Weight" },
        { "value": "200 Hz", "label": "Control" }
      ],
      "team": "Demo Team",
      "footer": "Demo Team · Demo University",
      "source_video": "demo.mp4"
    }
  ]
}
EOF

echo "=== 2. Test all built-in themes ==="
THEMES="$(python3 "$ROOT/build.py" --list-themes)"
test -n "$THEMES"

for theme in $THEMES; do
  OUT="$TMP/site-$theme"
  echo "--- theme: $theme ---"
  python3 "$ROOT/build.py" --config "$TMP/projects.json" --theme "$theme" --out "$OUT"

  test -f "$OUT/.nojekyll"
  test -f "$OUT/index.html"
  test -f "$OUT/p/demo-bot/index.html"
  test -f "$OUT/qr/index.html"
  test -f "$OUT/media/demo-bot.jpg"
  test -f "$OUT/media/demo-bot.mp4"
  ls "$OUT/qr/home."* "$OUT/qr/demo-bot."* >/dev/null

  grep -q '2026 National Engineering Contest<br>Robotics Track' "$OUT/p/demo-bot/index.html"
  grep -q 'Demo Team · Demo University' "$OUT/p/demo-bot/index.html"
  grep -q "Reference Theme: $theme" "$OUT/p/demo-bot/index.html"
  grep -q 'x5-playsinline' "$OUT/p/demo-bot/index.html"
  grep -q "querySelector('source')" "$OUT/p/demo-bot/index.html"
  grep -q 'og:image' "$OUT/p/demo-bot/index.html"
  grep -q 'object-fit: contain' "$OUT/p/demo-bot/index.html"
  grep -q -- '--cols: 4;' "$OUT/p/demo-bot/index.html"
  grep -q 'grid is-single' "$OUT/index.html"
  grep -q 'data-copy=' "$OUT/qr/index.html"
  grep -q '已复制' "$OUT/qr/index.html"
  grep -q 'twitter:card' "$OUT/p/demo-bot/index.html"
  grep -q 'og:url' "$OUT/p/demo-bot/index.html"
  grep -q 'mobile-web-app-capable' "$OUT/p/demo-bot/index.html"
  grep -q 'data:image/svg+xml' "$OUT/p/demo-bot/index.html"
  for code in zh-CN zh-TW en ja ko es fr de pt ru ar; do
    grep -q "option value=\"$code\"" "$OUT/p/demo-bot/index.html"
  done

  CODEC="$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$OUT/media/demo-bot.mp4")"
  PIXFMT="$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "$OUT/media/demo-bot.mp4")"
  ACODEC="$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$OUT/media/demo-bot.mp4")"
  BYTES="$(wc -c < "$OUT/media/demo-bot.mp4")"

  test "$CODEC" = "h264"
  test "$PIXFMT" = "yuv420p"
  test "$ACODEC" = "aac"
  test "$BYTES" -lt $((25 * 1024 * 1024))
  echo "OK: $theme ($CODEC/$PIXFMT/$ACODEC, ${BYTES}B)"
done

echo "=== 3. Edge cases: portrait silent + Unicode path + 3/0 metrics + subpath + custom CSS ==="
cat > "$TMP/custom.css" <<'EOF'
/* Custom test theme */
body { background: #ffffff; color: #111111; }
EOF

cat > "$TMP/edge.json" <<'EOF'
{
  "owner": {
    "name": "Edge Test",
    "title": "Edge Suite",
    "subtitle": "Testing compatibility",
    "base_url": "https://example.github.io/my-demo"
  },
  "projects": [
    {
      "slug": "vertical-silent",
      "title": "竖屏无声测试",
      "summary": "测试竖屏、无音轨、中文空格文件名和 3 个指标列。",
      "metrics": [
        { "value": "9:16", "label": "比例" },
        { "value": "30 fps", "label": "帧率" },
        { "value": "0", "label": "音轨" }
      ],
      "source_video": "测试 演示 视频.mov"
    },
    {
      "slug": "no-metrics",
      "title": "无指标测试",
      "summary": "无视频、无指标的纯文字页。"
    }
  ]
}
EOF

EDGE_OUT="$TMP/site-edge"
python3 "$ROOT/build.py" --config "$TMP/edge.json" --theme "$TMP/custom.css" --out "$EDGE_OUT"

test -f "$EDGE_OUT/p/vertical-silent/index.html"
test -f "$EDGE_OUT/p/no-metrics/index.html"
grep -q 'is-portrait' "$EDGE_OUT/p/vertical-silent/index.html"
grep -q -- '--cols: 3;' "$EDGE_OUT/p/vertical-silent/index.html"
grep -q 'https://example.github.io/my-demo/media/vertical-silent.jpg' "$EDGE_OUT/p/vertical-silent/index.html"
grep -q 'Custom test theme' "$EDGE_OUT/p/vertical-silent/index.html"
! grep -q 'class="metrics"' "$EDGE_OUT/p/no-metrics/index.html"

VW="$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$EDGE_OUT/media/vertical-silent.mp4")"
VH="$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$EDGE_OUT/media/vertical-silent.mp4")"
ACOUNT="$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$EDGE_OUT/media/vertical-silent.mp4" | wc -l)"
test $((VW % 2)) -eq 0 && test $((VH % 2)) -eq 0 && test "$VH" -gt "$VW"
test "$ACOUNT" -eq 0
echo "OK: portrait silent (${VW}x${VH}, audio_streams=$ACOUNT)"

echo "=== 4. Test stale slug pruning ==="
cat > "$TMP/edge-pruned.json" <<'EOF'
{
  "owner": {
    "name": "Edge Test",
    "title": "Edge Suite",
    "subtitle": "After prune",
    "base_url": "https://example.github.io/my-demo"
  },
  "projects": [
    {
      "slug": "vertical-silent",
      "title": "竖屏无声测试",
      "summary": "保留此项目。",
      "source_video": "测试 演示 视频.mov"
    }
  ]
}
EOF
python3 "$ROOT/build.py" --config "$TMP/edge-pruned.json" --theme liquid-glass --out "$EDGE_OUT"
test -d "$EDGE_OUT/p/vertical-silent"
test ! -d "$EDGE_OUT/p/no-metrics"
test ! -f "$EDGE_OUT/qr/no-metrics.png"
echo "OK: stale slug pruned"

echo "=== 5. Test UTF-8 BOM config & friendly validation errors ==="
python3 -c '
from pathlib import Path
src = Path("'"$TMP"'/edge-pruned.json").read_text(encoding="utf-8")
Path("'"$TMP"'/bom.json").write_bytes(b"\xef\xbb\xbf" + src.encode("utf-8"))
'
python3 "$ROOT/build.py" --config "$TMP/bom.json" --theme liquid-glass --out "$EDGE_OUT" >/dev/null
echo "OK: UTF-8 BOM config supported"

cat > "$TMP/bad-url.json" <<'EOF'
{
  "owner": { "name": "Bad URL", "base_url": "example.github.io" },
  "projects": [{ "slug": "demo", "title": "Demo" }]
}
EOF
BAD_OUT="$(python3 "$ROOT/build.py" --config "$TMP/bad-url.json" --out "$TMP/bad-site" 2>&1 || true)"
echo "$BAD_OUT" | grep -q '^\[error\]'
ROOT_OUT="$(python3 "$ROOT/build.py" --config "$TMP/edge-pruned.json" --out "$ROOT" 2>&1 || true)"
echo "$ROOT_OUT" | grep -q '^\[error\]'
echo "OK: invalid base_url and --out ROOT rejected cleanly"

echo "=== 6. Test i18n (--lang en, per-project i18n, XSS escaping, docs) ==="
cat > "$TMP/i18n.json" <<'EOF'
{
  "owner": {
    "name": "Demo Author",
    "title": "Showcase",
    "base_url": "https://example.github.io",
    "i18n": {
      "en": { "name": "Demo Author EN" },
      "ja": { "name": "デモ作者" }
    }
  },
  "projects": [
    {
      "slug": "i18n-bot",
      "title": "示例机器人",
      "summary": "默认中文简介。",
      "i18n": {
        "en": { "title": "Demo Bot EN", "summary": "Safe </script> test." },
        "ja": { "title": "デモロボット" }
      }
    }
  ]
}
EOF
I18N_OUT="$TMP/site-i18n"
python3 "$ROOT/build.py" --config "$TMP/i18n.json" --lang en --theme liquid-glass --out "$I18N_OUT" >/dev/null
grep -q '<html lang="en" dir="ltr">' "$I18N_OUT/p/i18n-bot/index.html"
grep -q 'Overview' "$I18N_OUT/p/i18n-bot/index.html"
grep -q 'Download QR' "$I18N_OUT/qr/index.html"
grep -q 'Copy Link' "$I18N_OUT/qr/index.html"
grep -q 'QR Center' "$I18N_OUT/index.html"
grep -q '<\\/script>' "$I18N_OUT/p/i18n-bot/index.html"
! grep -q 'Safe </script> test.' "$I18N_OUT/p/i18n-bot/index.html"

BAD_LANG_OUT="$(python3 "$ROOT/build.py" --config "$TMP/i18n.json" --lang xx --out "$TMP/bad-lang-site" 2>&1 || true)"
echo "$BAD_LANG_OUT" | grep -q '^\[error\]'

# Python 3.8+ annotations & .gitignore safety
grep -q 'from __future__ import annotations' "$ROOT/build.py"
grep -q '^projects\.json$' "$ROOT/.gitignore"

# Arabic RTL & --lang auto browser detection
AR_OUT="$TMP/site-ar"
python3 "$ROOT/build.py" --config "$TMP/i18n.json" --lang ar --theme academic-editorial --out "$AR_OUT" >/dev/null
grep -q '<html lang="ar" dir="rtl">' "$AR_OUT/p/i18n-bot/index.html"
grep -q 'نبذة' "$AR_OUT/p/i18n-bot/index.html"

AUTO_OUT="$TMP/site-auto"
python3 "$ROOT/build.py" --config "$TMP/i18n.json" --lang auto --theme liquid-glass --out "$AUTO_OUT" >/dev/null
grep -q '"autoDetect": true' "$AUTO_OUT/p/i18n-bot/index.html"
grep -q 'navigator.languages' "$AUTO_OUT/p/i18n-bot/index.html"

# White-backed SVG QR fallback check
python3 -c '
import sys, qrcode
from pathlib import Path
sys.path.insert(0, "'"$ROOT"'")
import build
qr = qrcode.QRCode(box_size=10, border=3)
qr.add_data("https://example.com")
qr.make(fit=True)
out = Path("'"$TMP"'/test-qr.svg")
build.save_qr_svg(qr, out)
svg = out.read_text(encoding="utf-8")
assert "<rect width=\"100%\" height=\"100%\" fill=\"#ffffff\"/>" in svg, "Missing white rect in SVG QR"
'

for doc in README.zh-TW.md README.en.md README.ja.md README.ko.md README.es.md README.fr.md README.de.md README.pt.md README.ru.md README.ar.md; do
  test -f "$ROOT/docs/$doc"
  grep -q '\.\./README\.md' "$ROOT/docs/$doc"
  grep -q '\.\./AGENTS\.md' "$ROOT/docs/$doc"
done
echo "OK: 11-language i18n, RTL, auto-detect, SVG white-bg, </script> escaping, and all 10 docs/README.*.md"

echo "=== 7. Test built-in --serve HTTP 200, HEAD, Range 206 & suffix Range ==="
PORT="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')"
python3 "$ROOT/build.py" --config "$TMP/edge-pruned.json" --out "$EDGE_OUT" --serve "$PORT" >/dev/null 2>&1 &
SERVER_PID=$!
sleep 1
CODE_HTML="$(curl --noproxy '*' -sS -o /dev/null -w "%{http_code}" "http://127.0.0.1:${PORT}/p/vertical-silent/")"
CODE_HEAD="$(curl --noproxy '*' -sS -I -o /dev/null -w "%{http_code}" "http://127.0.0.1:${PORT}/media/vertical-silent.mp4")"
RANGE_HDRS="$(curl --noproxy '*' -sS -r 0-511 -D - -o /dev/null "http://127.0.0.1:${PORT}/media/vertical-silent.mp4")"
CODE_RANGE="$(echo "$RANGE_HDRS" | awk 'NR==1{print $2}')"
AR_COUNT="$(echo "$RANGE_HDRS" | grep -ic '^Accept-Ranges:' || true)"
SUFFIX_HDRS="$(curl --noproxy '*' -sS -r -256 -D - -o "$TMP/suffix.bin" "http://127.0.0.1:${PORT}/media/vertical-silent.mp4")"
CODE_SUFFIX="$(echo "$SUFFIX_HDRS" | awk 'NR==1{print $2}')"
SUFFIX_CL="$(echo "$SUFFIX_HDRS" | awk 'tolower($1)=="content-length:"{gsub("\r","",$2); print $2}')"
SUFFIX_BYTES="$(wc -c < "$TMP/suffix.bin")"
test "$CODE_HTML" = "200"
test "$CODE_HEAD" = "200"
test "$CODE_RANGE" = "206"
test "$AR_COUNT" -eq 1
test "$CODE_SUFFIX" = "206"
test "$SUFFIX_CL" = "256"
test "$SUFFIX_BYTES" -eq 256
echo "OK: --serve HTML=$CODE_HTML, HEAD=$CODE_HEAD, Range=$CODE_RANGE (Accept-Ranges x$AR_COUNT), Suffix=$CODE_SUFFIX (${SUFFIX_BYTES}B)"

echo "ALL_CHECKS_PASSED"
