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

## New content update (December 28, 2026 — owner approved)

- Start separate development branch from stable v24.532. First add 18 original Task Buddy gifts (Shaved Ice, Rainbow Brownie, Game Controller, Ribbon, Paintbrush, Knife, Sleep Mask, Love Potion, Shark Plush, Chocolate Kiss, Bandage, Hot Pepper, Burger, Pizza, Chocolate Milk, Milk, Strawberry Milk, Clipboard), using existing 2 Duck Buck shops, inventory, decor and gifting rules. No assigned preferences means neutral. New entries initialize at zero, so existing players' inventory and currencies are neither replaced nor granted free stock. Keep the existing independent Task Buddy and Home Hub inventory systems. Character-specific love letters remain human gifts; exclude those IDs and metadata from companion selection and guard confirmation/consumption. Generic Love Letter is not an OC-specific letter.
- Super Rare: all non-Fabled cards may upgrade to SR; Rare → SR costs 250 Dust; SR cannot upgrade to Fabled. 1% ordinary pack rarity slot and 2% eligible completed Duck Quest character reunion rewards; use original centered SR artwork where supplied and existing artwork otherwise. Fabled mechanics remain unchanged.
- Fuwa-Fuwa (Angel), sakura pink, unlock on 50 completed Task Buddy requests, manual Home Hub placement. Favorites Flower/Bouquet/Parfait; dislikes Champagne/Gummy Bear/Limes. Petal Protect guaranteed once per run against a defeating direct attack, leaving 5/10/15/20/25% max HP at 0/250/500/750/1000 affection.
- Pep (Peep), brown, unlock on collecting 50 distinct ducks, manual Home Hub placement. Favorites Lollipop/Lemon/Pudding; dislikes Water/Mushroom. Warm Comfort reduces incubation duration by 10/15/20/25/30% at the same affection thresholds, across all six nests and egg types globally while placed; show Hatchery icon. Preserve accumulated fractional progress through placement, removal, tier changes and offline elapsed time, with no toggle abuse. No battle bonus or odds changes.
- Use only original Archive(1).zip artwork, retain existing hidden-until-unlocked and companion gift/tap/affection rules. Add TEST controls, run isolated disposable TEST regressions, preserve legacy saves. No deployment without express authorization.

### SR integration details (implementation of prior approval)
- Keep existing card identity, base pull rarity, variant/Holo/duplicate ledgers and dust costs. SR pack/reunion pulls award one copy through the existing grant path and set its display rarity to SR. The ordinary third slot uses 68.5% Common, 1% SR, 25% Uncommon, 5% Rare, 0.5% Fabled; Special/God packs and Daily Shop rolls unchanged. The SR slot chooses from non-Fabled catalog entries. Six original SR-only illustrations have independent IDs (Momoko x Travis, Shiyu x Yukine, Pep, Peepers, Fuwa-Fuwa, Mushi) and do not unlock characters or companions; existing Fabled versions remain independent. Native SR-only duplicate conversion uses existing Rare 25 Dust rate, no change to existing cards' base conversion. SR filter includes crafted and pulled SR cards.
- Each eligible completed character scene has one 2% extra-card opportunity, selecting from its existing participating character identities and matching duo art where supplied. Special companion introductions are excluded. Momoko x Travis art is pack-accessible but no unreleased Travis scene is introduced. The original standard scene rewards remain unchanged. Parent reward and SR write are atomic; non-parent SR success stages original rewards in one commit; saved Shiyu boss receipts persist SR choice together with original reunion identity. Existing already-saved old boss receipts without SR choice receive no retrospective roll.
- Exact PNG bytes and centered opaque bounds follow the supplied 365×512 SR example without additional overlaid name/number text; ordinary fallback uses existing card/variant art. No release/cache version bump until publication.
