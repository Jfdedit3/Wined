#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Retry transient Maven rate limits only; real build/test failures remain fatal.
set -euo pipefail
log=$(mktemp)
trap 'rm -f "$log"' EXIT
for attempt in 1 2 3; do
  set +e
  bash gradlew "$@" 2>&1 | tee "$log"
  statuses=("${PIPESTATUS[@]}")
  set -e
  if (( statuses[1] != 0 )); then exit "${statuses[1]}"; fi
  if (( statuses[0] == 0 )); then exit 0; fi
  if (( attempt == 3 )) || ! grep -Eqi 'Received status code 429|HTTP (error )?429|429 Too Many Requests' "$log"; then
    exit "${statuses[0]}"
  fi
  delay=$((attempt * 30))
  echo "::warning::Dependency repository rate limit (HTTP 429); retrying in ${delay}s with downloaded dependencies retained."
  sleep "$delay"
done
