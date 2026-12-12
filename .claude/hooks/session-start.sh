#!/bin/bash
# Installs this repo's Claude Code plugins in cloud sessions, which don't
# install plugins from enabledPlugins on their own.
set -uo pipefail

if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

plugins=(
  "superpowers@superpowers-marketplace"
  "worklog@ai-marketplace"
  "handoff@ai-marketplace"
)

installed="$(claude plugin list 2>/dev/null || true)"
missing=()
for p in "${plugins[@]}"; do
  grep -qF "$p" <<<"$installed" || missing+=("$p")
done
[ ${#missing[@]} -eq 0 ] && exit 0

claude plugin marketplace add obra/superpowers-marketplace >/dev/null 2>&1 || true
claude plugin marketplace add theLSB/ai-marketplace >/dev/null 2>&1 || true
for p in "${missing[@]}"; do
  claude plugin install "$p" --scope user >/dev/null 2>&1 \
    || echo "session-start: could not install $p" >&2
done
exit 0
