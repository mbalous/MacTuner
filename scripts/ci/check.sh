#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

python3 scripts/ci/validate-repository.py
python3 scripts/ci/validate-localization.py
actionlint
shellcheck scripts/release-local.sh scripts/tdd.sh scripts/ci/*.sh
zsh -n build_app.sh
zsh -n scripts/notarize.sh
zsh -n scripts/mactuner
