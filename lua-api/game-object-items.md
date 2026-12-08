---
domain: lua-api/game-object-items
tags: [lua, luabind, lua-api, inventory, items, weapons, trade, upgrade]
sources: [src/xrGame/script_game_object_script.cpp, src/xrGame/script_game_object_script2.cpp, src/xrGame/script_game_object_script3.cpp, src/xrGame/script_game_object.h, src/xrGame/script_game_object.cpp, src/xrGame/script_game_object2.cpp, src/xrGame/script_game_object3.cpp, src/xrGame/script_game_object4.cpp, src/xrGame/script_game_object_inventory_owner.cpp, src/xrGame/script_game_object_use2.cpp, src/xrGame/HudItem.cpp, src/xrGame/Weapon.cpp]
related: [lua-api/_overview.md, lua-api/game-object-core.md, lua-api/game-object-npc.md, lua-api/game-object-actor-social.md, lua-api/callbacks.md, lua-api/weapons.md, lua-api/items.md, flows/cscript-game-object.md, flows/inventory.md, flows/item-base.md, flows/weapon-hierarchy-addons.md, flows/weapon-state-machine.md, flows/trade-economy.md, flows/upgrade-system.md, flows/detector-artefact.md, flows/consumables-explosives.md]
updated: 2026-12-08
verified: code
---

# Lua API — game_object: inventory, items, weapons

`game_object` methods that deal with inventories (owner side: actor, stalkers, traders), inventory boxes,
dead bodies, trade parameters, upgrades, and per-item state (condition, cost, weight, ammo, addons, HUD
motions, fire points, artefact properties), plus the item casts. Get objects with `db.actor`,
`level.object_by_id(id)`, `npc:object("section")`, `npc:item_in_slot(n)` or `npc:active_item()`; all
calls need the object online. Most methods smart-cast to the needed engine class and, on the wrong type,
log a "cannot access class member" error and return 0/false/nil — but the artefact getters/setters
`THROW` (assert) on a non-artefact, and `money`/`give_money`/`transfer_money` assume an inventory owner.
Inventory moves are sent as network events, so the result is visible a frame later, not on return.
NPC weapon *selection* AI (`set_item`, `best_weapon`, `can_select_weapon`, strapping) is in
`lua-api/game-object-npc.md`; item class methods after a cast are in `lua-api/items.md` / `lua-api/weapons.md`.

## Inventory iteration & lookup

- `inventory_for_each(func)` — calls `func(item, owner)` for every available item of an owner; `true` stops.
- `iterate_inventory(func, obj)` — calls `func(obj, item)` for every item (all containers); `true` stops.
- `iterate_ruck(func, obj)` — same, ruck (backpack) items only.
- `iterate_belt(func, obj)` — same, belt items only.
- `iterate_inventory_box(func, obj)` — same over an inventory box's contents (box only; skips offline ids).
- `object(section)` / `object(index)` — first item of that section (owner or box) / item at inventory index (owner only); nil if none.
- `object_id(id) → game_object` — the item with that id if the owner or box holds it, else nil.
- `object_count() → number` — number of items in an owner's inventory (0 for non-owners).
- `active_item() → game_object` — item in the active slot, nil if hands empty.
- `item_in_slot(slot) → game_object` — item in inventory slot `slot`, nil if empty.
- `active_slot() → number` / `activate_slot(slot)` — read / switch the active slot.
- `is_on_belt(item) → bool` — whether `item` is on this owner's belt.
- `item_on_belt(index) → game_object` — belt item at 0-based `index`; nil and error if out of range.
- `belt_count() → number` — number of items on the belt.
- `get_inv_weight() → number` — total weight of the owner's inventory (0 for non-owners).

## Moving items

- `drop_item(item)` — owner drops `item` into the world.
- `drop_item_and_teleport(item, pos)` — drop, then move the dropped item to `pos`.
- `transfer_item(item, to)` — move `item` from this owner to inventory owner/box `to`.
- `take_item(item)` — take `item` from its parent owner/box, or pick it up from the world if parentless.
- `make_item_active(item)` — put `item` in its base slot (old occupant to ruck) and activate that slot.
- `move_to_ruck(item)` — move to ruck; no-op if it cannot go there.
- `move_to_slot(item, slot, [no_activate])` — put into `slot`, evicting the occupant to ruck; no slot-validity check.
- `move_to_belt(item)` — move to belt; no-op if it cannot go there.
- `mark_item_dropped(item, flag)` / `marked_dropped(item) → bool` — set/read the item's "dropped manually" flag.
- `eat(item)` — owner consumes `item` (eatable/medkit use through the inventory).
- `use(user) → bool` — run this object's use action for `user`; if `user` is the actor and this is a box or inventory owner, opens the loot UI.

## Money

- `money() → number` — owner's money.
- `give_money(n)` — add `n` (may be negative); clamped to 0..u32 max.
- `transfer_money(n, to)` — move `n` from this owner to `to`; error and no-op if not enough money.

## Trade & upgrades

- `start_trade(actor)` — open the trade window between `actor` and this trader; arg must be the actor.
- `start_upgrade(actor)` — open the upgrade (mechanic) window with this NPC; arg must be the actor.
- `item_allow_trade(item)` / `item_deny_trade(item)` — mark an owner's item tradeable / untradeable.
- `buy_condition(ini, section)` / `buy_condition(friend_f, enemy_f)` — this owner's buy price table from ini / default factors.
- `sell_condition(ini, section)` / `sell_condition(friend_f, enemy_f)` — same for selling.
- `show_condition(ini, section)` — which items this trader shows, from an ini section.
- `buy_supplies(ini, section)` — spawn trader supplies listed in the ini section.
- `buy_item_condition_factor(f)` — trade parameter: how item condition scales buy price.
- `buy_item_exponent(f)` / `sell_item_exponent(f)` — trade parameter exponents for buy / sell prices.
- Global `buy_condition(...)`, `sell_condition(...)`, `show_condition(ini, section)` — same overloads, set the default trade parameters (no object).
- `install_upgrade(section) → bool` — install an upgrade on this item; false if section missing or install fails.
- `has_upgrade(section) → bool` — whether the item has the upgrade installed.
- `iterate_installed_upgrades(func)` — calls `func(upgrade_section, item)` per installed upgrade; `true` stops.

## Item properties

- `cost() → number` — item cost (base, with upgrades).
- `condition() → number` / `set_condition(v)` — item condition 0..1 (setter applies the difference via ChangeCondition).
- `weight() → number` / `set_weight(w)` — item weight.
- `mass() → number` — physics-shell mass; -1 if the object has none.
- `get_inv_grid_rect() → Frect` — inventory icon rect in grid cells: x1,y1 position, x2,y2 width/height.
- `get_upgr_icon_rect() → Frect` — upgrade icon rect, same layout.
- `get_remaining_uses() → number` / `set_remaining_uses(n)` — portions left on an eatable item (0 for others).
- `get_max_uses() → number` — max portions of an eatable item (0 for others).
- `get_current_outfit() → game_object` — owner's worn outfit, nil if none.
- `get_current_outfit_protection(hit_type) → number` — worn outfit's default protection for a hit type (0 if none).

## Weapons & ammo

- `get_ammo_in_magazine() → number` — rounds loaded (0 if not a weapon).
- `set_ammo_elapsed(n)` — set rounds loaded.
- `get_ammo_total() → number` — loaded + suitable ammo in the owner's inventory (999 with unlimited ammo).
- `get_ammo_type() → number` / `set_ammo_type(i)` — current ammo type index (255 if not a weapon).
- `has_ammo_type(i) → bool` — whether the weapon has ammo type index `i`.
- `get_ammo_count_for_type(i) → number` — owner's rounds of ammo type index `i`.
- `get_main_weapon_type()` / `set_main_weapon_type(t)` — AI evaluation main weapon type (255 if not a weapon).
- `get_weapon_type()` / `set_weapon_type(t)` — AI evaluation weapon type (255 if not a weapon).
- `get_weapon_substate() → number` — weapon sub-state (255 if not a weapon).
- `set_queue_size(n)` — fire queue (burst) size of a magazined weapon.
- `unload_magazine(keep_ammo)` — unload into ammo boxes (or discard); skipped while a stalker owner holds the trigger.
- `force_unload_magazine(keep_ammo)` — unload without the stalker check.
- `weapon_in_grenade_mode() → bool` — grenade-launcher weapon is in GL mode.
- `get_launch_speed() → number` — rocket/grenade launch speed of a rocket launcher (0 otherwise). ‡
- `reload_weapon()` — actor only: start reloading the active weapon.
- `g_fireParams() → table` — `{pos, dir}` fire position/direction of the actor or a stalker.
- `ammo_get_count() → number` / `ammo_set_count(n)` — rounds in an ammo box item.
- `ammo_box_size() → number` — max rounds of an ammo box item.
- `explode(time)` — explode an explosive now (arg unused); refused if it has a parent.
- `set_initiator(id)` — set who is credited for an explosive's blast.
- `disable_show_hide_sounds(play)` — despite the name, the arg is the play flag: `false` mutes owner's show/hide/reload sounds.

## Weapon addons

- `weapon_is_scope()` / `weapon_is_silencer()` / `weapon_is_grenadelauncher() → bool` — addon currently attached (or permanent).
- `weapon_scope_status()` / `weapon_silencer_status()` / `weapon_grenadelauncher_status() → number` — 0 disabled, 1 permanent, 2 attachable.
- `weapon_addon_attach(item)` — attach addon `item` to a magazined weapon if it can be attached.
- `weapon_addon_detach(section, [spawn_item])` — detach addon by section; `spawn_item` true spawns it back as an item.

## HUD item state & motions

- `play_hud_motion(anim, mix_in, state, speed, end) → number` — play a HUD animation; returns duration ms, 0 if missing.
- `switch_state(state)` / `get_state() → number` — switch / read HUD item state (65535 if not a HUD item).
- `get_current_motion() → table` — `{name, index, stop_at_end, state, speed, length, current_time}` of the current HUD motion.
- `is_pending() → bool` / `set_pending(v)` — HUD item busy flag (blocks actions while true).
- `animation_slot() → number` — HUD item's animation slot.
- `hud_inertion_enabled() → bool` / `set_hud_inertion_enabled(v)` — per-item HUD inertia toggle.
- `active_detector() → game_object` — detector in the detector slot if shown, else nil.
- `show_detector(fast)` / `hide_detector(fast)` — show / hide the owner's detector.
- `force_hide_detector()` — hide the detector immediately.
- `get_hud_motion_item_shaders() → table` — actor only: shaders of the script HUD-animation item model.
- `set_hud_motion_item_shader(id, shader, texture)` / `reset_hud_motion_item_shader(id)` — actor only: override/restore that model's shader.

## HUD fire points & bones

Need the item's HUD data (item attached to the HUD); otherwise they log an error and return zero/`BI_NONE`.

- `hud_fire_point()` / `set_hud_fire_point(v)` — fire point offset (vector) of the HUD model.
- `hud_fire_point2()` / `set_hud_fire_point2(v)` — second fire point (grenade launcher).
- `hud_fire_point_silencer()` / `set_hud_fire_point_silencer(v)` — fire point used with a silencer.
- `hud_fire_bone_id()` / `hud_fire_bone2_id()` / `hud_fire_bone_silencer_id() → number` — HUD bone ids of those fire points.
- `hud_fire_bone_name()` / `hud_fire_bone2_name()` / `hud_fire_bone_silencer_name() → string` — same as bone names.
- `set_hud_fire_bone(id|name)` / `set_hud_fire_bone2(id|name)` / `set_hud_fire_bone_silencer(id|name)` — rebind to a HUD bone; invalid ids are rejected.
- `bone_visible(id|name, [hud]) → bool` — bone visibility on the world model, or the HUD model when `hud` is true.
- `set_bone_visible(id|name, visible, recursive, [hud])` — show/hide a bone; rebuilds the physics skeleton for world models.

## Devices: torches, night vision, attachables

- `enable_attachable_item(v)` / `attachable_item_enabled() → bool` — toggle an attachable item (torch etc.).
- `attachable_item_load_attach(section)` — reload attach offsets from `section` and reattach to the parent.
- `enable_torch(v)` / `torch_enabled() → bool` — switch a torch item on/off.
- `update_torch()` — force a torch update (used for NPC torches).
- `set_color_animator(name, flicker, chance, delay, fps)` / `reset_color_animator()` — light color animation on a torch/flashlight.
- `night_vision_allowed(v)` — actor only: allow/forbid night vision.
- `enable_night_vision(v)` / `night_vision_enabled() → bool` — actor only: switch / read night vision.

## Artefact properties

All `THROW` if the object is not an artefact.

- `get_artefact_health()` / `set_artefact_health(v)` — health restore speed.
- `get_artefact_radiation()` / `set_artefact_radiation(v)` — radiation restore speed.
- `get_artefact_satiety()` / `set_artefact_satiety(v)` — satiety restore speed.
- `get_artefact_power()` / `set_artefact_power(v)` — power (stamina) restore speed.
- `get_artefact_bleeding()` / `set_artefact_bleeding(v)` — bleeding restore speed.
- `get_artefact_immunity(hit_type)` / `set_artefact_immunity(hit_type, v)` — immunity for a hit type.
- `get_artefact_additional_inventory_weight()` / `set_artefact_additional_inventory_weight(v)` — carry weight bonus.
- `get_artefact() → CArtefact` — the artefact class object (nil if not an artefact).

## Inventory boxes & dead bodies

- `is_inv_box_empty() → bool` — box has no items (false for non-boxes).
- `inv_box_closed(closed, reason) → bool` — lock/unlock a box; `reason` becomes its tip text; false if not a box.
- `inv_box_closed_status() → bool` — box is locked.
- `inv_box_can_take(v) → bool` / `inv_box_can_take_status() → bool` — allow taking items from the box.
- `deadbody_closed(v)` / `deadbody_closed_status() → bool` — lock looting of an inventory owner's body.
- `deadbody_can_take(v)` / `deadbody_can_take_status() → bool` — allow taking items from the body.

## Item casts

Return the engine class object, or nil when the object is not of that class. Methods of the cast classes:
`lua-api/items.md`, `lua-api/weapons.md`.

- `cast_InventoryOwner()` / `cast_InventoryBox()` / `cast_InventoryItem()` — owner, box, generic item.
- `cast_CustomOutfit()` / `cast_Helmet()` / `cast_Artefact()` / `cast_Ammo()` — outfit, helmet, artefact, ammo.
- `cast_Weapon()` / `cast_WeaponMagazined()` / `cast_WeaponMagazinedWGrenade()` — weapon hierarchy.
- `cast_Knife()` / `cast_Binoculars()` / `cast_Missile()` / `cast_Explosive()` — knife, binoculars, throwables, explosives.
- `cast_EatableItem()` / `cast_Medkit()` / `cast_Antirad()` / `cast_FoodItem()` / `cast_BottleItem()` — consumables.

## Item type tests

- `is_inventory_item()` / `is_inventory_owner()` / `is_inventory_box() → bool` — inventory roles.
- `is_weapon()` / `is_weapon_magazined()` / `is_weapon_gl() → bool` — weapon, magazined weapon, weapon with GL.
- `is_scope()` / `is_silencer()` / `is_grenade_launcher() → bool` — addon items.
- `is_outfit()` / `is_artefact()` / `is_ammo()` / `is_hud_item() → bool` — outfit, artefact, ammo, any HUD item.

## Deeper

- `src/xrGame/script_game_object_script3.cpp` (`script_register_game_object2`) and
  `script_game_object_script2.cpp` (`script_register_game_object1`) — the `.def` lines.
- `src/xrGame/script_game_object_inventory_owner.cpp` — inventory moves, money, addons, upgrades, belt, devices.
- `src/xrGame/script_game_object3.cpp` — trade parameters, ammo, artefact props, HUD motions; `script_game_object.cpp`
  — HUD fire points (`get_script_hud_item`), ammo type, cost/condition.
- `src/xrGame/script_game_object4.cpp` — inventory box state, `TEST_OBJECT_CLASS` / `SPECIFIC_CAST` macros for the is_/cast_ methods.
- `src/xrGame/HudItem.cpp` (`CHudItem::PlayHUDMotion`, also the `_G.CHudItem__PlayHUDMotion` hook).

## Maintenance

- Re-scan `script_register_game_object1/2` (`script_game_object_script2.cpp`, `script_game_object_script3.cpp`)
  and the global `def`s in `script_game_object_script.cpp`; regenerate with
  `claudedocs/kb/lua-api/_tools/extract_lua_api.py` + `slice.py` (see `lua-api/_overview.md`).
- Remove the ‡ on `get_launch_speed` once the local branch includes upstream past `6082a1450`.
- If the artefact methods stop using `THROW`, update the section note.
