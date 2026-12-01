#!/bin/bash
input=$(cat)

MODEL=$(echo "$input" | jq -r '.model.display_name')
COST=$(echo "$input" | jq -r '.cost.total_cost_usd // 0')
DURATION_MS=$(echo "$input" | jq -r '.cost.total_duration_ms // 0')
REMAINING=$(echo "$input" | jq -r '.context_window.remaining_percentage // empty')

COST_FMT=$(printf '$%.2f' "$COST")
DURATION_SEC=$((DURATION_MS / 1000))
MINS=$((DURATION_SEC / 60))
SECS=$((DURATION_SEC % 60))

if [ -n "$REMAINING" ]; then
  CTX_FMT=$(printf '%.0f%%' "$REMAINING")
  echo "[$MODEL] 💰 $COST_FMT | ⏱️ ${MINS}m ${SECS}s | 🧠 ${CTX_FMT} left"
else
  echo "[$MODEL] 💰 $COST_FMT | ⏱️ ${MINS}m ${SECS}s"
fi