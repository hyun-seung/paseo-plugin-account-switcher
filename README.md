# Current CLI usage regression: live UI evidence

For [Account Switcher PR #67](https://github.com/dutchakdev/paseo-plugin-account-switcher/pull/67), candidate commit `1ba80489e3ae8a3c5d415ae23e8413bfa0d48397`.

Tested on macOS with an isolated, running Paseo 0.18.2 daemon and its bundled web client (Chromium through Orca). The UI and usage RPC are real. The plugin harness loads an unmodified copy of `server/paseo-usage.ts` and deterministic synthetic registry/snapshot data instead of starting AccountController or authenticating to a provider.

Fixtures contain a current Codex login, two saved copies of that same identity, and a different work login. Usage values 17% and 63% are fictional. No real credentials, accounts, projects or agent sessions are used. Only this test daemon was configured; the user's installed plugin was not replaced.

## Observed results

| Check | Result |
| --- | --- |
| Original 0.11.2 module with switching on | Only QA Work appears; the current login and both saved copies are absent |
| Candidate module, same fixtures and UI | QA Personal and QA Work each appear once; no third duplicate card |
| Sidebar | Both weekly percentages appear |
| Pin controls | Unpinning and re-pinning the weekly window changes the summary; both values remain after page reload |
| 390 × 844 compact viewport | Sidebar shows both values and the usage action remains accessible |
| Integration disabled | Plugin reports only QA Work, leaving the default login to the built-in source |
| Both managed copies need sign-in | Plugin reports Current CLI · Codex as fallback plus QA Work |
| Restored fixtures | QA Personal and QA Work return, with stable report IDs |
| Browser console | Two React Native Web animation fallback warnings; no error entries |

The original failure on the installed daemon was investigated separately. This fixture verifies discovery → real daemon report → real UI rendering/pinning. It does **not** verify real provider authentication, account switching, native iOS/Android clients, or an older daemon's cross-source deduplication.

Screenshots are unedited and show the real app in Korean:

- [Before](before.png): one card and one sidebar value.
- [After](after.png): two cards and two sidebar values.
- [After page reload](after-reload.png): sidebar retains both values.
- [Compact](compact.png): both values at 390px width.

## Reproduce

Use a checkout of the PR branch with its normal build/check already passing, and the official Paseo 0.18.2 CLI. `prepare.py` creates a new, isolated directory and refuses an existing target.

```sh
python3 prepare.py /path/to/paseo-plugin-account-switcher /tmp/paseo-usage-proof
```

It creates a local plugin from the production usage module, synthetic fixture data, and a daemon config bound to `127.0.0.1:6879`, with all agent providers and relay disabled. The generated config deliberately has `pluginsEnabled: false`. After explicitly consenting to trusted plugin execution for this test daemon only, enable that field. Start a foreground daemon with its own HOME/user directory as well as PASEO_HOME so it cannot discover your real CLI logins. Do not point these commands at your everyday daemon.

```sh
python3 /tmp/paseo-usage-proof/run-daemon.py /path/to/paseo
# In another terminal:
paseo --host 127.0.0.1:6879 plugin install /tmp/paseo-usage-proof/plugin
paseo --host 127.0.0.1:6879 usage ls --json
```

Open `http://127.0.0.1:6879/`, skip onboarding, and open Usage at the sidebar bottom. Compare the original module by copying the included `before-paseo-usage.ts` over the test plugin's `server/paseo-usage.ts`, reloading **only** `usage-regression-qa`, and reloading the page. Restore the candidate by re-running that copy from the PR checkout. The test plugin never sends a model message.

If a packaged Desktop CLI cannot locate its web build, add `PASEO_WEB_UI_DIST_DIR` to the generated runner's environment with the path to that same version's `app-dist` directory.

Stop the foreground test daemon with Ctrl-C when finished.
