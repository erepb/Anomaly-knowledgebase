---
domain: lua-api/game-object-actor-social
tags: [lua, luabind, lua-api, actor, info-portion, trade, task]
sources: [src/xrGame/script_game_object.h, src/xrGame/script_game_object_script2.cpp, src/xrGame/script_game_object_script3.cpp, src/xrGame/script_game_object_script_trader.cpp, src/xrGame/script_game_object_inventory_owner.cpp, src/xrGame/script_game_object2.cpp, src/xrGame/script_game_object3.cpp, src/xrGame/script_game_object_trader.cpp, src/xrGame/relation_registry.cpp, src/xrGame/GametaskManager.cpp]
related: [lua-api/_overview.md, lua-api/game-object-core.md, lua-api/game-object-items.md, lua-api/game-object-npc.md, lua-api/callbacks.md, flows/actor.md, flows/relations-info.md, flows/faction-relations-lua.md, flows/dialog-system-lua.md, flows/dialog-trade.md, flows/tasks.md, flows/task-system-lua.md, flows/pda-map-news.md, flows/ui-news-tips.md, flows/characters-info-encyclopedia.md]
updated: 2026-12-08
verified: code
---

# Lua API — game_object: actor tuning & social

`game_object` methods for the actor's movement/camera/weight tuning and for the "social" side of inventory
owners: info portions, news, dialogs, trade/upgrade switches, tasks, goodwill/relations, community, rank,
reputation and team. The actor is `db.actor` (or `get_actor()`); NPCs come from `level.object_by_id(id)` and
must be online. General object methods are in `lua-api/game-object-core.md`.

Caveats: "actor only" methods log an error and return 0/false on other objects. A few methods ignore the
object they are called on and always act on the actor or the task manager (noted); call them on `db.actor`.
`get_actor_relation_flags`/`set_actor_relation_flags` crash on non-stalkers.

## Actor position & camera

- `set_actor_position(pos[, skip_collision_correct[, keep_speed]])` — teleport the actor; `skip_collision_correct` moves the physics character directly (velocity zeroed unless `keep_speed`).
- `set_actor_direction(yaw[, pitch[, roll]])` / `set_actor_direction(hpb)` — set the active camera angles (radians); vanilla passes `-dir:getH()` as yaw.
- `get_actor_direction() → vector` — active camera (yaw, pitch, roll).
- `actor_look_at_point(pos)` / `actor_stop_look_at_point()` — turn the first-person camera toward a point / release it; always acts on the actor.
- `set_actor_box_y_offset(box, offset)` — y offset of actor collision box number `box`.
- `set_zoom_inertion_factor(f)` — user factor of the aim-zoom inertia effector, clamped 0..2; no-op without that effector.
- `get_actor_object_looking_at() → game_object|nil` — object under the crosshair.
- `get_actor_person_looking_at() → game_object|nil` — character under the crosshair.
- `get_actor_default_action_for_object() → string` — action prompt text for the object under the crosshair.
- `get_actor_visibility() → number` / `get_actor_ui_luminosity()` (deprecated alias) — smoothed stealth value: the highest visibility of the actor among NPCs watching him.

## Actor movement coefficients

All actor only; get returns the current value, set replaces it.

- `get_actor_jump_speed()` / `set_actor_jump_speed(v)` — jump speed.
- `get_actor_sprint_koef()` / `set_actor_sprint_koef(v)` — sprint speed factor.
- `get_actor_run_coef()` / `set_actor_run_coef(v)` — run speed factor.
- `get_actor_runback_coef()` / `set_actor_runback_coef(v)` — backwards run factor.
- `get_actor_walk_accel()` / `set_actor_walk_accel(v)` — walk acceleration.
- `get_actor_walk_back_coef()` / `set_actor_walk_back_coef(v)` — backwards walk factor.
- `get_actor_crouch_coef()` / `set_actor_crouch_coef(v)` — crouch speed factor.
- `get_actor_climb_coef()` / `set_actor_climb_coef(v)` — ladder climb factor.
- `get_actor_walk_strafe_coef()` / `set_actor_walk_strafe_coef(v)` — walk strafe factor.
- `get_actor_run_strafe_coef()` / `set_actor_run_strafe_coef(v)` — run strafe factor.
- `get_actor_sprint_strafe_coef()` / `set_actor_sprint_strafe_coef(v)` — sprint strafe factor.
- `get_actor_lookout_coef()` / `set_actor_lookout_coef(v)` — lean (lookout) factor.
- `get_actor_damage_stagger_time_factor()` / `set_actor_damage_stagger_time_factor(v)` — duration factor of the hit stagger.
- `allow_sprint(bool)` — allow/forbid sprinting; always acts on the actor.
- `hide_weapon()` / `restore_weapon()` — block all slots (holster) / unblock; always acts on the actor.
- `set_can_be_harmed(bool)` / `can_be_harmed() → bool` — when false, hits and negative health changes do not lower health; living entities.

## Weight & carry capacity

- `get_actor_max_weight()` / `set_actor_max_weight(v)` — inventory max weight; actor only.
- `get_actor_max_walk_weight()` / `set_actor_max_walk_weight(v)` — weight above which the actor cannot walk; actor only.
- `get_additional_max_weight()` / `set_additional_max_weight(v)` — max-weight bonus of an outfit or backpack object (call on the item).
- `get_additional_max_walk_weight()` / `set_additional_max_walk_weight(v)` — walk-weight bonus of an outfit or backpack object.
- `get_inv_max_weight() → number` — inventory max weight of any inventory owner; 0 otherwise.
- `get_total_weight() → number` — cached total inventory weight of an inventory owner.
- `get_total_weight_force_update() → number` — recompute, then return the total weight.
- `update_weight()` — recompute the cached total weight.

## Info portions

Inventory owners (actor, stalkers, traders).

- `give_info_portion(id) → bool` — add an info portion; false if not an inventory owner.
- `disable_info_portion(id) → bool` — remove an info portion.
- `has_info(id) → bool` — whether the info portion is set.
- `dont_has_info(id) → bool` — negation (true for non-owners).

## News & talk messages

- `give_game_news(caption, text, icon, delay_ms, show_ms[, type])` — add a news item to the actor's feed whatever object it is called on; `delay_ms=0` shows now, `show_ms=0` uses the default; `type` 0 news, 1 talk.
- `give_talk_message2(caption, text, icon, template)` — add an iconed line to the open dialog window; no-op when it is closed.
- `give_talk_message(text, icon, template)` — empty stub, does nothing.

## Dialogs & talking

- `is_talking() → bool` / `stop_talk()` — whether the owner is in a dialog / end it.
- `enable_talk()` / `disable_talk()` / `is_talk_enabled() → bool` — allow the actor to talk to this NPC.
- `run_talk_dialog(npc, disable_break)` — open a dialog between the actor and `npc`; actor only.
- `allow_break_talk_dialog(bool)` — whether the player may close the current dialog.
- `switch_to_trade()` / `switch_to_upgrade()` — switch the open dialog window to the trade / upgrade screen; actor only, no-op if closed.
- `switch_to_talk()` — stub, does nothing.
- `set_start_dialog(id)` / `restore_default_start_dialog()` — override / restore the NPC's opening dialog.
- `get_start_dialog()` — returns nothing (always nil).
- `character_dialogs() → table` — array of the owner's dialog ids.
- `get_talking_npc() → game_object|nil` — current talk partner of an inventory owner.

## Trade & upgrade toggles

- `enable_trade()` / `disable_trade()` / `is_trade_enabled() → bool` — whether the owner can trade.
- `enable_inv_upgrade()` / `disable_inv_upgrade()` / `is_inv_upgrade_enabled() → bool` — whether the owner offers upgrades.

## Tasks

These act on the level task manager regardless of the object; call on `db.actor`. Tasks are `CGameTask`
objects; states are `task.fail`, `task.in_progress`, `task.completed`, `task.task_dummy`.

- `give_task(task, time_s, check_existing, timer_s)` — hand a task to the actor; `time_s`/`timer_s` in game seconds; a duplicate in-process id is always refused (`check_existing` is ignored).
- `get_task(id, only_in_process) → CGameTask|nil` — task by id.
- `get_task_state(id) → number` — state of an in-process task; `task.task_dummy` if none in process.
- `set_task_state(state, id)` — set task state (complete/fail).
- `set_active_task(task)` / `is_active_task(task) → bool` — make / test the PDA's active task.

## Goodwill & relations

Inventory owners; `who` is another `game_object`.

- `relation(who) → number` — `game_object.friend|neutral|enemy|dummy` of self toward `who`; living entities.
- `goodwill(who) → number` — personal goodwill of self toward `who`.
- `set_goodwill(v, who)` — set personal goodwill, clamped to `personal_goodwill_limits`.
- `force_set_goodwill(v, who)` — set personal goodwill so the total attitude equals `v` (server objects must exist).
- `change_goodwill(delta, who)` — add to personal goodwill.
- `general_goodwill(who) → number` — total attitude: personal + reputation + rank + community goodwill + community-to-community; both must be inventory owners.
- `set_relation(rel, who)` — set the relation type toward another inventory owner.
- `community_goodwill(community) → number` / `set_community_goodwill(community, v)` — goodwill of a community toward this object.
- `sympathy() → number` / `set_sympathy(v)` — scale of the community goodwill change caused by actor actions against this character.
- `get_actor_relation_flags() → flags32` / `set_actor_relation_flags(flags)` — which `game_object.relation_*` actions the actor has done to this stalker; stalker only (crashes otherwise).

## Character profile, rank, reputation, community

- `profile_name() → string|nil` — character profile id.
- `character_name() → string` — display name.
- `character_icon() → string` / `set_character_icon(icon)` — portrait texture.
- `character_rank() → number` — rank points (inventory owners and monsters).
- `set_character_rank(v)` / `change_character_rank(delta)` — set / add rank points.
- `rank() → number` — stalker rank value; stalker only.
- `rank_name() → string` — stalker rank id; stalker only.
- `character_reputation() → number` / `set_character_reputation(v)` / `change_character_reputation(delta)` — reputation.
- `character_community() → string` — community (faction) id.
- `set_character_community(community, squad, group)` — change community and team/squad/group; unknown ids are rejected.
- `sound_voice_prefix() → string` — voice set prefix of the specific character.

## Team, squad, group

- `team()` / `squad()` / `group() → number` — engine team/squad/group indices; -1 for non-entities.
- `change_team(team, squad, group)` — reassign; NPCs/monsters only.
- `group_throw_time_interval() → number` / `group_throw_time_interval(n)` — grenade throw interval shared by the stalker's group; stalker only.

## Stalker anomaly handling

- `get_enable_anomalies_pathfinding() → bool` / `set_enable_anomalies_pathfinding(bool)` — whether the stalker paths around anomalies.
- `get_enable_anomalies_damage() → bool` / `set_enable_anomalies_damage(bool)` — whether anomalies damage the stalker.
- `inside_anomaly() → bool` — true when a non-radiation restrictor zone is touching the stalker.

## Traders

`CAI_Trader` only (logs otherwise).

- `set_trader_global_anim(anim)` — play a body animation.
- `set_trader_head_anim(anim)` — play a head animation.
- `set_trader_sound(sound, anim)` — play a sound with a head animation.
- `external_sound_start(sound)` / `external_sound_stop()` — start / stop an external voice sound.

## Weapon scope UI

Called on a weapon object.

- `get_scope_ui() → table` — `{name=, uiWindow=, statics={CUIStatic...}}` of the current scope overlay; empty if none.
- `set_scope_ui(texture)` / `reset_scope_ui()` — replace / restore the scope overlay texture.

## Misc

- `jump(pos, factor)` — make a monster jump to `pos`; `CBaseMonster` only.
- `info_add(text)` / `info_clear()` — debug overhead text; no-op in release builds.

## Deeper

- `src/xrGame/script_game_object_script3.cpp:script_register_game_object2` — info/news/task/talk/goodwill/character and actor tuning registrations.
- `src/xrGame/script_game_object_script2.cpp:script_register_game_object1` — team/squad/group, relation, rank, actor position/direction.
- `src/xrGame/script_game_object_script_trader.cpp:script_register_game_object_trader` — trader animation/sound.
- `src/xrGame/script_game_object_inventory_owner.cpp` — most implementations (`GiveGameNews` → `_give_news`, goodwill → `RELATION_REGISTRY`).
- `src/xrGame/relation_registry.cpp` (`SetGoodwill`, `ForceSetGoodwill`), `src/xrGame/GametaskManager.cpp` (`GiveGameTaskToActor`).

## Maintenance

- Re-scan the three registration functions above for `.def` changes touching actor tuning, info, tasks or relations; the actor weight/coefficient exports sit under `GAME_OBJECT_TESTING_EXPORTS` in `build_config_defines.h`.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and `slice.py` (see `lua-api/_overview.md`); this file's slice is `go_actor_social`.
