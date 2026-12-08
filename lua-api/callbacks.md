---
domain: lua-api/callbacks
tags: [lua, luabind, lua-api, callbacks, input, weapons]
sources: [src/xrGame/game_object_space.h, src/xrGame/script_game_object_script.cpp, src/xrGame/script_game_object_script2.cpp, src/xrGame/script_game_object_use.cpp, src/xrGame/script_game_object.cpp, src/xrGame/script_callback_ex.h, src/build_config_defines.h, src/xrGame/Actor.cpp, src/xrGame/entity_alive.cpp, src/xrGame/Entity.cpp, src/xrGame/hit_memory_manager.cpp, src/xrGame/script_entity.cpp, src/xrGame/script_zone.cpp, src/xrGame/InventoryOwner.cpp, src/xrGame/WeaponMagazined.cpp, src/xrGame/Level_input.cpp, src/xrGame/enemy_manager.cpp, src/xrGame/patrol_path_manager.cpp]
related: [lua-api/_overview.md, lua-api/game-object-core.md, lua-api/game-object-npc.md, lua-api/game-object-actor-social.md, flows/lua-callback-lifecycle.md, flows/cscript-game-object.md, flows/binder-architecture.md, flows/weapon-fire-callbacks.md, flows/damage-hit.md]
updated: 2026-12-08
verified: code
---

# Lua API — per-object engine callbacks

The `callback` enum (`callback.hit`, `callback.death`, …) names the per-object callback slots the engine fires
from C++. A script fills a slot with `obj:set_callback(callback.X, fn[, self_obj])`; the engine then calls
`fn(self_obj, args...)` (or `fn(args...)` when no object was given) on the object listed for each id below.
This is separate from the Lua-side bus (`RegisterScriptCallback("actor_on_…", f)` in axr scripts, see
`flows/lua-callback-lifecycle.md`), which Anomaly's binders feed by setting these slots.

Caveats: one function per slot per object — `set_callback` replaces whatever was there, and the stock binders
(`xr_motivator.script`, monster/physic/car binders, the actor binder) already own hit/death/sound/use_object
and others, so overriding such a slot cuts the binder (and the axr bus) off. A slot only exists while the
object is online; binders re-set slots on `net_spawn` and clear them on `net_destroy`. Argument lists below are
what the engine passes after the optional bound object.

## Setting callbacks

- `set_callback(callback.X, fn[, obj])` — set the slot; `fn(obj, args...)` when `obj` given.
- `set_callback(callback.X)` / `set_callback(callback.X, nil)` — clear the slot.
- `set_patrol_extrapolate_callback(fn[, obj])` / `set_patrol_extrapolate_callback()` — NPC/monster: `fn(point_index) → bool` decides whether the patrol path is extrapolated at the current point (default true); no args clears.
- `set_enemy_callback(fn[, obj])` / `set_enemy_callback()` — NPC/monster: `fn(npc, enemy) → bool`; false makes the enemy "not useful" (ignored). Results are cached per enemy for `g_enemy_manager_useful_cache_time` ms (default 200, -1 disables the cache).

## Trade

- `trade_start` — trader (`CAI_Trader`); `()`; trading with this trader began.
- `trade_stop` — trader; `()`; trading ended.
- `trade_perform_operation` — trader; `(money_get, money_put)`; a deal was completed.
- `trade_sell_buy_item` — actor; `(item, actor_sold, money)`; an item changed hands in a trade involving the actor (`actor_sold` true when the other side bought).
- `trader_global_anim_request` — trader; `()`; the trader has no body animation and wants one (`set_trader_global_anim`).
- `trader_head_anim_request` — trader; `()`; a trader voice is playing without a head animation.
- `trader_sound_end` — trader; `()`; the sound set by `set_trader_sound` finished.

## Zones & level border

- `zone_enter` — script zone (`CScriptZone`); `(zone, obj)`; an object entered the zone.
- `zone_exit` — script zone; `(zone, obj)`; an object left the zone or went offline inside it.
- `level_border_exit` — actor; `(actor)`; the actor crossed out of the level border.
- `level_border_enter` — actor; `(actor)`; the actor came back inside the level border.

## Damage & death

- `hit` — actor, stalkers/monsters, base monsters, hanging lamps, destroyable physic objects; `(victim, amount, dir, who, bone_id)`; fired on each hit. Actor: only when alive, not in god mode, and after `_G.CActor__BeforeHitCallback` allowed the hit. Crows pass only `(victim, who)`.
- `death` — any living entity (actor, NPCs, monsters), crows, destroyable physic objects; `(victim, killer|nil)`.
- `actor_before_death` — actor; `(killer_id)`; fired instead of the actor dying; the actor stays alive unless the script calls `db.actor:kill(level.object_by_id(killer_id), true)`.
- `helicopter_on_hit` — helicopter; `(damage, impulse, hit_type, who_id)`; only when the hitter is the actor, a stalker or an anomaly.

## AI, movement, scripted actions

- `patrol_path_in_point` — NPC/monster; `(obj, action_type, point_index)`; reached a patrol point (`action_type` is `game_object.movement`).
- `helicopter_on_point` — helicopter; `(distance, position, vertex_id)`; reached a patrol point (`vertex_id` -1 at the path end).
- `sound` — NPC/monster (script entity); `(obj, who_id, sound_type, position, power)`; heard a sound; queued and delivered later in the update, and only collected while the slot is set.
- `action_movement` — scripted NPC/monster; `(obj, action_type, -1)`; the movement part of the current `entity_action` completed.
- `action_watch` / `action_sound` / `action_particle` / `action_object` — scripted NPC/monster; `(obj, action_type)`; that part of the current `entity_action` completed.
- `action_animation` — scripted NPC/monster; `(obj, action_type)`; the action's animation ended.
- `action_removed` — scripted NPC/monster; `(obj, action_type)`; the current `entity_action` was removed from the queue.
- `script_animation` — stalker: `()` when a scripted animation (`add_animation`) finished; physic object: `(is_end)` at the start/end of a script-played animation.

## Inventory, items, usage

- `on_item_take` — inventory owner (actor, NPC); `(item)`; item entered its inventory.
- `on_item_drop` — inventory owner; `(item)`; item left its inventory.
- `item_to_belt` / `item_to_slot` / `item_to_ruck` — inventory owner; `(item)`; item moved to belt / a slot / backpack.
- `take_item_from_box` — actor; `(box, item)`; an item left an inventory box the actor has open.
- `use_object` — usable object: `(obj, user)` when used; door: `(obj, initiator|nil)` when it starts opening/closing; actor: `(item)` when the actor uses/eats an item.
- `inventory_info` — actor; `(actor, info_id)`; the actor received an info portion.
- `task_state` — actor; `(task, state)`; a `CGameTask` changed state (`task.*`).
- `map_location_added` — actor; `(spot_type, object_id)`; any map spot was added.

## Weapons & HUD

- `weapon_fired` — weapon owner; `(owner, weapon, ammo_elapsed, 0, ammo_section, 0)`; after each shot of a magazined weapon.
- `weapon_jammed` — weapon owner; `(owner, weapon)`; the weapon misfired/jammed.
- `weapon_zoom_in` / `weapon_zoom_out` — weapon owner; `(owner, weapon)`; aiming down sights started/ended.
- `weapon_magazine_empty` — actor; `(weapon, ammo_total)`; the actor's weapon emptied its magazine.
- `weapon_no_ammo` — actor; `(weapon, ammo_total)`; fired from the reload attempt of an actor-held weapon (`ammo_total` = suitable ammo in inventory).
- `weapon_lowered` / `weapon_raised` — actor; `(weapon|nil)`; the actor entered/left weapon safe mode.
- `hud_animation_end` — actor; `(item, hud_section, motion_name, state, anim_slot)`; a HUD item's animation ended.

## Input (actor)

- `key_press` — actor; `(dik)`; a key went down (skipped while all input is disabled).
- `key_release` — actor; `(dik)`; a key went up.
- `key_hold` — actor; `(dik)`; a key is held (after `level_input.on_key_hold` did not consume it; skipped while input is disabled).
- `mouse_move` — actor; `(dx, dy)`; mouse moved (skipped while input is disabled).
- `mouse_wheel` — actor; `(direction)`; wheel turned, unless `_G.COnMouseWheel` returned false.

## Vehicles, spawn, footsteps

- `on_attach_vehicle` — actor; `(vehicle)`; the actor got into a holder (car, mounted gun).
- `on_detach_vehicle` — actor; `(vehicle)`; the actor left a holder.
- `net_spawn_after` — any object; `()`; right after the object's `net_Spawn` succeeded (set it from the binder's `net_spawn`).
- `on_foot_step` — objects with a step manager (actor, NPCs, monsters); `(obj, power, play_sound, on_ground, hud_view)`; a footstep was processed.

## Registered but never fired

- `actor_sleep`, `article_info`, `inventory_pda`, `on_use_vehicle` — exported ids with no firing site in this tree.

## Deeper

- `src/xrGame/game_object_space.h:GameObject::ECallbackType` — the C++ enum (ids are positional; some depend on `build_config_defines.h`).
- `src/xrGame/script_game_object_script.cpp:CScriptGameObject::script_register` — the `callback` Lua enum.
- `src/xrGame/script_game_object_use.cpp` (`CScriptGameObject::SetCallback`, `set_enemy_callback`), `src/xrGame/script_game_object.cpp` (`set_patrol_extrapolate_callback`).
- `src/xrGame/script_callback_ex.h:CScriptCallbackEx` — how the bound object is prepended to the arguments.
- Firing sites: `git grep -n "callback(GameObject::e"` under `src/xrGame`.

## Maintenance

- Re-check the `callback` enum in `script_game_object_script.cpp` against `game_object_space.h`, then re-run `git grep -n "callback(GameObject::e<Name>)" -- src/xrGame` for each id to confirm argument lists and owners.
- The input, weapon, item, vehicle, net-spawn and actor-before-death ids are behind `INPUT_CALLBACKS`, `MOUSE_INPUT_CALLBACKS`, `EXTENDED_WEAPON_CALLBACKS`, `EXTENDED_ITEM_CALLBACKS`, `ENABLE_CAR`, `NET_SPAWN_AFTER_CALLBACKS`, `ACTOR_BEFORE_DEATH_CALLBACK` in `build_config_defines.h`.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and `slice.py` (see `lua-api/_overview.md`); this file's slice is `callbacks`.
