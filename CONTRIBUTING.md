# Contributing

Thanks for helping! Keep it simple:

1. **Ideas and bugs:** open an [issue](../../issues). A screenshot and the XDF name help a lot.
2. **Code:** fork, make a branch, open a pull request. Small PRs are easiest to review.
3. **Build:** `./build_app.sh` builds the native app. See below for the CI equivalents, which use synthetic inputs.
4. **UI text:** use German keys in `Localization/*.lproj/Localizable.strings` and provide English translations. Run `node scripts/build-locales.mjs` after changing native strings or web translation sources. Do not regenerate the native tables wholesale with `translations.py`; it predates newer entries in the checked-in tables.
5. **Never commit** XDF or BIN files of real control units.

## Checks before merging

`CI / All checks passed` is required on PRs to `main`. Open the workflow to see the failed job, its logs, and available diagnostic artifacts. Docs-only changes run repository and workflow checks; other PRs also build and test macOS, iPad Simulator, Web, Linux, and Windows. Nightly runs bypass dependency/build caches and also test Firefox and WebKit. `Release validation` builds unsigned packages on `v*` tag pushes and can be run manually; packages are available from the workflow run. Signing and publishing are handled separately.

Run the relevant checks locally:

| Area | Commands from the repository root |
| --- | --- |
| Fast Swift engine loop | `./scripts/tdd.sh` on macOS |
| Native integration and Swift regressions | `bash scripts/ci/test-swift.sh` on macOS; CI pins Xcode 26.5 |
| iPad | Follow [the simulator build instructions](iPad/README.md) |
| Web | `npm ci --prefix web` then `bash scripts/ci/test-web.sh` (Node 24) |
| Browser | After the web build: `npm --prefix web exec -w @mactuner/studio -- playwright install chromium` and `npm --prefix web run test:browser -w @mactuner/studio -- --project=chromium` |
| Shared engine contract | After `npm ci --prefix web`, run `bash scripts/ci/test-parity.sh` on macOS |
| Rust | After the web build, in `web/apps/studio/src-tauri`: `cargo fmt --all -- --check`, `cargo clippy --locked --all-targets -- -D warnings`, and `cargo test --locked` |
| Localization | `python3 scripts/ci/validate-localization.py` and `node scripts/build-locales.mjs` |
| Repository and workflows | `bash scripts/ci/check.sh` (requires `actionlint`, `shellcheck`, and `zsh`) |

The native CLI smoke tests use `Samples/all_datatypes.xdf` and generate both binary inputs in a temporary directory. `Tests/Fixtures/parity.json` supplies expected values for both Swift XCTest and Web Vitest. Keep these fixtures synthetic and update shared expectations in one place.
