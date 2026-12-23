#!/bin/sh
# Refuse to publish if any value from .env is in a tracked file.
cd "$(dirname "$0")/.." && bad=0
while IFS='=' read -r k v; do
  v=$(printf '%s' "$v" | tr -d " \"'")
  case "$k" in BOLNA_API_KEY|CLASS_KEY|TRANSFER_NUMBER|GEMINI_API_KEY) [ ${#v} -gt 6 ] && git grep --cached -qF -- "$(printf '%s' "$v" | sed 's/^+91//')" && echo "SECRET in repo: $k" && bad=1 ;; esac
done < .env
[ $bad = 0 ] && echo "no secrets found"; exit $bad
