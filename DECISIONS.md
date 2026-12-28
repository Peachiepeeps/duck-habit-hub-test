# Duckie Days • decisions and open questions

Use the latest explicit owner decisions, then these clarifications and the [Update 1 guide](docs/duckie-days-update-1/README.md) including its playtest corrections. Use current code for implementation evidence. A design approval does not mean a feature shipped.

## Confirmed

- Update 1 includes Minako, Osamu and six companions. Reserve the remaining 15 new siblings and Travis for Update 2. Keep the same parent identities, first rewards and progression across updates.
- [Parents](docs/duckie-days-update-1/01-Parents.md) and [confirmed preferences](docs/duckie-days-update-1/02-Preferences.md). Task Buddy gifts and colored ducks apply to parents. Blank regular gifts are Liked. Companion gift rules are separate.
- Shared 5% opportunity. Red Thread weights the target identity 3× before script selection. No extra roll per script. First ordinary repeat is random between the two, then alternate per parent. Special introductions do not change this history.
- [Companions](docs/duckie-days-update-1/03-Companions.md). Recovered gift confirmation template supersedes the older missing-text flag: `Give **[Item Name] xN** to [Companion]?` Bold item and quantity together. Quantity controls below, 1 to min(10, owned), Yes! and top-right X. On success return to the same profile with the approved visual reaction. Full-affection notice: “[Companion name]’s affection is already full, but you can still spoil them with gifts!”
- Mushi’s introduction belongs in the shared Task Buddy Room. Placement remains in Shiyu’s Home Hub. Para-Para has Speed Boost and Swift Momentum. Renji has Attack Boost and Protective Counterattack.
- [Combat](docs/duckie-days-update-1/04-Combat.md) includes the final Mimic, Rare and Jackpot rules. Preserve separate original rolls and protected outcomes. [Save checks](docs/duckie-days-update-1/05-Saves-and-tests.md) and [art inventory](docs/duckie-days-update-1/06-Art.md) are references for targeted work.

## Open or provisional

- No approved numerical tap cooldown or debounce recovered. Animation timing is separate. No approved post-gift sentence recovered. Do not invent values or change existing behavior without checking.
- **Open — parent playable Quest progression.** Provisional owner preference was to exclude special parent introductions from the ten-interaction playable counter. The 24.527 candidate actually excludes all parent scene completions from that counter and omits Minako/Osamu from the playable roster. Decide explicitly whether to make each parent playable after ten completed ordinary reunions (recommended; first counts, special intro excluded), defer playable parents, or count the special introductions too. Preserve earned progress, immediate first-reunion Task Buddy/Bao Café unlocks, normal other NPC counting and existing rewards. No implementation/retroactive reconstruction until clarified.
- Stage 1 was archived. Its historical Git SHA and branch were not verified. Do not assume an old checkpoint is the current branch.

## Test profile
The owner selected Option C on December 26, 2026. The separate developer profile has editable coins, Task Bucks, main character unlocks and inventory. Never initialize it from production data.

## Individual companion controls
Approved in the separate TEST developer profile for all six companions. Offer lock, unlock, placement and individual reset for natural introduction testing. These controls never belong in the live game.
