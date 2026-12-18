#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

swift test --filter EngineTests.testShared
npm --prefix web test --workspace=@mactuner/core -- shared-contract.test.ts
