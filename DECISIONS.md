# Duckie Days • decisions and open questions

Use the latest explicit owner decisions, then these clarifications and the [Update 1 guide](docs/duckie-days-update-1/README.md) including its playtest corrections. Use current code for implementation evidence. A design approval does not mean a feature shipped.

## Confirmed

- Update 1 includes Minako, Osamu and six companions. Reserve the remaining 15 new siblings and Travis for Update 2. Keep the same parent identities, first rewards and progression across updates.
- [Parents](docs/duckie-days-update-1/01-Parents.md) and [confirmed preferences](docs/duckie-days-update-1/02-Preferences.md). Task Buddy gifts and colored ducks apply to parents. Blank regular gifts are Liked. Companion gift rules are separate.
- Shared 5% opportunity. Red Thread weights the target identity 3× before script selection. No extra roll per script. First ordinary repeat is random between the two, then alternate per parent. Special introductions do not change this history.
- [Companions](docs/duckie-days-update-1/03-Companions.md). Recovered gift confirmation template supersedes the older missing-text flag: `Give **[Item Name] xN** to [Companion]?` Bold item and quantity together. Quantity controls below, 1 to min(10, owned), Yes! and top-right X. On success return to the same profile with the approved visual reaction. Full-affection notice: “[Companion name]’s affection is already full, but you can still spoil them with gifts!”
- Mushi’s introduction belongs in the shared Task Buddy Room. Placement remains in Shiyu’s Home Hub. Para-Para has Speed Boost and Swift Momentum. Renji has Attack Boost and Protective Counterattack.
- [Combat](docs/duckie-days-update-1/04-Combat.md) includes the final Mimic, Rare and Jackpot rules. Preserve separate original rolls and protected outcomes. [Save checks](docs/duckie-days-update-1/05-Saves-and-tests.md) and [art inventory](docs/duckie-days-update-1/06-Art.md) are references for targeted work.

- **Approved — independent parent playable Quest progression (Option A, December 27, 2026).** Minako and Osamu each become playable after ten independently completed ordinary Duck Quest reunions, including that parent’s first reunion, excluding special companion introductions. Count only successfully saved completions, never unfinished dialogue or refresh. Preserve evidenced ordinary history and earned progress without guessing missing history or replaying rewards. Each first ordinary reunion still immediately opens that parent’s Task Buddy and Bao Café profiles. Use normal NPC Quest skills/progression and original parent art; preserve unrelated NPC counting and existing rewards.

## Open or provisional

- No approved numerical tap cooldown or debounce recovered. Animation timing is separate. No approved post-gift sentence recovered. Do not invent values or change existing behavior without checking.
- Stage 1 was archived. Its historical Git SHA and branch were not verified. Do not assume an old checkpoint is the current branch.

## Test profile
The owner selected Option C on December 26, 2026. The separate developer profile has editable coins, Task Bucks, main character unlocks and inventory. Never initialize it from production data.

## Individual companion controls
Approved in the separate TEST developer profile for all six companions. Offer lock, unlock, placement and individual reset for natural introduction testing. These controls never belong in the live game.

## Battle controls and Shiny Save (December 28, 2026)

- Owner requested all existing active companion banners below the battle commands, so Attack remains immediately beneath battle text. Preserve abilities, portraits, and existing victory notices.
- Owner requested an emergency Shiny Save when a catchable shiny appears and the player has no Pon and cannot afford any Pon. Use the existing basic Lil Pon (currently 50 Pink Coins; existing shiny capture is guaranteed). Show “[Active character] has given you an extra pon! Go ahead and use it!” with an Okay! button. The gifted Pon is used immediately for this encounter, never banked, and costs no coins or owned inventory. Preserve normal catch animation, Buddy Book, Buddy Box and card rewards; do not change shiny odds, prices, ordinary catches or direct minigame reward mechanics.

## Compact battle companion HUD (December 28, 2026)

- Owner's latest screenshot supersedes the bottom-banner layout: show active placed companion portraits beneath the adventuring OC's HP meter, in one compact color-coded row (Momoko order Para-Para, Renji, Nemu-Nemu, Mimori). Keep the HP number readable; allow it to wrap below the row where necessary. Increase battlefield height when companions are active to accommodate the sprites; retain floor anchoring, original artwork and command order. Tapping a companion opens a dismissible read-only window with its current bonus percentages and existing readiness states; Peepers displays the already-selected boost, never selects a new one from the popup. Preserve original combat, Shiny Save, victory notes, rewards and saves. No changes to inactive companions or normal non-companion battle layout.
