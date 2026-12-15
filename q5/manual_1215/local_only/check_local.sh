#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
{
  printf '%s\n' 'BEGIN READ ONLY;' 'SHOW shared_buffers;' 'SHOW work_mem;'
  cat local_only/check.sql
  for query in A_supplier.sql B_orders.sql; do
    printf '\n\\echo %s\nEXPLAIN (SETTINGS, COSTS OFF)\n' "$query"
    cat "$query"
  done
  printf '\nROLLBACK;\n'
} | docker exec -i dbqo-pg-2024201568 psql -X -v ON_ERROR_STOP=1 -P pager=off -U student -d tpch_sf10
