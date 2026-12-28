#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "=== Generating 3s synthetic sample video ==="
ffmpeg -y -f lavfi -i "testsrc2=size=1280x720:rate=30:duration=3" \
  -f lavfi -i "sine=frequency=440:duration=3" \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest \
  "$TMP/demo.mp4" >/dev/null 2>&1

cat > "$TMP/projects.json" <<EOF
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

echo "=== Testing all built-in themes ==="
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
  test -f "$OUT/qr/home.png"
  test -f "$OUT/qr/demo-bot.png"
  test -f "$OUT/media/demo-bot.jpg"
  test -f "$OUT/media/demo-bot.mp4"

  grep -q '2026 National Engineering Contest<br>Robotics Track' "$OUT/p/demo-bot/index.html"
  grep -q 'Demo Team · Demo University' "$OUT/p/demo-bot/index.html"
  grep -q "Reference Theme: $theme" "$OUT/p/demo-bot/index.html"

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

echo "ALL_CHECKS_PASSED"
