#!/usr/bin/env bash
# Assemble Al-Farasha Gen X brand intro: loop raw clip + mix voiceover + export for Facebook (9:16)
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VIDEO="$ROOT/output/genx_raw.mp4"
AUDIO="$ROOT/audio/genx_voiceover.mp3"
OUT="$ROOT/output/genx_final.mp4"

if [ ! -f "$VIDEO" ]; then
  echo "Missing video: $VIDEO — run genx_video.py first"
  exit 1
fi

if [ ! -f "$AUDIO" ]; then
  echo "Missing audio: $AUDIO — run genx_audio.py first"
  exit 1
fi

AUDIO_DURATION=$(ffprobe -v error -show_entries format=duration \
  -of default=noprint_wrappers=1:nokey=1 "$AUDIO")

echo "Audio duration: ${AUDIO_DURATION}s"

ffmpeg -y \
  -stream_loop -1 -i "$VIDEO" \
  -i "$AUDIO" \
  -map 0:v -map 1:a \
  -t "$AUDIO_DURATION" \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black" \
  -c:v libx264 -preset slow -crf 18 \
  -c:a aac -b:a 192k \
  -movflags +faststart \
  "$OUT"

echo "Final video: $OUT"
