# Paths for init.sh, run.sh and runner/. Sourced, not run.
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # ~/dev/okaido
VAULT="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/Library"
VAULT_PROJECT="$VAULT/Projects/Okaido"
ROADMAP_PATH="$VAULT_PROJECT/Roadmap.md"
VAULT_CLAUDE_MD="$VAULT_PROJECT/CLAUDE.md"
VAULT_LOG="$VAULT_PROJECT/Log.md"
RUNNER_KIT="$VAULT/Workflow/Agent Runner Kit.md"
QUEUE="$VAULT/Workflow/Ask Queue.md"
QUEUE_LOCAL="$REPO/QUEUE-LOCAL.md"
PROJECT="Okaido"
STATE="$REPO/.state"
CAP_FILE="$HOME/dev/.agent-runner/usage-cap"     # shared by every runner on the Studio; read, never written here
NTFY_SERVER="https://ntfy.sh"
NTFY_TOPIC_FILE="$HOME/dev/locals-only/.state/ntfy_topic"  # the one shared topic; never print it
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
