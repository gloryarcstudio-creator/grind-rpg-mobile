#!/bin/bash
# сборка и снимки параллельно: shoot.sh скрипт сцена сцена … (BUILD=0 — без сборки)
cd "$(dirname "$0")"; js=$1; shift; [ "$BUILD" = 0 ] || bash WebPreview/build.sh || exit 1
n=0; for x in "$@"; do n=$((n+1)); (PORT=$((8170+n)) timeout 110 node $js $x 2>&1 | grep -v "GL Driver") & done; wait
