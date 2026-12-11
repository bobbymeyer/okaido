#!/bin/bash
# Weekly usage against the shared cap file (~/dev/.agent-runner/usage-cap: S, cap, resets_at).
# The cap file is shared by every runner on the Studio and is only read here, never written.
#   runner/usage.sh read <session.jsonl>   store the last seven_day reading from a stream-json log
#   runner/usage.sh probe                  tiny haiku call to get a reading (stream-json rate_limit_event)
#   runner/usage.sh check                  exit 0 below the cap, 1 at or over it, 3 with no usable reading
#   runner/usage.sh show                   print "week=<pct>% cap=<cap>% resets=<date>"
# Reading: .state/usage.json {pct, resets_at, at}.
# When the shared file's week has ended (its resets_at is in the past), the cap is recomputed locally from
# the first reading of the new week (.state/week_baseline.json: S + (100 - S) / 2), Agent Runner Kit rule 10.
set -u
source "$(cd "$(dirname "$0")/.." && pwd)/runner/config.sh"
mkdir -p "$STATE"
USAGE="$STATE/usage.json"
WEEK="$STATE/week_baseline.json"

read_from() {
  local ev
  ev=$(grep '"type":"rate_limit_event"' "$1" 2>/dev/null | grep '"seven_day"' | tail -1)
  [ -n "$ev" ] || return 1
  echo "$ev" | jq -c '{pct: (.rate_limit_info.unifiedWindows.seven_day.utilization * 100 | round),
    resets_at: .rate_limit_info.unifiedWindows.seven_day.resetsAt, at: (now|floor)}' > "$USAGE.tmp" && mv "$USAGE.tmp" "$USAGE"
}

# Prints the cap in force for the reading's week, or nothing.
cap_now() {
  local resets shared_resets s
  resets=$(jq -r .resets_at "$USAGE")
  shared_resets=$(jq -r .resets_at "$CAP_FILE" 2>/dev/null)
  if [ "$resets" = "$shared_resets" ]; then jq -r .cap "$CAP_FILE"; return; fi
  if [ ! -s "$WEEK" ] || [ "$(jq -r .resets_at "$WEEK")" != "$resets" ]; then
    s=$(jq -r .pct "$USAGE")
    jq -n --argjson s "$s" --argjson r "$resets" '{S:$s, cap:($s + ((100 - $s) / 2 | floor)), resets_at:$r}' > "$WEEK"
    printf '%s new weekly window: shared cap file is for an earlier week; local cap S=%s%% cap=%s%%\n' \
      "$(date '+%F %T')" "$s" "$(jq -r .cap "$WEEK")" >> "$REPO/progress.txt"
  fi
  jq -r .cap "$WEEK"
}

case "${1:-}" in
  read) read_from "$2" ;;
  probe)
    f="$STATE/probe.jsonl"
    claude -p "Reply with the single word ok." --dangerously-skip-permissions --model haiku \
      --output-format stream-json --verbose < /dev/null > "$f" 2>&1
    read_from "$f"
    ;;
  check)
    [ -s "$USAGE" ] && [ -s "$CAP_FILE" ] || exit 3
    pct=$(jq -r .pct "$USAGE"); cap=$(cap_now)
    [ -n "$cap" ] || exit 3
    [ "$pct" -lt "$cap" ]
    ;;
  show)
    [ -s "$USAGE" ] || { echo "no reading"; exit 3; }
    echo "week=$(jq -r .pct "$USAGE")% cap=$(cap_now)% resets=$(date -r "$(jq -r .resets_at "$USAGE")" '+%a %F %H:%M')"
    ;;
  *) echo "usage: runner/usage.sh read <jsonl>|probe|check|show"; exit 64 ;;
esac
