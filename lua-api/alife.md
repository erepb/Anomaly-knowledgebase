---
domain: lua-api/alife
tags: [lua, luabind, lua-api, alife, simulator, game-graph, save]
sources: [src/xrGame/alife_simulator_script.cpp, src/xrGame/alife_update_manager.cpp, src/xrGame/alife_monster_brain_script.cpp, src/xrGame/alife_human_brain_script.cpp, src/xrGame/alife_monster_movement_manager_script.cpp, src/xrGame/alife_monster_detail_path_manager_script.cpp, src/xrGame/alife_monster_patrol_path_manager_script.cpp, src/xrGame/alife_smart_terrain_task_script.cpp, src/xrGame/client_spawn_manager_script.cpp, src/xrGame/client_spawn_manager.cpp, src/xrGame/game_graph_script.cpp, src/xrGame/saved_game_wrapper_script.cpp, src/xrServerEntities/alife_monster_brain.cpp]
related: [lua-api/_overview.md, lua-api/server-entities.md, lua-api/engine-classes.md, flows/alife-services.md, flows/alife-online-offline.md, flows/spawns-alife-graphs-configs.md, flows/save-load.md, flows/smart-terrain-core.md, engine/server-entities.md]
updated: 2026-12-08
verified: code
---

# Lua API — ALife simulator, game graph, brains

The offline simulation as seen from Lua. Get the simulator with the global `alife()` (nil before a game is
loaded); it hands out server objects (`cse_*`, see lua-api/server-entities.md). The global game graph comes
from `game_graph()`, the client spawn manager from `level.client_spawn_manager()`, a monster's offline brain
from `se_monster:brain()`. Server objects are the persistent records: editing one that is online does not
move or change the client object — release/re-spawn or use the `game_object` API for online objects.

## alife_simulator — object lookup

- `object(id[, no_assert])` → cse_alife_dynamic_object — server object or nil; id 65535 logs an error. Two-arg form with `false` asserts on a missing id.
- `story_object(story_id)` → cse_alife_dynamic_object — object registered under a numeric story id, or nil.
- `valid_object_id(id)` → bool — only checks `id ~= 65535`, not that the object exists.
- `actor()` → cse_alife_creature_actor — the actor's server object.
- `get_children(se_obj)` → iterator — ids of the object's children (inventory); use `for id in alife():get_children(se) do`.
- `object_count()` → number — number of registered server objects, actor included.
- `object_ids([keytable[, with_actor]])` → table — array of ids, or `{[id]=true}` with keytable; actor (id 0) excluded unless with_actor.
- `objects([keytable[, with_actor]])` → table — array of server objects, or `{[id]=se_obj}` with keytable; actor excluded unless with_actor.
- `iterate_objects(function(se_obj) → bool)` — calls the function for every server object (actor included); return true to stop.
- `iterate_level_objects_of_clsid(clsid, function(se_obj) → bool)` — objects on the actor's current level with that script clsid; return true to stop; do not release inside.
- `max_id()` → number — returns the registry's `max_id` field, which nothing writes: always 65535.

## alife_simulator — spawning & releasing

- `create(spawn_id)` → cse_alife_dynamic_object — creates an object from an all.spawn spawn record (see `spawn_id`).
- `create(section, pos, level_vertex_id, game_vertex_id[, parent_id[, register]])` → cse_abstract — spawns an object; with an online parent it goes through the client spawn path. `register=false` returns an unregistered object for packet editing; finish with `register(se)`.
- `create_ammo(section, pos, level_vertex_id, game_vertex_id, parent_id, count)` → cse_abstract — spawns an ammo box with `count` rounds (must not exceed the box size); parent_id 65535 for none.
- `create_on_level(section, level_name, pos[, level_vertex_id])` → cse_abstract — spawns on any level, deriving vertex ids from position; nil (logged) if the level is not in the game graph.
- `register(se_obj)` → cse_abstract — re-serialises an object created with `register=false` and spawns it; returns the new object (the passed one is destroyed).
- `clone_weapon(se_wpn, section, pos, level_vertex_id, game_vertex_id, parent_id[, register])` → cse_abstract — new magazined weapon copying flags, addons, condition, ammo type/count, upgrades; nil for non-magazined source.
- `release(se_obj, bool)` — destroys an object: offline immediately, online via a destroy event processed by the client. Second argument is ignored.
- `spawn_id(spawn_story_id)` → number — spawn-graph id for a spawn story id (for `create(spawn_id)`).
- `kill_entity(se_monster[, game_vertex_id[, schedulable]])` — offline kill through the combat manager: drops inventory, moves to death position, unschedules. Monster must be alive.

## alife_simulator — online/offline switching & movement

- `switch_distance()` / `set_switch_distance(meters)` — online/offline switch radius; the online/offline thresholds are derived from it with the switch factor.
- `set_switch_online(id, bool)` / `set_switch_offline(id, bool)` — set the object's "may switch online/offline" flags.
- `set_interactive(id, bool)` — set the object's interactive flag.
- `teleport_object(id, game_vertex_id, level_vertex_id, pos)` — moves a server object (switching it offline first if online); an online squad member drags its whole squad along.
- `set_objects_per_update(n)` / `objects_per_update()` — how many scheduled server objects are updated per ALife tick.
- `set_process_time(microseconds)` — ALife per-frame processing time budget.
- `force_update()` — runs a forced scheduled-objects update now.

## alife_simulator — levels

- `level_id()` → number — game-graph id of the current level.
- `level_name(level_id)` → string — level name for a game-graph level id, nil if unknown.

## alife_simulator — restrictions

- `add_in_restriction(se_monster, restrictor_id)` / `remove_in_restriction(se_monster, restrictor_id)` — add/remove an in-restrictor on a server creature.
- `add_out_restriction(se_monster, restrictor_id)` / `remove_out_restriction(se_monster, restrictor_id)` — add/remove an out-restrictor.
- `remove_all_restrictions(id, restrictor_type)` — clears restrictions of a type (RestrictionSpace value: 4 = in, 5 = out); logs if id is not a creature.

## alife_simulator — info portions (offline-safe)

- `has_info(id, info_id)` → bool — whether the object's ALife info registry holds the info portion; false if it has no registry.
- `dont_has_info(id, info_id)` → bool — negation of `has_info`.
- `give_info(id, info_id)` — adds the info portion to the registry (no callbacks); no-op if the object has no registry.
- `disable_info(id, info_id)` — removes the info portion from the registry.
- `iterate_info(id, function(id, info_id))` — calls the function for every known info portion of the object.

## Object iterators

Classes `alife_object_iterator` and `alife_object_without_actor_iterator` are registered but the simulator
methods returning them are commented out in the registration, so scripts cannot obtain one.

- `next()` → cse_alife_dynamic_object — next object or nil at the end (the "without actor" variant skips id 0).
- `__call` — same as `next`, for generic-for use.

## Story ids

- `story_ids.<name>` — numeric story ids generated from the `[story_ids]` section of game.ltx (value name → numeric key); `story_ids.INVALID_STORY_ID` marks none. Use with `story_object(id)`.
- `spawn_story_ids.<name>` — same for `[spawn_story_ids]`; `spawn_story_ids.INVALID_SPAWN_STORY_ID`. Use with `spawn_id()`.

## Game graph (`game_graph()` → CGameGraph)

- `game_graph()` → CGameGraph — global function; the loaded game graph.
- `accessible(game_vertex_id)` → bool / `accessible(game_vertex_id, bool)` — read/set whether ALife may route through the vertex.
- `valid_vertex_id(game_vertex_id)` → bool — id is within the graph.
- `vertex(game_vertex_id)` → GameGraph__CVertex — vertex record.
- `vertex_id(vertex)` → number — game vertex id of a vertex record.
- `levels()` → iterator — level map entries (GameGraph__LEVEL_MAP__value_type); `for lvl in game_graph():levels() do ... lvl.id ... end`.
- `level_neighbours(level_id)` → table — `{[other_level_id]=true}` for levels linked to it by graph edges.
- `nearest_vertex(level_name, pos)` → number — nearest game vertex id on that level, nil if the level is unknown or has no vertices.

GameGraph__CVertex:

- `level_point()` → vector — vertex position on its own level.
- `game_point()` → vector — vertex position in global game-graph space.
- `level_id()` → number — level the vertex belongs to.
- `level_vertex_id()` → number — AI-map (level) vertex under it.

GameGraph__LEVEL_MAP__value_type:

- `id` (ro, number) — level id.
- `level` (ro) — engine SLevel record; no Lua class is registered for it, use `alife():level_name(id)` for the name.

## Monster brains & offline movement

CALifeMonsterBrain (from `se_monster:brain()`); CALifeHumanBrain derives from it and adds nothing.

- `movement()` → CALifeMonsterMovementManager — offline movement manager.
- `update()` — one brain tick: chooses a smart terrain task (if allowed) and advances movement.
- `can_choose_alife_tasks(bool)` — enable/disable automatic smart-terrain task selection.

CALifeMonsterMovementManager:

- `detail()` → CALifeMonsterDetailPathManager — point-to-point path manager.
- `patrol()` → CALifeMonsterPatrolPathManager — patrol path manager.
- `path_type()` / `path_type(type)` — 0 game path, 1 level path, 2 patrol path, 3 no path.
- `actual()` → bool — current path still valid.
- `completed()` → bool — current path finished.

CALifeMonsterDetailPathManager:

- `target(game_vertex_id, level_vertex_id, pos)` / `target(game_vertex_id)` / `target(task)` — set the destination (task = CALifeSmartTerrainTask).
- `speed()` / `speed(value)` — offline travel speed.
- `completed()` → bool — destination reached.
- `actual()` → bool — path matches the current target.
- `failed()` → bool — path search failed.

CALifeMonsterPatrolPathManager:

- `path(patrol_name)` — patrol path to follow.
- `start_type()` / `start_type(type)` — 0 first, 1 last, 2 nearest, 3 point, 4 next.
- `route_type()` / `route_type(type)` — 0 stop at end, 1 continue.
- `use_randomness()` / `use_randomness(bool)` — random branch choice at patrol forks.
- `start_vertex_index()` → number — patrol point index to start from.
- `actual()` → bool — path state valid.
- `completed()` → bool — patrol finished.
- `target_game_vertex_id()` → number — game vertex of the current patrol point.
- `target_level_vertex_id()` → number — level vertex of the current patrol point.
- `target_position()` → vector — position of the current patrol point.

## CALifeSmartTerrainTask

- `CALifeSmartTerrainTask(patrol_name[, point_index])` / `CALifeSmartTerrainTask(game_vertex_id, level_vertex_id)` — task target from a patrol point or a vertex pair.
- `game_vertex_id()` → number — target game vertex.
- `level_vertex_id()` → number — target level vertex.
- `position()` → vector — target position.

## client_spawn_manager (`level.client_spawn_manager()`)

- `add(requesting_id, requested_id, function[, object])` — call `function(id, game_object)` (as a method of `object` if given) when client object `requesting_id` exists; fires immediately if it already does.
- `remove(requesting_id, requested_id)` — cancel a pending callback.

## Saved games

- `CSavedGameWrapper(save_name)` — reads a save header; `save_name` without extension, from `$game_saves$`. Invalid saves yield level_id 65535 and health 1.
- `game_time()` → CTime — in-game time stored in the save.
- `level_id()` → number — level the save was made on.
- `level_name()` → string — that level's name.
- `actor_health()` → number — actor health 0..1 at save time.
- `valid_saved_game(save_name)` → bool — global function; the save file exists and has a valid header.

## Deeper

- `src/xrGame/alife_simulator_script.cpp:CALifeSimulator::script_register` — all `alife_simulator` bindings and helpers (spawn, release, iterators, story id enums).
- `src/xrGame/alife_update_manager.cpp` (`CALifeUpdateManager::teleport_object`, `set_switch_online`, `remove_all_restrictions`) — switching and teleport behavior.
- `src/xrGame/alife_combat_manager.cpp` (`CALifeCombatManager::kill_entity`) — offline kill.
- `src/xrGame/game_graph_script.cpp:CGameGraph::script_register` — game graph bindings.
- `src/xrServerEntities/alife_monster_brain.cpp` (`CALifeMonsterBrain::update`) — brain tick.
- `src/xrGame/client_spawn_manager.cpp` (`CClientSpawnManager::callback`) — callback arguments.
- `src/xrGame/saved_game_wrapper.cpp` (`CSavedGameWrapper::CSavedGameWrapper`) — save header parsing.

## Maintenance

- Re-scan `CALifeSimulator::script_register` in `src/xrGame/alife_simulator_script.cpp` (methods are added there by mod-exe authors; the commented-out iterator getters may come back) and the `*_script.cpp` files listed in `sources`.
- If `max_id()` starts returning real values, check whether `CALifeObjectRegistry::max_id` gained a writer.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see lua-api/_overview.md) and diff against this file.
