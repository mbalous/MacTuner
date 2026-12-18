# Working on MacTuner

- Branch from the current `main` and open a focused PR. Treat `CI / All checks passed` as the merge gate; update the branch if `main` advances.
- Read [CONTRIBUTING.md](CONTRIBUTING.md#checks-before-merging) and run the checks relevant to the change. Report any checks you could not run and use the GitHub-hosted jobs for other platforms.
- Add a regression test for a bug fix. Test the behavior through its normal entry point and document intentional changes in the PR. Fix the cause of a test failure; do not weaken or disable the check to make CI green.
- For shared engine behavior, check the Swift and TypeScript implementations together. Update both when the contract changes and add a shared vector in `Tests/Fixtures/parity.json` where possible.
- Use deterministic synthetic data. Never commit real ECU firmware, definitions, projects containing firmware, or generated build and test artifacts.
- Keep signing keys and release credentials out of the repository and PR workflows.
