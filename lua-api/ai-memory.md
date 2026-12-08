---
domain: lua-api/ai-memory
tags: [lua, luabind, lua-api, ai, perception, memory, monsters]
sources: [src/xrGame/memory_space_script.cpp, src/xrGame/memory_space.h, src/xrGame/danger_object.h, src/xrGame/cover_point_script.cpp, src/xrGame/patrol_path_params_script.cpp, src/xrGame/patrol_path_params.cpp, src/xrGame/patrol_path_manager_space.h, src/xrGame/script_game_object_script.cpp, src/xrGame/ai/stalker/ai_stalker_script.cpp, src/xrGame/stalker_decision_space.h, src/xrGame/script_hit_script.cpp, src/xrGame/script_hit.h, src/xrGame/script_monster_hit_info_script.cpp, src/xrGame/script_monster_enemy_info_script.cpp, src/xrGame/script_monster_home_info_script.cpp, src/xrGame/script_game_object_use2.cpp]
related: [lua-api/_overview.md, lua-api/ai-planner.md, lua-api/ai-actions.md, lua-api/game-object-npc.md, flows/ai-perception.md, flows/ai-planner.md, flows/monster-ai-control.md, flows/damage-hit.md, flows/smart-cover.md]
updated: 2026-12-08
verified: code
---

# Lua API — AI memory, dangers, covers, patrols, monster info, hits

Read-only records the engine hands back from NPC queries, plus the small value classes scripts build for
AI calls. Obtain them from `game_object` methods (lua-api/game-object-npc.md):
`obj:memory_visible_objects()` / `memory_sound_objects()` / `memory_hit_objects()` /
`not_yet_visible_objects()` (iterators), `obj:best_danger()`, `obj:best_cover(...)` / `safe_cover(...)`,
`obj:sight_params()`, `obj:get_monster_hit_info()` / `get_monster_enemy_info()` / `get_monster_home_info()`;
build `patrol(name)` and `hit()` yourself. Times are level time in ms (`time_global()` clock). Memory
records are engine-owned: don't keep them across frames. Mechanics: flows/ai-perception.md.

## Memory records

Class chain: `memory_object` ← `game_memory_object` ← `visible_memory_object` / `sound_memory_object`;
`memory_object` ← `entity_memory_object` ← `hit_memory_object`.

- `memory_object.level_time` (ro, number) — level time (ms) the record was last updated.
- `memory_object.last_level_time` (ro, number) — previous update time (ms).
- `game_time`, `last_game_time`, `first_game_time`, `first_level_time`, `update_count` — registered under `#ifdef`s that are off in `memory_space.h`; absent at runtime.
- `game_memory_object.object_info` / `entity_memory_object.object_info` (ro, object_params) — where the remembered object was.
- `game_memory_object.self_info` / `entity_memory_object.self_info` (ro, object_params) — where the NPC itself was at that moment.
- `game_memory_object:object()` / `entity_memory_object:object()` → game_object — the remembered object.
- `hit_memory_object.direction` (ro, vector) — hit direction.
- `hit_memory_object.bone_index` (ro, number) — bone that was hit.
- `hit_memory_object.amount` (ro, number) — hit amount.
- `visible_memory_object` — no members of its own (all inherited).
- `sound_memory_object:type()` → number — `snd_type` of the heard sound.
- `sound_memory_object.power` (ro, number) — perceived sound power.
- `memory_info.visual_info` / `sound_info` / `hit_info` (ro, bool) — which memories back the record; no `game_object` method returns a `memory_info` in this tree.
- `not_yet_visible_object.value` (ro, number) — accumulated visibility, grows toward the NPC's visibility threshold.
- `not_yet_visible_object:object()` → game_object — the object being noticed.

## object_params and rotation

- `object_params.level_vertex` (ro, number) — AI level vertex id.
- `object_params.position` (ro, vector) — world position.
- `object_params.orientation` — behind the disabled `USE_ORIENTATION`; absent at runtime.
- `rotation.yaw` / `rotation.pitch` (rw, number) — orientation angles; the class is registered but nothing in this API returns one.

## danger_object

From `obj:best_danger()`; supports `==`.

- `position()` → vector — where the danger is.
- `time()` → number — level time (ms) it was registered.
- `type()` → number — a `danger_object` type value below.
- `perceive_type()` → number — how it was perceived (`visual`, `sound`, `hit`).
- `object()` → game_object|nil — entity that caused it.
- `dependent_object()` → game_object|nil — secondary object tied to the danger, nil if none.
- Type enum: `danger_object.bullet_ricochet`, `attack_sound`, `entity_attacked`, `entity_death`, `entity_corpse`, `attacked`, `grenade`, `enemy_sound`.
- Perceive enum: `danger_object.visual`, `sound`, `hit`.

## cover_point

From `obj:best_cover(...)`, `safe_cover(...)`, `find_best_cover(...)`, `get_dest_smart_cover()`.

- `position()` → vector — cover position.
- `level_vertex_id()` → number — its AI vertex.
- `is_smart_cover()` → bool — true if this cover point is a smart cover.

## patrol — patrol path handle

Ctor: `patrol(name[, start[, route[, random[, index]]]])` — defaults `patrol.nearest`, `patrol.continue`, random = true, index = -1. An unknown name is an error; check `level.patrol_path_exists(name)` first.

- `count()` → number — number of points (indices 0..count-1).
- `point(i)` → vector — position of point i.
- `level_vertex_id(i)` / `game_vertex_id(i)` → number — AI / game graph vertex of point i.
- `name(i)` → string — point name ("" if invalid index).
- `index(point_name)` → number — index of the named point, -1 if none.
- `get_nearest(vector)` → number — index of the point nearest a position, -1 if none.
- `flag(i, bit)` → bool — whether flag bit (0..31) of point i is set.
- `flags(i)` → flags32 — all flags of point i.
- `terminal(i)` → bool — true if point i has no outgoing links.
- Start enum: `patrol.start` (first point), `nearest`, `custom` (use `index`), `next`, `dummy`; the "last point" value is also named `stop` and is shadowed by the route enum, so `patrol.stop` = route stop.
- Route enum: `patrol.stop`, `patrol.continue`, `patrol.dummy`.

## CSightParams — current sight setting

From `obj:sight_params()`; `CSightParams()` ctor exists.

- `m_object` (ro, game_object) — looked-at object, if any.
- `m_vector` (ro, vector) — looked-at direction or position.
- `m_sight_type` (ro, number) — one of the sight types below.
- Sight types (also accepted by `obj:set_sight` and `look(type, …)`): `CSightParams.eSightTypeCurrentDirection`, `eSightTypePathDirection`, `eSightTypeDirection`, `eSightTypePosition`, `eSightTypeObject`, `eSightTypeCover`, `eSightTypeSearch`, `eSightTypeLookOver`, `eSightTypeCoverLookOver`, `eSightTypeFireObject`, `eSightTypeFirePosition`, `eSightTypeAnimationDirection`, `eSightTypeDummy`.

## stalker_ids — stalker planner ids

Numeric ids of the engine's stalker GOAP properties, actions and sounds, for use with
`obj:motivation_action_manager()` and the planner API (lua-api/ai-planner.md).

- Properties `stalker_ids.property_*`: life state (`alive`, `dead`, `already_dead`, `alife`), tasks (`puzzle_solved`, `smart_terrain_task`, `items`), combat (`enemy`, `see_enemy`, `ready_to_kill`, `in_cover`, `panic`, `pure_enemy`, `critically_wounded` …), danger (`danger`, `danger_unknown`, `danger_grenade`, `danger_by_sound` …), anomaly (`anomaly`, `inside_anomaly`).
- Actions `stalker_ids.action_*`: death/alife (`dead`, `dying`, `gather_items`, `no_alife`, `smart_terrain_task` …), combat (`kill_enemy`, `take_cover`, `look_out`, `hold_position`, `detour_enemy`, `search_enemy`, `throw_grenade`, `retreat_from_enemy` …), danger sub-actions (`danger_grenade_take_cover`, `danger_in_direction_search` …), planners (`death_planner`, `alife_planner`, `combat_planner`, `anomaly_planner`, `danger_planner`, `danger_*_planner`), `post_combat_wait`; plus `stalker_ids.get_out_of_anomaly` and `detect_anomaly` (no prefix).
- Sounds `stalker_ids.sound_*`: `die`, `injuring`, `alarm`, `attack_*`, `backup`, `detour`, `search1_*`, `enemy_lost_*`, `panic_human`, `panic_monster`, `grenade_alarm`, `kill_wounded` ….
- `stalker_ids.property_script`, `action_script`, `sound_script` — first id free for script-defined properties / actions / sounds; scripts allocate as `base + n`.

## Monster info records

Snapshots copied out by the `obj:get_monster_*_info()` getters; fields are rw but writing changes only the copy.

- `MonsterHitInfo.who` (game_object|nil) — last attacker; `direction` (vector), `position` (vector), `time` (number, hit time), `count` (number of remembered hits). Defaults (who nil, count 0) when the monster has not been hit.
- `MonsterEnemyInfo.enemy` (game_object|nil) — current enemy; `position` (vector), `vertex` (number), `time_last_seen` (number), `enemies_count` (number), `my_vertex_enemy_last_seen` / `enemy_vertex_enemy_last_seen` (number, AI vertices).
- `MonsterHomeInfo.point` (vector) — home position; `radius_min`, `radius_mid`, `radius_max` (number); `aggressive`, `has_home`, `at_home` (bool).
- `MonsterMovementInfo.velocity_current` (number) — applied AI speed ‡.
- `MonsterMovementInfo.velocity_target` (number) — speed the active state requested ‡.
- `MonsterMovementInfo.real_velocity` (number) — physics translation speed ‡.
- `MonsterMovementInfo.path_completed` (bool) — reached the path end ‡.
- `MonsterMovementInfo.path_actual` (bool) — path is current; false while rebuilding or unreachable ‡.
- `MonsterMovementInfo.path_capturer` (number) — `monster_path_capturer` value of the component holding the path, -1 = path builder ‡.

## Monster enums

- `monster_state.*` — substates a `monster_on_combat_action` callback may propose; `obj:get_monster_state()` returns the current state id (-1 if not a monster): `eStateAttack_Run`, `eStateAttack_Melee`, `eStateAttack_RunAttack`, `eStateAttack_RunAway`, `eStateAttack_FindEnemy`, `eStateAttack_Steal`, `eStateAttack_AttackHidden`, `eStateAttack_ControlFire`, `eStateAttackCamp`, `eStateAttack_MoveToHomePoint`, `eStateAttack_Attack_On_Run`, `eStateCustom`, `eStatePanic`, `eStateHitted`, `eStateThreaten`, `eStateAttack_Psy`; ignored unless the species supports it.
- `monster_state.eStateBurerAttack_*` — burer substates `Gravi`, `Shield`, `AntiAim`, `Tele`, `Melee`, `RunAround`, `FaceEnemy` ‡.
- `monster_jump_flags.ePrepareSkip` (2, sudden leap without wind-up) / `eUseAutoAim` (256, steered glide) — bits of `get_monster_jump_flags()` ‡.
- `chimera_attack_phase.state_undefined` / `state_rotate` / `state_prepare_jump` (0/1/2) — `get_chimera_attack_phase()` ‡.
- `bloodsucker_visibility.unset` / `no_visibility` / `partial_visibility` / `full_visibility` (-1/0/1/2) — `get_visibility_state()` values ‡.
- `poltergeist_subtype.none` / `flame` / `tele` (0/1/2) — `get_poltergeist_subtype()` ‡.
- `monster_path_capturer.*` — `none` (-1), `sequencer`, `triple_animation`, `jump`, `rotation_jump`, `run_attack`, `threaten`, `melee_jump`, `custom1`, `critical_wound`, `anti_aim` ‡.

## hit — hit description for obj:hit()

Ctors: `hit()`, `hit(hit)` (copy). Apply with `target:hit(h)`.

- `power` (rw, number) — damage amount.
- `direction` (rw, vector) — hit direction.
- `draftsman` (rw, game_object) — who dealt the hit; must be set (dereferenced when applied).
- `impulse` (rw, number) — physics impulse.
- `type` (rw, number) — one of the hit types below.
- `weapon_id` (rw, number) — id of the weapon object.
- `bullet_id` (ro, number) — bullet id when built from an engine hit; -1 for script-made hits (not sent by `obj:hit`).
- `bone` (rw property, string) / `bone(name)` — target bone name; resolved to a bone id when applied.
- Type enum: `hit.burn`, `shock`, `strike`, `wound`, `radiation`, `telepatic`, `chemical_burn`, `explosion`, `fire_wound`, `light_burn`, `dummy` (count).

## Deeper

- `src/xrGame/memory_space.h` (`SMemoryObject`, `CMemoryObject`, `CHitObject`, `CSoundObject`, `CNotYetVisibleObject`) and the `USE_*` switches.
- `src/xrGame/danger_object.h` (`CDangerObject`), `src/xrGame/danger_manager.cpp`.
- `src/xrGame/patrol_path_params.cpp` (`CPatrolPathParams`).
- `src/xrGame/stalker_decision_space.h` (`EWorldProperties`, `EWorldOperators`), `src/xrGame/ai/stalker/ai_stalker_space.h` (sound types).
- `src/xrGame/script_game_object_use2.cpp` (`GetMonsterHitInfo`, `GetMonsterEnemyInfo`, `GetMonsterHomeInfo`).
- `src/xrGame/script_game_object2.cpp` (`CScriptGameObject::Hit`), `src/xrGame/Hit.cpp` (`SHit::ApplyScriptHit`).
- Upstream-only (‡) entries: `git show origin/all-in-one-vs2022-wpo:src/xrGame/script_game_object_script.cpp` and `.../script_monster_movement_info_script.cpp`.

## Maintenance

- Re-scan `memory_space_script.cpp`, `cover_point_script.cpp`, `patrol_path_params_script.cpp`, `script_hit_script.cpp`, `script_monster_{hit,enemy,home,movement}_info_script.cpp`, the `stalker_ids` block in `ai/stalker/ai_stalker_script.cpp`, and the `CSightParams` / `monster_state` / monster enum blocks in `script_game_object_script.cpp`.
- Re-check the `USE_*` defines in `memory_space.h` before listing memory time fields as present.
- Drop the ‡ marks once the upstream monster enums and `MonsterMovementInfo` reach this branch.
- The catalog is regenerated with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see lua-api/_overview.md).
