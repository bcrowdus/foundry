## Verifying your work

Before reporting any change done, run each check below and read what it returns. A change is done
only when every one passes.

- **Build:** `[the build command]`
- **Tests:** `[the test command]`
- **Linter:** `[the lint command]`

A check that cannot run is reported as not run, with why, never as passed. A test is never changed
to make it pass. The feature's acceptance criteria are checked separately, at the Test stage of
`feature-run/`.
