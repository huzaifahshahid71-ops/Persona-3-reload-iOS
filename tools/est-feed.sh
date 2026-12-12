#!/bin/bash
# Like copy-feed.sh, but for a copy whose folder the phone will not list while it runs: progress estimated from the start time at a measured speed (MB/s). Usage: est-feed.sh <file> <copy log> <progress log> <MB/s> <start epoch>
F="$1"; CL="$2"; OUT="$3"; R="$4"; t0="$5"; TM=$(( $(stat -f %z "$F") / 1000000 )); N=$(basename "$F")
echo "[$(date +%T)] [1/1] copy $N to the phone …" > "$OUT"
while :; do
  el=$(( $(date +%s) - t0 ))
  if grep -q "exit=" "$CL" 2>/dev/null; then e=$(grep -o "exit=[0-9]*" "$CL")
    if [ "$e" = "exit=0" ]; then echo "[$(date +%T)] ✓ [1/1] copy $N to the phone ($((el/60)):$(printf %02d $((el%60)))): $TM MB on the phone" >> "$OUT"
    else echo "[$(date +%T)] ✗ [1/1] copy $N to the phone failed ($e)" >> "$OUT"; fi; break; fi
  m=$(( el * R )); [ $m -gt $((TM * 99 / 100)) ] && m=$((TM * 99 / 100)); p=$(( m * 100 / TM )); eta=$(( (TM - m) / R ))
  printf '[%s] [1/1] copy %s to the phone · copying (estimated at %d MB/s): %d%%, ~%s/%s MB · ETA ~%d:%02d\n' "$(date +%T)" "$N" $R $p "$(printf "%'d" $m)" "$(printf "%'d" $TM)" $((eta/60)) $((eta%60)) >> "$OUT"
  sleep 3
done
