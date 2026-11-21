#!/usr/bin/env bash
# Lab 6: CI でのレビュー。違反があれば終了コード 1 で失敗させる
set -euo pipefail

SCHEMA='{
  "type": "object",
  "properties": {
    "ok": {"type": "boolean"},
    "issues": {"type": "array", "items": {"type": "string"}}
  },
  "required": ["ok", "issues"]
}'
PROMPT="この diff を、追加した規約に照らしてレビューせよ。"
PROMPT+="違反を issues に1件1行で挙げ、違反がなければ ok を true にせよ。"

git diff origin/main...HEAD | claude --bare -p \
  "$PROMPT" \
  --append-system-prompt-file CLAUDE.md \
  --settings .claude/settings.json \
  --allowedTools "Read" \
  --max-turns 5 \
  --output-format json \
  --json-schema "$SCHEMA" > review.json

jq '.total_cost_usd' review.json
if ! jq -e '.structured_output.ok' review.json > /dev/null; then
  jq -r '.structured_output.issues[]' review.json
  exit 1
fi
