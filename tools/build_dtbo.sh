#!/usr/bin/env bash
# Build dtbo_b_magic9_144_v3_uniform_c9.img from the patched DTS sources.
#
# Requirements: bash, device-tree-compiler (dtc), python3, sha256sum
# Usage:
#   tools/build_dtbo.sh /path/to/stock_dtbo_b.img /path/to/out.img
#
# The stock dtbo_b dump is device-specific (MAGIC9 panel); use your own
# read-only dump of /dev/block/by-name/dtbo_b (24 MiB). It is never modified.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STOCK="${1:?usage: build_dtbo.sh <stock_dtbo_b.img> <out.img>}"
OUT="${2:-$ROOT/dtbo_b_magic9_144_v3_uniform_c9.img}"
VARIANT="${VARIANT:-v3}"
WORK="$ROOT/build/$VARIANT"
mkdir -p "$WORK"
dtc -I dts -O dtb -o "$WORK/dtbo_15.dtb" "$ROOT/dts/$VARIANT/dtbo_15.dts" >/dev/null 2>"$WORK/dtbo_15.dtc.log"
dtc -I dts -O dtb -o "$WORK/dtbo_16.dtb" "$ROOT/dts/$VARIANT/dtbo_16.dts" >/dev/null 2>"$WORK/dtbo_16.dtc.log"
python3 "$ROOT/tools/pack_dtbo.py" --stock "$STOCK" \
  --replace 15="$WORK/dtbo_15.dtb" \
  --replace 16="$WORK/dtbo_16.dtb" \
  --out "$OUT" --pad 25165824
sha256sum "$OUT"
