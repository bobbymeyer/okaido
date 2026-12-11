#!/bin/bash
# runner/notify.sh "<message>"  Post to the shared ntfy topic; macOS notification if the post fails.
# The topic is public to anyone with its name: messages name the project and say only that asks are waiting.
# Never print the topic.
source "$(cd "$(dirname "$0")/.." && pwd)/runner/config.sh"
msg="${1:-Okaido: asks are waiting in the Ask Queue}"
topic="$(cat "$NTFY_TOPIC_FILE" 2>/dev/null)"
code=000
[ -n "$topic" ] && code=$(curl -s -m 20 -o /dev/null -w '%{http_code}' -H "Title: Okaido" -d "$msg" "$NTFY_SERVER/$topic")
if [ "$code" = 200 ]; then echo "ntfy: 200"; exit 0; fi
osascript -e "display notification \"$msg\" with title \"Okaido\"" 2>/dev/null
echo "ntfy: failed ($code), sent macOS notification"; exit 1
