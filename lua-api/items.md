---
domain: lua-api/items
tags: [lua, luabind, lua-api, inventory, items, artefacts, condition]
sources: [src/xrGame/inventory_item_script.cpp, src/xrGame/InventoryOwner_script.cpp, src/xrGame/InventoryOwner.h, src/xrGame/InventoryOwner.cpp, src/xrGame/InventoryBox_script.cpp, src/xrGame/InventoryBox.cpp, src/xrGame/script_game_object_script.cpp, src/xrServerEntities/inventory_space.h, src/xrGame/CustomOutfit_script.cpp, src/xrGame/CustomOutfit.h, src/xrGame/CustomOutfit.cpp, src/xrGame/ActorHelmet.h, src/xrGame/StalkerOutfit.cpp, src/xrGame/artefact_script.cpp, src/xrGame/Artefact.h, src/xrGame/Artefact.cpp, src/xrGame/torch_script.cpp, src/xrGame/eatable_item_script.cpp, src/xrGame/eatable_item.h, src/xrGame/eatable_item.cpp, src/xrGame/FoodItem_script.cpp, src/xrGame/BottleItem_script.cpp, src/xrGame/BottleItem.cpp, src/xrGame/medkit_script.cpp, src/xrGame/antirad_script.cpp, src/xrGame/script_game_object4.cpp]
related: [lua-api/_overview.md, lua-api/game-object-items.md, lua-api/weapons.md, lua-api/conditions.md, flows/item-base.md, flows/inventory.md, flows/outfit-helmet.md, flows/detector-artefact.md, flows/consumables-explosives.md, flows/actor-menu-inventory-ui.md, flows/items-weapons-outfits-configs.md]
updated: 2026-12-08
verified: code
---

# Lua API — inventory items, owners, boxes, outfits, artefacts, consumables

Item-class exports for non-weapon items plus the inventory owner/box classes and the `inventory` slot
enum. Get them from a `game_object` with `obj:cast_InventoryItem()`, `cast_InventoryOwner()`,
`cast_InventoryBox()`, `cast_CustomOutfit()` (e.g. on `db.actor:get_current_outfit()`), `cast_Helmet()`,
`cast_Artefact()`, `cast_EatableItem()`, `cast_Medkit()`, `cast_Antirad()`, `cast_FoodItem()`,
`cast_BottleItem()`; each returns nil when the object is not of that class. Most per-item state (condition,
cost, weight, uses, artefact properties) is also reachable as game_object methods: lua-api/game-object-items.md.
Caveat: `CMedkit`, `CAntirad`, `CFoodItem`, `CBottleItem` register `CGameObject` as their Lua base, not
`CEatableItem`, so use `cast_EatableItem()` for the uses/weight members.

## Inventory slots (`inventory` enum)

- `inventory.no_active` 0 — no active slot.
- `inventory.knife` 1, `slot_2` 2 (pistol), `slot_3` 3 (rifle), `grenade` 4, `binocular` 5, `bolt` 6 — weapon slots.
- `inventory.outfit` 7, `pda` 8, `detector` 9, `torch` 10, `artefact` 11, `helmet` 12, `backpack` 13 — equipment slots.
- `inventory.custom_1` .. `custom_5` 14..18 — extra slots (`MORE_INVENTORY_SLOTS` build define, on in this repo).
- `inventory.last` 18 — highest slot index (13 without the extra slots).

## CInventoryItem

- `CInventoryItem` — registered with no members; `cast_InventoryItem()` is useful as an "is an inventory item" test. Item properties are game_object methods.

## CInventoryOwner (actor, stalkers, traders)

- `IconName() → string` — character icon texture from the character profile.
- `get_money() → number` — owner's money.
- `EnableTalk()` / `DisableTalk()` / `IsTalkEnabled() → bool` — whether the owner can be talked to.
- `EnableTrade()` / `DisableTrade()` / `IsTradeEnabled() → bool` — whether trading is allowed.
- `EnableInvUpgrade()` / `DisableInvUpgrade()` / `IsInvUpgradeEnabled() → bool` — whether the owner offers upgrades.
- `GetTalkPartner() → CInventoryOwner` — current talk partner, nil if none.
- `OfferTalk(owner) → bool` — start talking with another CInventoryOwner; false if talk disabled or either side is dead.
- `StartTalk(owner, start_trade)` — set the talking flag and partner only; opens no UI; pass both args.
- `StopTalk()` — clear the partner and close the talk window if shown.
- `IsTalking() → bool` — talking flag.
- `deadbody_can_take(bool)` / `deadbody_can_take_status() → bool` — on a corpse: false stops the actor moving items into the body; no-op while alive.
- `deadbody_closed(bool)` / `deadbody_closed_status() → bool` — on a corpse: true blocks opening it for search; no-op while alive.

## CInventoryBox (stashes, containers)

- `can_take() → bool` / `set_can_take(bool)` — false stops the actor moving items into the box; synced to the server entity.
- `set_closed(closed, reason)` — lock/unlock opening; `reason` becomes the use tip text ("" restores `inventory_box_use`). Read the state via game_object methods.

## CCustomOutfit (body armour)

- `m_fPowerLoss` (rw, number) — stamina loss factor (`power_loss`, 0..1).
- `m_additional_weight` (rw, number) — added to the actor's max carry and max walk weight while worn.
- `m_additional_weight2` (rw, number) — added to max carry weight for non-actor owners (base `CInventoryOwner::MaxCarryWeight`).
- `m_fHealthRestoreSpeed` / `m_fRadiationRestoreSpeed` / `m_fSatietyRestoreSpeed` / `m_fPowerRestoreSpeed` / `m_fBleedingRestoreSpeed` (rw, number) — per-second restore rates applied while worn.
- `bIsHelmetAvaliable` (ro, bool) — a helmet can be worn with this outfit (`helmet_avaliable`).
- `bIsBackpackAvaliable` (ro, bool) — a backpack can be worn with this outfit (`backpack_avaliable`).
- `BonePassBullet(bone_id) → number` — 1 if bullets pass through armour on that bone, else 0.
- `get_HitFracActor() → number` — fraction of hit passed to the wearer (bone protection `hit_fraction_actor`).
- `get_artefact_count() → number` — artefact belt slots; passed through `_G.CCustomOutfit_get_artefact_count(n)` if defined.
- `GetDefHitTypeProtection(hit_type) → number` — protection for a hit type (number from the `hit` class enum) × outfit condition.
- `GetHitTypeProtection(hit_type, element) → number` — protection × bone factor; the wrapper casts the `element` string pointer to a bone id, so the bone factor is unreliable — prefer `GetDefHitTypeProtection`.
- `GetBoneArmor(bone_id) → number` — armour class of that bone.

## CHelmet

- `m_fPowerLoss` (rw, number) — stamina loss factor.
- `m_fHealthRestoreSpeed` / `m_fRadiationRestoreSpeed` / `m_fSatietyRestoreSpeed` / `m_fPowerRestoreSpeed` / `m_fBleedingRestoreSpeed` (rw, number) — per-second restore rates applied while worn.
- `get_HitFracActor() → number` — fraction of hit passed to the wearer.
- `GetDefHitTypeProtection(hit_type) → number` — protection for a hit type × helmet condition.
- `GetHitTypeProtection(hit_type, element) → number` — same `element` string-to-bone cast problem as the outfit version.
- `GetBoneArmor(bone_id) → number` — armour class of that bone.

## CStalkerOutfit

- `CStalkerOutfit` — NPC outfit class, constructor only; use `cast_CustomOutfit()` for members.

## CArtefact

- `m_fHealthRestoreSpeed` / `m_fRadiationRestoreSpeed` / `m_fSatietyRestoreSpeed` / `m_fPowerRestoreSpeed` / `m_fBleedingRestoreSpeed` (rw, number) — per-second effects on the actor while on the belt, scaled by artefact condition.
- `m_additional_weight` (rw, number) — actor max carry/walk weight bonus while on the belt, scaled by condition.
- `AdditionalInventoryWeight() → number` — returns `m_additional_weight`.
- `m_bCanSpawnZone` (rw, bool) — artefact has an activation zone (listed in `artefact_spawn_zones`).
- `CanBeActivated() → bool` — returns `m_bCanSpawnZone`.
- `ActivateArtefact()` — start the activation (spawns its anomaly zone); the artefact must be in an inventory and activatable.
- `FollowByPath(path_name, start_idx, force)` — move a detector-hidden artefact along a patrol path with `force` (vector); no-op for normal artefacts.
- `SwitchVisibility(bool)` — show/hide a detector-hidden artefact; no-op for normal artefacts.
- `GetAfRank() → number` — `af_rank` from the section.
- `CMercuryBall`, `CBlackDrops`, `CBlackGraviArtefact`, `CBastArtefact`, `CDummyArtefact`, `CZudaArtefact`, `CThornArtefact`, `CFadedBall`, `CElectricBall`, `CRustyHairArtefact`, `CGalantineArtefact`, `CGraviArtefact` — artefact subclasses (Lua base CArtefact), constructor only.

## Detectors, PDA, torch

- `CSimpleDetector`, `CAdvancedDetector`, `CEliteDetector`, `CScientificDetector` — detector classes, constructor only; no cast exists, use game_object methods on `item_in_slot(inventory.detector)`.
- `CPda` — PDA class, constructor only.
- `CTorch` — torch class, constructor only; torch control is on game_object (`set_color_animator`, etc.).

## CEatableItem (food, drinks, medicine)

- `Empty() → bool` — no uses left.
- `CanDelete() → bool` — item is removed after its last use (`m_bRemoveAfterUse`).
- `GetMaxUses() → number` / `GetRemainingUses() → number` — use counts.
- `SetRemainingUses(n)` — set remaining uses; ignored if above the maximum.
- `m_bRemoveAfterUse` (rw, number) — remove when used up (BOOL, 0/1).
- `m_fWeightFull` (rw, number) / `m_fWeightEmpty` (rw, number) — weight at full and zero uses.
- `Weight() → number` — interpolated between empty and full weight by remaining uses (multi-use items).
- `Cost() → number` — section cost.

## Consumable subclasses

- `CMedkit`, `CAntirad`, `CFoodItem` — consumable classes, constructor only (see the Lua-base caveat above).
- `CBottleItem` — breakable bottle, constructor plus:
- `BreakToPieces()` — play break sound and particles, then destroy the object.

## Deeper

- `src/xrGame/InventoryOwner_script.cpp`, `InventoryOwner.h` (`CInventoryOwner`) — talk/trade flags, corpse flags.
- `src/xrGame/InventoryBox.cpp` (`CInventoryBox::set_closed`, `SE_update_status`) and `ui/UIActorMenuDeadBodySearch.cpp` (`CUIActorMenu::ToDeadBodyBag`) for what `can_take` blocks.
- `src/xrGame/script_game_object_script.cpp` — the `inventory` slot enum; values in `src/xrServerEntities/inventory_space.h` (`EInventorySlots`).
- `src/xrGame/CustomOutfit_script.cpp` — outfit and helmet registration incl. the hit-protection wrappers.
- `src/xrGame/artefact_script.cpp`, `Artefact.cpp` (`CArtefact::ActivateArtefact`, `FollowByPath`).
- `src/xrGame/eatable_item.h` / `eatable_item.cpp` (`CEatableItem::Weight`).
- `src/xrGame/script_game_object4.cpp` — `SPECIFIC_CAST` and the consumable casts.

## Maintenance

- Re-scan `inventory_item_script.cpp`, `InventoryOwner_script.cpp`, `InventoryBox_script.cpp`, `CustomOutfit_script.cpp`, `StalkerOutfit.cpp`, `artefact_script.cpp`, `torch_script.cpp`, `eatable_item_script.cpp`, `FoodItem_script.cpp`, `BottleItem_script.cpp`, `medkit_script.cpp`, `antirad_script.cpp`, and the `inventory` enum block in `script_game_object_script.cpp`.
- If `GetHitTypeProtection_CurrentOutfit` / `_CurrentHelmet` get fixed to take a bone id, update both protection lines.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff it against this file (see lua-api/_overview.md).
