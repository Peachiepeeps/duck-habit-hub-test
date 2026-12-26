# Duckie Days TEST • v24.526 published December 26, 2026

Verified game revision [dd4f4d3](https://github.com/Peachiepeeps/duck-habit-hub-test/commit/dd4f4d33a5a59a1872e7db3048a43c20a85eaaed) on main. Owner authorized TEST only. [PR 1](https://github.com/Peachiepeeps/duck-habit-hub-test/pull/1) merged dev/test-profile-24-526 at 427b549. Trees matched. [Pages run 52014595585](https://github.com/Peachiepeeps/duck-habit-hub-test/actions/runs/52014595585) succeeded. All 176 public URL checks matched, covering 170 shell resources, launch URLs, worker and version. Browser upload worked after connector writes returned 403. No unpushed game changes.

## Test profile
Save Data → Developer profile · TEST adjusts coins, Task Bucks, main OC unlocks and inventory. Default test OC unlocks remain. No production seeding. Isolated storage, backups, caches and update detection. Firebase reminders disconnected for TEST. No changes to the live repository or real saves.

## Verification and next step
Disposable mobile-sized Chromium using downloaded served files and stubbed media passed edits across reload, backup/reset/restore, live backup rejection, dummy live save and cache preservation, stale test cache removal and offline Hub reload. This did not verify an installed phone upgrade or artwork.
Next confirm the developer panel on the owner's phone after closing old test tabs and reopening [TEST](https://peachiepeeps.github.io/duck-habit-hub-test/?appVersion=24.526). Never clear site data. Then resume Update 1 against current main, DECISIONS.md and docs/duckie-days-update-1. Check for newer work first. This post-release note is on the development branch.

## v24.527 • dev/companion-controls-24-527
Owner confirmed the v24.526 developer panel worked on the phone. Latest verified published game dd4f4d3. This separate candidate is for review only. The owner approved individual companion controls. Keep existing test unlocks and placements. Fresh companions use the normal locked start. Lock keeps progress, reset requires confirmation and restores introduction eligibility without repeating parent first rewards. Placement goes to the designated owner. Mushi checks the current save structure.
Mobile-sized Chromium with stubbed media passed fresh locked state, inventory, placement, lock with retained progress, reset cancellation, confirmed reset for Para-Para and Mushi, Peepers preservation, reload, original profile, backup isolation and offline Hub. Full introduction playthroughs and phone checks pending. No other game edits pending locally. Next obtain TEST publish approval before merging and verifying Pages.


## Update 1 parent progression • dev/update1-parent-progression
Candidate game revision [bb59af2](https://github.com/Peachiepeeps/duck-habit-hub-test/commit/bb59af2a61b4e69b6973e9e343f6f96b671aa9c5) extends companion-controls candidate 0678bfe89b117aab133ddd289b88345b8d119612; published TEST remains dd4f4d3. No merge or deploy. Four changed source/test files uploaded through authenticated GitHub and all four remote Git blob IDs matched the local tested files. No unpushed game changes.
- Quest accepts either recorded completed parent flag, normalizes it independently and avoids regranting first rewards. Task Buddy and Café also accept either true flag, using only the isolated TEST save. Existing conversations, preferences, assets, and unrelated progression unchanged. Preserved the newer v24.527 Task Buddy script reference and individual companion controls.
- Node companion-state tests 12/12 on the combined changed source subset; original fixture had 3/9 failures because it read the old save key. New tests check independent legacy flags, no first-reward replay, both real profile gates, and dummy live sentinel. Node syntax and diff checks passed. No full browser gameplay or combined candidate phone test yet.
- Prior pending parent playable-Quest rule and reward/scene interruption and failed-commit handling remain unresolved. Next trace and exercise actual parent dialogue/Finish/Continue reward handling and normal companion introductions using disposable TEST fixtures; separately authorize any TEST publish. Do not change production or real saves.
