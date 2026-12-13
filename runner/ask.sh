#!/bin/bash
# Ask Queue helpers for this project, from the shared factory in ~/dev/.agent-runner (lib/common.sh), so the rules
# match the runner's. "answered" means the Status cell starts with "answered:" (factory commit f7c242b); text
# elsewhere in a row never counts.
#   runner/ask.sh has-open "<ask>"                    exit 0 if an open row of this project with this Ask exists
#   runner/ask.sh add "<ask>" "<needed>" "<why>"      add a row at the top of Open (skips a duplicate)
#   runner/ask.sh answered                            print open rows whose Status starts with "answered:"
#   runner/ask.sh open-count                          number of open rows of this project
#   runner/ask.sh write-test                          exit 0 if the vault queue can be written
# Falls back to QUEUE-LOCAL.md at the repo root when the vault can't be written.
set -u
source "$(cd "$(dirname "$0")/.." && pwd)/runner/config.sh"
source "$HOME/dev/.agent-runner/lib/common.sh"

case "${1:-}" in
  has-open) q_has_open "$PROJECT" "$2" ;;
  add)
    if q_has_open "$PROJECT" "$2"; then echo "ask: '$2' already open"; exit 0; fi
    if q_write_test && q_add "$PROJECT" "$2" "$3" "$4"; then echo "ask: added '$2'"
    else
      row="| $PROJECT | $(q_esc "$2") | $(q_esc "$3") | $(q_esc "$4") | $(date +%F) | open |"
      [ -f "$QUEUE_LOCAL" ] || printf '# QUEUE-LOCAL\n\nThe vault Ask Queue could not be written. Move these rows there once access works.\n\n| Project | Ask | Needed | Why | Added | Status |\n| --- | --- | --- | --- | --- | --- |\n' > "$QUEUE_LOCAL"
      grep -qF "| $PROJECT | $(q_esc "$2") |" "$QUEUE_LOCAL" || echo "$row" >> "$QUEUE_LOCAL"
      osascript -e "display notification \"Vault Ask Queue not writable; see QUEUE-LOCAL.md\" with title \"$PROJECT\"" 2>/dev/null
      echo "ask: vault not writable, wrote '$2' to QUEUE-LOCAL.md"
    fi
    ;;
  answered) q_answered "$PROJECT" ;;
  open-count) q_open_count "$PROJECT" ;;
  write-test) q_write_test ;;
  *) echo "usage: runner/ask.sh has-open|add|answered|open-count|write-test"; exit 64 ;;
esac
