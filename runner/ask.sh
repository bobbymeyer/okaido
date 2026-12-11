#!/bin/bash
# Ask Queue helpers for the shared vault queue (Workflow/Ask Queue.md), Project "Okaido".
#   runner/ask.sh has-open "<ask>"                    exit 0 if an open Okaido row with this Ask exists
#   runner/ask.sh add "<ask>" "<needed>" "<why>"      add a row at the top of Open (skips a duplicate)
#   runner/ask.sh answered                            print open Okaido rows whose Status contains "answered:"
#   runner/ask.sh open-count                          number of open Okaido rows
#   runner/ask.sh write-test                          exit 0 if the vault queue can be written
# Falls back to QUEUE-LOCAL.md at the repo root when the vault can't be written.
set -u
source "$(cd "$(dirname "$0")/.." && pwd)/runner/config.sh"
LOCK="$HOME/dev/.agent-runner/ask-queue.lock"

# Table rows under "## Open" (stops at the next "## " heading, so Done is never read).
open_rows() { awk '/^## Open/{f=1;next} /^## /{f=0} f && /^\|/' "$QUEUE" 2>/dev/null | grep -v -e '^| Project |' -e '^| --- '; }
cell() { awk -F'|' -v n="$1" '{c=$(n+1); gsub(/^ +| +$/,"",c); print c}'; }
mine() { open_rows | awk -F'|' -v p="$PROJECT" '{c=$2; gsub(/^ +| +$/,"",c); if (c==p) print}'; }
esc() { printf '%s' "$1" | tr '\n' ' ' | sed 's/|/\\|/g'; }

case "${1:-}" in
  has-open)
    mine | awk -F'|' -v a="$2" '{c=$3; gsub(/^ +| +$/,"",c); s=$(NF-1); gsub(/^ +| +$/,"",s); if (c==a && s!="done") f=1} END{exit !f}'
    ;;
  add)
    ask="$2"
    if "$0" has-open "$ask"; then echo "ask: '$ask' already open"; exit 0; fi
    row="| $PROJECT | $(esc "$2") | $(esc "$3") | $(esc "$4") | $(date +%F) | open |"
    if "$0" write-test; then
      mkdir -p "$(dirname "$LOCK")"
      for _ in $(seq 1 30); do mkdir "$LOCK" 2>/dev/null && break; sleep 1; done
      tmp="$(mktemp)"
      awk -v row="$row" '{print} /^## Open/{o=1} o && /^\| --- /{print row; o=0}' "$QUEUE" > "$tmp" && cat "$tmp" > "$QUEUE"
      rm -f "$tmp"; rmdir "$LOCK" 2>/dev/null
      grep -qF "$row" "$QUEUE" && echo "ask: added '$ask'"
    else
      [ -f "$QUEUE_LOCAL" ] || printf '# QUEUE-LOCAL\n\nThe vault Ask Queue could not be written. Move these rows there once access works.\n\n| Project | Ask | Needed | Why | Added | Status |\n| --- | --- | --- | --- | --- | --- |\n' > "$QUEUE_LOCAL"
      grep -qF "| $PROJECT | $(esc "$ask") |" "$QUEUE_LOCAL" || echo "$row" >> "$QUEUE_LOCAL"
      osascript -e 'display notification "Vault Ask Queue not writable; see QUEUE-LOCAL.md" with title "Okaido"' 2>/dev/null
      echo "ask: vault not writable, wrote '$ask' to QUEUE-LOCAL.md"
    fi
    ;;
  answered)
    mine | grep 'answered:' | grep -v '<your answer>'
    ;;
  open-count)
    mine | awk -F'|' '{s=$(NF-1); gsub(/^ +| +$/,"",s); if (s!="done") n++} END{print n+0}'
    ;;
  write-test)
    # A file written and read back in the vault, and the queue opened for append (no bytes added).
    f="$VAULT/Workflow/.write-test-okaido-$$"
    ( printf 'ok' > "$f" && [ "$(cat "$f")" = ok ] && rm -f "$f" && [ -w "$QUEUE" ] && : >> "$QUEUE" ) 2>/dev/null
    ;;
  *) echo "usage: runner/ask.sh has-open|add|answered|open-count|write-test"; exit 64;;
esac
