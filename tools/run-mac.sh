#!/bin/bash
# Run the game on the Mac (what build_ipa_from_nsp.py prints at the end, without the pipeline prebuild). Usage: tools/run-mac.sh [log name]
# Env in front overrides (e.g. DM_ALIAS_SIZE=0x118000000 tools/run-mac.sh alias-test). TID / VER default to Persona 3 Reload v262144.
TID="${TID:-040091C0232EE000}"; VER="${VER:-v262144}"
G="$(cd "$(dirname "$0")/.." && pwd)"; B="$G/${TID}_build"; RD="$B/run"
mkdir -p "$RD/save" "$RD/temp"; cd "$RD" || exit 1
pkill -9 -f "$B/tools/dmhost" 2>/dev/null
MSL="$B/shader/cache"; ls -d "$MSL"/b-*/ >/dev/null 2>&1 || MSL="$B/shader/partial"   # the full library once built, else the --seen-shaders one
export DM_GAMES_DIR="$B/profile" DM_ROOT="$B" DM_ROMFS="$B/extract/$VER/RomFS.img" DM_SAVE="$RD/save" DM_TEMP="$RD/temp" \
  DM_MSL_DIR="${DM_MSL_DIR:-$MSL}" DM_FONT_DIR="$B/font" DM_OBSOLETE="$B/obsolete" DM_AOC_DIR="$B/aoc" \
  DM_NVN_SHMAP="$B/profile/$TID/shader_map.tsv" DM_PSO_ARCHIVE="${DM_PSO_ARCHIVE:-$RD/pso_archive_partial}" \
  DM_NVN_MISSING_KEYS="$RD/shader_missing.txt" DM_LANG=en-US DM_WINDOW=1 DM_AUDIO=1 DM_PSO_PREBUILD=0
exec "$B/tools/dmhost" "$B/patched_$VER" > "$G/${1:-P3R-mac}.log" 2>&1
