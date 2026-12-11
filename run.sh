#!/bin/bash
# run.sh: the Okaido runner (Agent Runner Kit, Runner section). Start it from Terminal inside tmux,
# never from launchd (LaunchAgents can't read the iCloud vault). Runs in ~/dev/okaido, local only (no remote, no push).
# Adapted from ~/dev/nodesign/run.sh and ~/dev/locals-only/run.sh.
#
# Loop: init.sh (fast) health check, usage cap from the shared cap file, one fresh `claude -p` session with
# standing-prompt.md in bypass mode (never --bare), its id and cost estimate to run.log, repeat.
# Stops when every v1 item passes, when AGENT_STOP exists, after 3 sessions in a row with no new commit and
# no WAITING file, at the usage cap, or at a weekly limit more than 6 hours from reset.
# While WAITING exists it checks the Ask Queue every 10 minutes for answered Okaido rows, without the model.
# Sends at most one ntfy digest an hour, 7 am to 5 pm Pacific, when the number of open Okaido asks goes up.
set -u
cd "$(dirname "$0")"
source runner/config.sh
mkdir -p "$STATE" logs

# Keep the Studio awake for the whole run.
if [ -z "${CAFFEINATED:-}" ]; then CAFFEINATED=1 exec caffeinate -i "$0" "$@"; fi

LOG=run.log
SESSIONS="$STATE/session_count"   # sessions in this run (fallback cap when there is no usage reading)
FALLBACK_CAP=60
MODEL="${OKAIDO_MODEL:-sonnet}" # mid tier by default (kit rule 13); sessions pick subagent tiers as the standing prompt says

log() { printf '%s %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG"; }

v1_done() { jq -e '[.[]|select(.scope=="v1")]|all(.passes)' feature_list.json >/dev/null; }

# Digest: at most once an hour, 7:00-16:59 Pacific, only when the open count went up. Names the project only.
digest() {
  local h n last_n last_t now
  h=$(TZ=America/Los_Angeles date +%H); h=$((10#$h))
  [ "$h" -ge 7 ] && [ "$h" -lt 17 ] || return 0
  n=$(runner/ask.sh open-count); now=$(date +%s)
  last_n=$(cat "$STATE/digest_count" 2>/dev/null || echo 0)
  last_t=$(cat "$STATE/digest_time" 2>/dev/null || echo 0)
  if [ "$n" -gt "$last_n" ] && [ $((now - last_t)) -ge 3600 ]; then
    runner/notify.sh "Okaido: $n asks are waiting in the Ask Queue" >/dev/null && log "digest sent ($n open)"
    echo "$n" > "$STATE/digest_count"; echo "$now" > "$STATE/digest_time"
  elif [ "$n" -lt "$last_n" ]; then echo "$n" > "$STATE/digest_count"; fi
}

# Returns 0 if a session may start; 1 at the cap.
usage_gate() {
  local n rc
  [ -s "$STATE/usage.json" ] || runner/usage.sh probe || true
  runner/usage.sh check; rc=$?
  if [ $rc = 3 ]; then
    n=$(cat "$SESSIONS" 2>/dev/null || echo 0)
    if [ "$n" -ge "$FALLBACK_CAP" ]; then
      runner/ask.sh add "Okaido usage cap" "Answer yes to continue for another $FALLBACK_CAP sessions, or no" "No weekly usage reading, so the runner stopped at its fallback cap of $FALLBACK_CAP sessions. State is in progress.txt" >/dev/null
      log "fallback session cap reached; stopping"; return 1
    fi
    return 0
  fi
  if [ $rc = 1 ]; then
    runner/ask.sh add "Okaido usage cap" "Answer yes to continue past the cap (never buys usage), or no" "Weekly usage reached the shared cap: $(runner/usage.sh show). State is in progress.txt" >/dev/null
    printf '%s usage cap reached: %s\n' "$(date '+%F %T')" "$(runner/usage.sh show)" >> progress.txt
    log "usage cap reached ($(runner/usage.sh show)); stopping"; return 1
  fi
  return 0
}

rate_limited() {  # $1 = session jsonl; true only on a structured limit signal, never on text a session read
  jq -nRe '[inputs | fromjson? | select(type=="object") | select(
      (.type=="rate_limit_event" and .rate_limit_info.status=="rejected")
      or ((.api_error_status // "" | tostring) | test("429|rate_limit"))
      or (.type=="result" and .is_error==true and ((.result // "" | tostring) | test("limit|429"; "i"))))] | length > 0' "$1" >/dev/null 2>&1
}

# Seconds until a rate-limit reset found in a session log, or 1800.
reset_wait() {
  local r now
  r=$(grep -o '"resetsAt":[0-9]*' "$1" | tail -1 | cut -d: -f2)
  now=$(date +%s)
  if [ -n "$r" ] && [ "$r" -gt "$now" ]; then echo $(( r - now + 60 )); else echo 1800; fi
}

# --- gates before the loop ---------------------------------------------------
log "run.sh start (pid $$) in $(pwd -P)"
if ! runner/ask.sh write-test; then
  log "the vault Ask Queue is not writable from this terminal. Approve the macOS file-access prompt or give this terminal app Full Disk Access, then start again."
  ./init.sh >/dev/null 2>&1
  exit 1
fi

no_progress=0
while :; do
  [ -f AGENT_STOP ] && { log "AGENT_STOP found; stopping"; break; }
  v1_done && { log "every v1 item passes; stopping"; break; }
  digest

  if [ -f WAITING ]; then
    if runner/ask.sh answered | grep -q .; then
      log "answered Okaido ask found; resuming"; rm -f WAITING
    else
      sleep 600; continue
    fi
  fi

  ./init.sh > "$STATE/init_last.txt" 2>&1
  if [ $? = 1 ]; then log "init.sh gate failed (see .state/init_last.txt); stopping"; break; fi

  if ! usage_gate; then
    log "stopped at the usage cap; answer the Okaido usage cap row in the Ask Queue, then restart run.sh"
    break
  fi

  head_before=$(git rev-parse HEAD 2>/dev/null)
  n=$(( $(cat "$SESSIONS" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$SESSIONS"
  slog="logs/session-$(date +%Y%m%d-%H%M%S).jsonl"
  log "session $n start (model $MODEL)"
  claude -p "$(cat standing-prompt.md)" --dangerously-skip-permissions --model "$MODEL" \
    --output-format stream-json --verbose < /dev/null > "$slog" 2>&1
  rc=$?
  res=$(grep '"type":"result"' "$slog" | tail -1)
  sid=$(echo "$res" | jq -r '.session_id // "?"' 2>/dev/null)
  cost=$(echo "$res" | jq -r '.total_cost_usd // "?"' 2>/dev/null)
  runner/usage.sh read "$slog" || true
  log "session $n end rc=$rc id=$sid cost_estimate_usd=$cost $(runner/usage.sh show 2>/dev/null) log=$slog"

  # Rate limit or usage error: not a no-progress failure.
  if rate_limited "$slog"; then
    w=$(reset_wait "$slog")
    if [ "$w" -gt 21600 ] && grep -q '"rateLimitType":"seven_day"' "$slog"; then
      runner/ask.sh add "Okaido weekly limit" "Restart run.sh in tmux once the weekly limit resets" "The weekly plan limit was hit more than 6 hours before its reset. State is in progress.txt" >/dev/null
      log "weekly limit hit, reset over 6 h away; stopping"; break
    fi
    log "rate limited; sleeping $w s"; echo $((n - 1)) > "$SESSIONS"; sleep "$w"; continue
  fi

  if [ "$(git rev-parse HEAD 2>/dev/null)" != "$head_before" ] || [ -f WAITING ]; then
    no_progress=0
  else
    no_progress=$((no_progress + 1)); log "no new commit and no WAITING ($no_progress/3)"
    if [ "$no_progress" -ge 3 ]; then
      runner/ask.sh add "Okaido runner stalled" "Look at run.log and logs/ in ~/dev/okaido, then restart run.sh" "3 sessions in a row made no commit and wrote no WAITING file; runner stopped" >/dev/null
      log "3 sessions without progress; stopping"; break
    fi
  fi
done
digest
log "run.sh exit"
