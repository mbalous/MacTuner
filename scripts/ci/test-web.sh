#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../web"

npm run typecheck
npm test
npm run build
