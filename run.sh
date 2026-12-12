#!/bin/bash
# run.sh: the Okaido runner. Local only (no remote, no push). The loop lives in ~/dev/.agent-runner/lib/runner.sh,
# shared by every runner on the Studio; this project's settings are in ~/dev/.agent-runner/projects.
# Start with `factory up okaido` (or ./run.sh inside tmux from Terminal), never from launchd.
MODEL="${OKAIDO_MODEL:-sonnet}"   # mid tier by default (kit rule 13)
source "$HOME/dev/.agent-runner/lib/runner.sh"
