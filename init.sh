#!/bin/bash
# init.sh          fast mode, every session start: Ask Queue write (hard gate), repo and feature list,
#                  uv sync, pytest.
# init.sh --full   also: the vault notes the sessions read, the shared usage cap file, claude and jq on PATH,
#                  and one ntfy test push on the shared topic (first --full run only).
# Missing items become Ask Queue rows, Project "Okaido", never duplicated.
# Exit 0: all present. Exit 1: a gate failed (Ask Queue not writable, repo or feature list broken); run.sh stops.
# Exit 2: something else missing or failing.
set -u
cd "$(dirname "$0")"
source runner/config.sh
mkdir -p "$STATE"
MODE=fast; [ "${1:-}" = "--full" ] && MODE=full
fail=0; missing=()
ok()  { printf '  ok    %s\n' "$*"; }
bad() { printf '  MISS  %s\n' "${2:-$1}"; missing+=("$1"); }
ask() { runner/ask.sh add "$@" >/dev/null; }

echo "init.sh ($MODE) $(date '+%F %T')"

# Ask Queue write: hard gate.
if runner/ask.sh write-test; then ok "vault Ask Queue writable"
else
  printf '  FAIL  vault Ask Queue not writable\n'; fail=1
  ask "Vault access for the Okaido runner" "Run ./run.sh once from Terminal in ~/dev/okaido and approve the file-access prompt, or give the terminal app Full Disk Access" "Agents can't write Workflow/Ask Queue.md; the runner stops until they can (init.sh write test)"
fi

# Repo and feature list.
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  printf '  FAIL  not a git repo\n'; fail=1
elif ! jq -e 'type=="array" and length==11 and all(.[]; has("id") and has("depends_on") and has("scope") and has("passes"))' feature_list.json >/dev/null 2>&1; then
  printf '  FAIL  feature_list.json missing or malformed (expects 11 items)\n'; fail=1
else
  ok "repo $(git rev-parse --abbrev-ref HEAD 2>/dev/null) $(git rev-parse --short HEAD 2>/dev/null || echo '(no commits)'), feature_list.json 11 items, $(jq '[.[]|select(.passes)]|length' feature_list.json) passing"
fi

# Install step.
if out=$(uv sync 2>&1); then ok "uv sync"
else bad "uv-sync" "uv sync failed: $(echo "$out" | tail -1)"
  ask "uv sync fails in ~/dev/okaido" "Look at 'cd ~/dev/okaido && uv sync'" "Nothing runs without the environment; init.sh: $(echo "$out" | tail -1)"
fi

# Tests.
if out=$(uv run pytest -q 2>&1); then ok "pytest: $(echo "$out" | grep -E 'passed|failed' | tail -1)"
else bad "pytest" "pytest: $(echo "$out" | grep -E 'passed|failed|error' | tail -1)"
  echo "$out" | grep -E '^FAILED|^ERROR' | head -10 | sed 's/^/        /'
  ask "Tests fail in ~/dev/okaido" "Look at 'uv run pytest' in ~/dev/okaido (agents may not edit tests)" "init.sh: $(echo "$out" | grep -E '^FAILED|passed|failed' | head -5 | tr '\n' ' ')"
fi

if [ "$MODE" = full ]; then
  # Vault notes the sessions read.
  for n in "$ROADMAP_PATH" "$VAULT_CLAUDE_MD" "$VAULT_PROJECT/Okaido - Spec.md" "$VAULT_PROJECT/Okaido - Generation.md" \
           "$VAULT/Resources/Ideas/Infinite Tokaido.md" "$RUNNER_KIT"; do
    if [ -r "$n" ]; then ok "vault: ${n#$VAULT/}"
    else bad "vault-note" "vault note not readable: ${n#$VAULT/}"
      ask "Okaido vault note missing" "Check that ${n#$VAULT/} exists in the vault" "Worker sessions read it (init.sh --full)"
    fi
  done
  if [ -w "$VAULT_LOG" ] || { [ ! -e "$VAULT_LOG" ] && [ -w "$VAULT_PROJECT" ]; }; then ok "vault Log note writable"
  else bad "vault-log" "vault Log note not writable"; fi

  # Shared usage cap file: read only.
  if jq -e '(.S|type=="number") and (.cap|type=="number") and (.resets_at|type=="number")' "$CAP_FILE" >/dev/null 2>&1; then
    ok "shared usage cap file: cap $(jq -r .cap "$CAP_FILE")%"
  else bad "usage-cap" "shared usage cap file missing or malformed (~/dev/.agent-runner/usage-cap)"
    ask "Shared usage cap file" "Check ~/dev/.agent-runner/usage-cap (JSON: S, cap, resets_at)" "run.sh stops at the shared cap; without it the Okaido runner falls back to a 60-session cap"
  fi

  # Tools run.sh needs.
  for t in claude jq caffeinate curl; do
    command -v "$t" >/dev/null && ok "$t on PATH" || bad "$t" "$t not on PATH"
  done

  # One ntfy test push on the shared topic, first --full run only. Never print the topic.
  if [ ! -f "$STATE/ntfy_tested" ]; then
    if runner/notify.sh "Okaido: test push from the runner's init.sh. Ask Queue digests for Okaido will come here." >/dev/null; then
      date '+%F %T' > "$STATE/ntfy_tested"; ok "ntfy test push (shared topic)"
    else bad "ntfy" "ntfy test push failed (macOS notification sent)"; fi
  else ok "ntfy tested $(cat "$STATE/ntfy_tested")"; fi
fi

printf '%s\n' "${missing[@]:-}" | grep -v '^$' > "$STATE/init_missing.txt"
echo "init.sh ($MODE): missing=${#missing[@]} gate=$([ $fail = 0 ] && echo pass || echo FAIL)"
[ $fail = 0 ] || exit 1
[ ${#missing[@]} = 0 ] || exit 2
exit 0
