#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

fixtures=$(mktemp -d)
trap 'rm -rf "$fixtures"' EXIT
python3 Tests/Fixtures/generate.py "$fixtures"

MACTUNER_XDF="$PWD/Samples/all_datatypes.xdf" \
  MACTUNER_BIN="$fixtures/stock.bin" MACTUNER_CMP="$fixtures/compare.bin" ./build_app.sh
app=build/MacTuner.app
lipo "$app/Contents/MacOS/MacTuner" -verify_arch arm64 x86_64
plutil -lint "$app/Contents/Info.plist" "$app/Contents/Resources/"*.lproj/Localizable.strings
codesign --verify --strict "$app"
"$app/Contents/MacOS/MacTuner" --self-test
swift test
