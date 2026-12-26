# Duckie Days TEST • resume here

**Checkpoint • 2026-12-26** | Test repository `Peachiepeeps/duck-habit-hub-test` | default branch `main`

Last game revision inspected: [24579a0](https://github.com/Peachiepeeps/duck-habit-hub-test/commit/24579a05045184b1285be472f4afe03da2a1121b). Its commit concerns owner-specific companion visibility. Recheck HEAD before editing. There is also a `dev/oc-lock-line` branch. Do not assume it is the publishing branch.

## Current handoff

- This batch sets up continuity documents only. No game code, save migration or deployment configuration changed. Gameplay, published build and phone behavior have not been verified in this batch.
- [Update 1](docs/duckie-days-update-1/README.md) has existing specifications and confirmed parent preferences. Current index.html loads companion-state.js, companion-abilities.js and companion-home.js. Verify active player behavior before marking features complete. Historical S1 and S2AK records are references, not an installation plan.
- Delivery preference is direct GitHub work in this test repository. Expected test URL to verify: https://peachiepeeps.github.io/duck-habit-hub-test/ . The [ZIP installer](.github/workflows/duckie-days-updates.yml) watches root-level `Duckie-Days-v*-UPDATE-ONLY.zip` pushes and supports manual dispatch. It does not establish which source Pages publishes. Do not dispatch it during an audit.

## Next step • test app update and save isolation audit

1. Identify the actual Pages source and latest deployment. Compare the served test app with current test code. Record any inaccessible evidence. A local preview is insufficient.
2. Trace update detection and offline cache cleanup. At the checkpoint, version.json and the HTML build meta say 24.481, DUCK_HUB_BUILD says 24.410, app.js is referenced as 24.521, and companion-home.js and sw.js as 24.525. Determine which values control refresh before changing anything.
3. Inventory all save readers, writers, imports and cache deletion across Hub, Quest, Task Buddy and other games. The test Hub uses `duckHabitHubSave_v1` and the worker uses `duck-habit-hub-app-` and `duck-habit-hub-media-`. Test and live URL paths can share an origin. Check every module for isolation. Do not delete, migrate or seed from any real save.
4. Report the smallest safe batch and tests for separate test keys, scoped cache cleanup, reliable refresh and preservation of live data. Use a disposable profile with distinct test and production sentinel records. Keep the audit read-only unless implementation has been requested.

After those checks, resume Update 1 from actual repository evidence. Keep unresolved items in [DECISIONS.md](DECISIONS.md).

## December 26 • v24.526 developer profile candidate
Branch dev/test-profile-24-526. Verified game revision 17fb66ab2d3248efbc2b70e546903b831277baae. Verified base 24579a0 on main, Pages run 52009495030 from repository root. This entry supersedes the audit plan above. Direct connector writes returned 403. Uploaded through signed-in GitHub. Verified all 39 files by Git blob ID, including nested game files. No outstanding unpushed game changes. No publishing authorized.
The test profile starts with existing test OC unlocks, normal balances and no copied live data. Save Data includes developer controls, test-only import and separate progress keys. Cloud reminders are disconnected in this build to avoid shared writes. The new worker uses scoped caches. Old installed pages may still use old keys until replaced. Never clear site data.
Local Chromium checked edits across reload, reset and backup restore, rejection of live backups, preservation of dummy live data and offline Hub reload. Media was stubbed. Run test-developer-profile.py from the repository root with Python Playwright and CHROME set to Chromium. Phone, deployed upgrades and artwork remain unverified. Next obtain TEST publishing authorization, recheck main and the branch, then verify the Pages deployment and installed update.
