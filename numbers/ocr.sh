#!/bin/bash
# OCR every page in pages/ with two Tesseract builds.
# usage: TESS_MAIN=... TESS_FIX=... TESSDATA=... ./ocr.sh LANG OUTDIR
# TESSDATA must hold LANG.traineddata (e.g. ara-Amiri from github.com/Shreeshrii/tessdata_arabic,
# or ara from tessdata_best).
set -euo pipefail
cd "$(dirname "$0")"
L=$1; O=$2
for v in main fix; do mkdir -p "$O/$v"; done
for p in pages/*.png; do b=$(basename "$p" .png)
  OMP_THREAD_LIMIT=1 "$TESS_MAIN" "$p" "$O/main/$b" -l "$L" --tessdata-dir "$TESSDATA" txt >/dev/null 2>&1
  OMP_THREAD_LIMIT=1 "$TESS_FIX" "$p" "$O/fix/$b" -l "$L" --tessdata-dir "$TESSDATA" txt >/dev/null 2>&1
done
