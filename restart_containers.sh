#!/bin/bash

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

dirs=(
  "$BASE_DIR"
  "$BASE_DIR/codes/helper_apis/automation_api"
  "$BASE_DIR/codes/helper_apis/balance_calc"
  "$BASE_DIR/codes/helper_apis/bsa_non_true"
  "$BASE_DIR/codes/helper_apis/cumulative_report"
  "$BASE_DIR/codes/helper_apis/date_trim_api"
  "$BASE_DIR/codes/helper_apis/experian_info_extraction"
)

for dir in "${dirs[@]}"; do
  cd "$dir" || continue
  [ -f docker-compose.yml ] && docker-compose down && sudo docker-compose up -d
done