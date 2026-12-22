#!/bin/bash
# .claude/hooks/check-dangerous-command.sh
input=$(cat)
command=$(echo "$input" | jq -r '.tool_input.command // empty')

if echo "$command" | grep -qE 'rm -rf|DROP TABLE|git push --force'; then
  echo "Заблокировано: команда похожа на разрушительную операцию." >&2
  exit 2
fi
exit 0
