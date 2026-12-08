---
domain: lua-api/game-object-npc
tags: [lua, luabind, lua-api, ai, monster, smart-cover, perception]
sources: [src/xrGame/script_game_object_script2.cpp, src/xrGame/script_game_object_script3.cpp, src/xrGame/script_game_object.h, src/xrGame/script_game_object.cpp, src/xrGame/script_game_object2.cpp, src/xrGame/script_game_object3.cpp, src/xrGame/script_game_object4.cpp, src/xrGame/script_game_object_inventory_owner.cpp, src/xrGame/script_game_object_smart_covers.cpp, src/xrGame/script_game_object_use.cpp, src/xrGame/script_game_object_use2.cpp, src/xrGame/script_entity.cpp, src/xrGame/ai/monsters/basemonster/base_monster_script.cpp]
related: [lua-api/_overview.md, lua-api/game-object-core.md, lua-api/game-object-items.md, lua-api/game-object-actor-social.md, lua-api/callbacks.md, lua-api/ai-actions.md, lua-api/ai-memory.md, lua-api/ai-planner.md, flows/cscript-game-object.md, flows/ai-perception.md, flows/ai-planner.md, flows/script-npc-actions.md, flows/stalker-execution.md, flows/smart-cover.md, flows/monster-ai-control.md, flows/restrictors-passive-sr.md, flows/agent-squad-combat.md]
updated: 2026-12-08
verified: code
---

# Lua API — game_object: NPC & monster AI

`game_object` methods that drive or query AI: perception memory, enemies/dangers, stalker movement and
body/mental state, patrol paths, sight, script animations and sounds, smart covers, combat tuning,
restrictions, doors, and the monster-only (`CBaseMonster` and species) controls. Get NPCs with
`level.object_by_id(id)` or `db.storage[id].object`; they must be online. Each method smart-casts to the
class it needs — "stalker only" = `CAI_Stalker`, "monster only" = `CBaseMonster` (mutants), "AI" =
`CCustomMonster` (both) — and on the wrong class logs a "cannot access class member" error and returns
0/false/nil/"". The enum values these take (`move.*`, `anim.*`, `look.*`, `object.*`, `patrol.*`,
`game_object.game_path`…) and the returned memory/cover/info objects are in `lua-api/ai-actions.md` and
`lua-api/ai-memory.md`. Item/weapon handling on inventories is in `lua-api/game-object-items.md`.

## Script control, binder & planner

- `command(entity_action, high_priority)` — queue a scripted `entity_action` (`lua-api/ai-actions.md`); `true` puts it first.
- `action() → entity_action` — copy of the current queued action, nil if none.
- `action_count() → number` / `action_by_index(i) → entity_action` — inspect the action queue.
- `reset_action_queue()` — clear the scripted action queue.
- `can_script_capture() → bool` — whether the object can be put under script control.
- `motivation_action_manager() → action_planner` — the object's script GOAP planner (stalker brain).
- `bind_object(binder)` / `binded_object() → object_binder` — attach / get the Lua `object_binder` (engine takes ownership).
- `debug_planner(planner)` — DEBUG builds only (absent in release exes): dump a planner's state.

## Perception: memory & visibility

Most also work on the actor (its visual memory); sound/hit memory is AI only.

- `see(obj) → bool` — currently sees `obj` (false when dead); for the actor, "visible now".
- `see(section) → bool` — has any visible-memory object of that section (AI only).
- `memory_time(obj) → number` — level time (ms) of the last memory of `obj`; 0 if none.
- `memory_position(obj) → vector` — last remembered position of `obj`.
- `memory_visible_objects()` / `memory_sound_objects()` / `memory_hit_objects()` — iterators over memory records (`for o in npc:memory_visible_objects() do`).
- `not_yet_visible_objects()` — iterator over objects still accumulating visibility.
- `memory_remove_links(obj)` — forget everything about `obj`.
- `enable_memory_object(obj, enable)` — include/exclude `obj` from AI memory.
- `visibility_threshold() → number` — visibility value at which an object counts as seen.
- `enable_vision(v)` / `vision_enabled() → bool` — toggle visual perception.
- `set_visual_memory_enabled(v)` — same toggle, AI or actor.
- `set_vision_speed(v)` — scale how fast visibility accumulates.
- `set_view_distance_factor(v)` — scale view distance.
- `get_object_visible_distance(obj) → number` — max distance at which `obj` would be seen now.
- `get_object_luminocity(obj) → number` — `obj`'s luminosity as used by vision.
- `make_object_visible_somewhen(obj)` / `make_enemy_visible(enemy)` — stalker only: force `obj` into visual memory.
- `set_sound_threshold(v)` / `restore_sound_threshold()` — AI hearing threshold override / reset.
- `fov() → number` / `set_fov(deg)` — field of view (getter -1 for non-living).
- `range() → number` / `set_range(m)` — view range.
- `who_hit_name()` / `who_hit_section_name() → string` — name / section of the last attacker, nil if none.

## Enemies, dangers, items & corpses

- `best_enemy() → game_object` — AI memory's selected enemy, nil if none.
- `get_enemy() → game_object` — current enemy of a living AI, nil if none or destroyed.
- `best_danger() → danger_object` — selected danger, nil if none.
- `best_item() → game_object` — item the AI memory selected to pick up, nil if none.
- `is_there_items_to_pickup() → bool` — stalker only: an item is selected for pickup.
- `get_corpse() → game_object` — current corpse target, nil if none.
- `get_enemy_strength() → number` — monster only: 0 none, 1 weak … 4 very strong.
- `set_enemy_callback([func[, obj]])` — filter enemies: `func` returns false to reject; no args clears.
- `set_visible_enemy_bias(actor_bias, npc_bias)` — enemy-selection bias toward visible actor / NPCs.
- `set_hit_redirect(max, falloff)` — how strongly being hit redirects enemy choice to the attacker.
- `ignore_monster_threshold(v)` / `ignore_monster_threshold()` / `restore_ignore_monster_threshold()` — stalker only: 0..1 threshold for ignoring monsters.
- `max_ignore_monster_distance(d)` / `max_ignore_monster_distance()` / `restore_max_ignore_monster_distance()` — stalker only: monsters beyond `d` may be ignored.

## Stalker movement & body state

Stalker only unless noted. Getters return stand / danger / no_path defaults on non-stalkers.

- `set_body_state(state)` — `move.standing` or `move.crouch` only (asserts on others).
- `set_movement_type(t)` — `move.walk` / `move.run` / `move.stand`.
- `set_mental_state(s)` — `anim.free` / `anim.danger` / `anim.panic`.
- `set_path_type(t)` — `game_object.game_path` / `level_path` / `patrol_path` / `no_path`.
- `set_detail_path_type(t)` — `move.line` / `move.dodge` / `move.criteria` / `move.curve`….
- `body_state()` / `target_body_state()` — current / requested body state.
- `movement_type()` / `target_movement_type()` — current / requested movement type.
- `mental_state()` / `target_mental_state()` — current / requested mental state.
- `path_type()` — current path type.
- `detail_path_type()` — always returns `move.line` (smooth) as written.
- `set_desired_position([pos])` — target position for level-path movement; no arg clears.
- `set_desired_direction([dir])` — final facing; zero vector ignored, non-unit normalized; no arg clears.
- `set_dest_level_vertex_id(lvid)` — level-path destination; ignored (with error) if invalid or not accessible.
- `set_dest_game_vertex_id(gvid)` — game-path destination; ignored if invalid.
- `set_movement_selection_type(t)` — game-graph selection (`game_object.alifeMovementTypeMask` / `alifeMovementTypeRandom`).
- `movement_enabled(v)` / `movement_enabled() → bool` — AI: enable / query the movement manager.
- `set_movement_hold(v)` — hold the stalker in place.
- `set_enable_movement_collision(v)` — toggle movement collision with other characters.
- `path_completed() → bool` — AI: current path finished.
- `location_on_path(distance, out_vec) → number` — AI: point `distance` m along the path into `out_vec`; returns vertex id.
- `extrapolate_length(v)` / `extrapolate_length() → number` — AI: detail-path extrapolation length.
- `is_body_turning() → bool` — AI: body (or stalker head) still rotating to target.
- `head_orientation() → vector` — direction of the stalker's head; FLT_MAX vector if not a stalker.
- `vertex_in_direction(lvid, dir, max_dist) → number` — AI: farthest accessible vertex from `lvid` along `dir`.
- `level_vertex_id()` / `game_vertex_id() → number` — current AI-map / game-graph vertex.
- `set_npc_position(pos)` — AI: teleport, invalidating the current path.
- `get_movement_speed() → vector` / `set_movement_speed(vel)` — stalker or actor: physics movement velocity.
- `get_current_direction() → vector` — projector (searchlight) only: current beam direction.

## Patrol paths

- `set_patrol_path(name, start, route, random)` — stalker only: follow a patrol (`patrol.start`/`nearest`…, `patrol.stop`/`continue`…).
- `patrol() → string` — current patrol path name ("" if none).
- `inactualize_patrol_path()` — stalker only: force the patrol to be rebuilt.
- `patrol_path_make_inactual()` — AI: same, for any custom monster.
- `set_patrol_extrapolate_callback([func[, obj]])` — AI: callback deciding extrapolation at patrol points; no args clears.

## Sight

- `set_sight(look_type, vec|nil, [look_over_delay])` / `set_sight(look_type, vec, torso_look)` / `set_sight(look_type, torso_look, path)` — stalker only: look by `look.*` type; direction vectors are normalized.
- `set_sight(obj, [torso_look, [fire_object, [no_pitch]]])` — stalker only: look at an object, optionally firing at it.
- `sight_params() → CSightParams` — current sight type, object and vector (dummy type if not a stalker).

## Script animations

- `add_animation(anim, hand_usage, use_movement_controller)` / `add_animation(anim, hand_usage, pos, rot, local)` — stalker only: queue a script animation; refused while a global animation selector is set.
- `clear_animations()` — stalker only: drop queued script animations.
- `animation_count() → number` — queued script animations (-1 if not a stalker).
- `play_cycle(anim, [mix_in])` — play a cycle on any animated visual (mix_in defaults to true).
- `special_danger_move(v)` / `special_danger_move() → bool` — stalker only: special danger-move animation set.
- `is_hit_anim_playing() → bool` — a hit reaction animation is playing.

## Sounds

- `add_sound(prefix, max_count, snd_type, priority, mask, internal_type, [bone])` — AI: register a sound collection; 0 if `internal_type` exists; bone defaults to `bip01_head`.
- `add_combat_sound(prefix, max_count, snd_type, priority, mask, internal_type, bone)` — stalker only: same, with stalker combat sound data.
- `remove_sound(internal_type)` — AI: unregister a sound collection.
- `set_sound_mask(mask)` — AI: allowed-sound mask.
- `play_sound(internal_type, [max_start, min_start, max_stop, min_stop, id])` — AI: play a registered collection; delays in ms.
- `active_sound_count([only_playing]) → number` — AI: queued/playing sounds (-1 if not AI).
- `sound_prefix() → string` / `sound_prefix(p)` — AI: voice prefix for sound paths.
- `death_sound_enabled(v)` / `death_sound_enabled() → bool` — stalker only: play death sound.

## Covers & smart covers

Stalker only.

- `best_cover(pos, enemy_pos, radius, min_enemy_dist, max_enemy_dist) → cover_point` — best cover near `pos` against an enemy position.
- `safe_cover(pos, radius, min_dist) → cover_point` — safest cover near `pos`.
- `find_best_cover(from_pos) → cover_point` — best cover from a threat position.
- `best_cover_invalidate()` — force re-evaluation of the cached best cover.
- `affect_cover() → bool` — brain property: cover affects current behaviour.
- `use_smart_covers_only(v)` / `use_smart_covers_only() → bool` — restrict cover search to smart covers.
- `in_smart_cover() → bool` — currently inside a smart cover.
- `get_current_smart_cover_name()` / `get_current_loophole_id() → string` — current smart cover / loophole ("" if none).
- `set_dest_smart_cover([cover_name])` / `get_dest_smart_cover() → cover_point` / `get_dest_smart_cover_name() → string` — target smart cover; no arg clears.
- `set_dest_loophole([loophole_id])` — target loophole; no arg clears.
- `set_smart_cover_target(pos|obj)` / `set_smart_cover_target()` — fire target from the cover; no arg clears.
- `set_smart_cover_target_selector([func[, obj]])` — Lua callback that picks the cover behaviour each update; no args clears.
- `set_smart_cover_target_idle()` / `set_smart_cover_target_lookout()` / `set_smart_cover_target_fire()` / `set_smart_cover_target_fire_no_lookout()` — force that cover behaviour (no-op when dead).
- `set_smart_cover_target_default(v)` — return to the default behaviour selection.
- `idle_min_time([v])` / `idle_max_time([v])` / `lookout_min_time([v])` / `lookout_max_time([v])` — set with arg, read without: cover state durations (read returns FLT_MAX if not a stalker).
- `in_loophole_fov(cover, loophole, pos)` / `in_current_loophole_fov(pos) → bool` — position inside the loophole's field of view.
- `in_loophole_range(cover, loophole, pos)` / `in_current_loophole_range(pos) → bool` — position within loophole range.
- `apply_loophole_direction_distance(v)` / `apply_loophole_direction_distance() → number` — distance at which loophole direction is applied.
- `movement_target_reached() → bool` — current movement params equal the target (cover reached).
- `suitable_smart_cover(cover_obj) → bool` — cover can be used with the stalker's current or best weapon.
- `get_smart_cover_description() → string` — called on a smart-cover object: its description table id.

## Combat & weapon use (stalker)

- `set_item(object_action, [item, [queue_size, [queue_interval]]])` — stalker only: object-handler goal (`object.fire1`, `object.idle`, `object.strap`…).
- `best_weapon() → game_object` — stalker only: weapon its selector prefers (nil unless the stalker holds it).
- `can_select_weapon(v)` / `can_select_weapon() → bool` — stalker only: allow automatic weapon selection.
- `can_throw_grenades(v)` / `can_throw_grenades() → bool` — stalker only: allow grenade throwing.
- `take_items_enabled(v)` / `take_items_enabled() → bool` — stalker only: allow picking up items.
- `weapon_strapped()` / `weapon_unstrapped() → bool` — stalker only: weapon fully strapped / in hands.
- `is_weapon_going_to_be_strapped(weapon) → bool` — stalker only: the weapon is about to be strapped.
- `accuracy() → number` — inventory owner's weapon accuracy (-1 if not an owner).
- `aim_time(weapon, ms)` / `aim_time(weapon) → number` — stalker only: aiming time for that weapon.
- `aim_bone_id(bone_name)` / `aim_bone_id() → string` — stalker only: bone it aims at.
- `sniper_update_rate(v)` / `sniper_update_rate() → bool` — stalker only: sniper-style slow update.
- `sniper_fire_mode(v)` / `sniper_fire_mode() → bool` — stalker only: sniper fire behaviour.
- `set_fire_queue_scale(size_k, interval_k)` — stalker only: scale burst size and pause.
- `can_kill_enemy()` / `can_kill_member() → bool` — stalker only: line of fire hits the enemy / a friend (false with empty hands).
- `fire_make_sense() → bool` — stalker only: firing now is worthwhile.
- `register_in_combat()` / `unregister_in_combat()` — stalker only: add/remove from the agent manager's combat members.
- `wounded(v)` / `wounded() → bool` — stalker only: scripted wounded state.
- `critically_wounded() → bool` — AI: critical-hit reaction active.
- `set_health_restore_boost(v)` — living entity: health regeneration boost.

## Restrictions & accessibility

AI (stalkers and monsters). Restrictor names are comma-separated strings.

- `add_restrictions(out, in)` / `remove_restrictions(out, in)` — add/remove out- and in-restrictors.
- `remove_all_restrictions()` — drop all script restrictions.
- `in_restrictions()` / `out_restrictions() → string` — current restrictor lists.
- `base_in_restrictions()` / `base_out_restrictions() → string` — spawn-time restrictor lists.
- `accessible(pos|lvid) → bool` — point/vertex allowed by restrictions (false for invalid vertex).
- `accessible_nearest(pos, out_vec) → number` — nearest accessible vertex into `out_vec`; returns -1 if `pos` is already accessible.
- `invalidate_restrictions()` — mark restrictions stale to force recomputation.

## Doors

Called on the door physic object.

- `register_door_for_npc()` / `unregister_door_for_npc()` — add/remove this object in the AI door registry.
- `on_door_is_open()` / `on_door_is_closed()` — tell the AI the door state changed.
- `lock_door_for_npc()` / `unlock_door_for_npc()` — forbid/allow NPCs to use the door.
- `is_door_locked_for_npc()` / `is_door_blocked_by_npc() → bool` — locked for NPCs / an NPC is blocking it.

## Monster state & info

Monster only; getters return -1 / false / 0 on other objects.

- `get_monster_state() → number` — current state-manager state id (-1 if none).
- `is_monster_jumping() → bool` — a jump is in progress.
- `get_monster_jump_flags() → number` — active jump flag mask while jumping, else 0. ‡
- `get_monster_rank() → number` — monster rank.
- `get_monster_morale() → number` — morale.
- `get_psy_influence()` / `get_radiation_influence()` / `get_fire_influence() → number` — current environmental influence values.
- `get_sound_info() → SoundInfo` — last remembered sound (who, danger, position, power, time, type).
- `get_monster_hit_info() → MonsterHitInfo` — last hit (who, direction, time, position, count).
- `get_monster_enemy_info() → MonsterEnemyInfo` — enemy manager state (enemy, position, vertex, last seen, count).
- `get_monster_home_info() → MonsterHomeInfo` — home point, radii, aggressive, has/at home.
- `get_monster_movement_info() → MonsterMovementInfo` — current/target/real velocity, path completed/actual, path capturer. ‡
- `ability_invisibility()` / `ability_can_drag()` / `ability_psi_attack()` / `ability_earthquake() → bool` — species ability flags.
- `ability_can_jump()` / `ability_rotation_jump()` / `ability_jump_over_physics()` / `ability_run_attack()` / `ability_distant_feel() → bool` — movement/attack ability flags.
- `can_attack_on_move() → bool` — supports attack-on-move.
- `get_monster_cover_vertex(enemy_pos, min_dist, max_dist) → number` — cover vertex against `enemy_pos`, -1 if none.

## Monster control & tuning

Monster only.

- `set_home(path_name|lvid, r_min, r_max, aggressive, r_mid)` / `remove_home()` — set / clear home area.
- `berserk()` — switch to berserk.
- `set_custom_panic_threshold(v)` / `set_default_panic_threshold()` — override / restore panic threshold.
- `set_force_anti_aim(v)` / `get_force_anti_aim() → bool` — force the anti-aim reaction.
- `set_override_animation(name)` / `set_override_animation(anim_type, index)` / `clear_override_animation()` — force an animation.
- `skip_transfer_enemy(v)` — don't share enemies with group members.
- `set_monster_melee_strike(anim_left, anim_right, rear_arc_deg)` — rear melee strike animations; arc ≤ 0 means 120°.
- `set_monster_attack_dist(min, max)` — melee attack distance.
- `set_monster_jump_params(min_dist, max_dist, max_angle, max_height, delay_ms)` — jump control parameters.
- `set_monster_jump_flags(auto_aim, prepare_in_move, ground_skip, auto_aim_factor)` — jump behaviour flags.
- `set_monster_attack_on_move_params(max_go_close_time, far_r, prepare_r, prepare_time, attack_r, update_side_period, prediction)` — attack-on-move tuning.
- `set_monster_run_attack_params(min_dist, max_dist, min_delay_ms, max_delay_ms)` — run-attack tuning.
- `set_monster_aura_params(aura, linear, quadratic, max_power, max_dist)` — aura falloff/power; logs error for unknown aura.
- `set_monster_turn_factor(f)` — turn speed multiplier.
- `set_monster_dest(pos)` / `clear_monster_dest()` — override / clear path destination.
- `try_monster_jump(pos, factor, skip_prepare) → bool` — attempt a jump to `pos`.
- `try_monster_rotation_jump()` / `try_monster_run_attack()` / `try_monster_threaten() → bool` — attempt that action now.
- `monster_capture_control(type)` / `monster_release_control(type) → bool` — take / give back a control channel (`ControlCom::EControlType` int) for script.
- `is_monster()` / `is_custom_monster() → bool` — type tests: mutant (`CBaseMonster`) / any AI (`CCustomMonster`).
- `phantom_set_enemy(enemy)` — phantom only: set its target.

## Species-specific

- `burer_set_force_gravi_attack(v)` / `burer_get_force_gravi_attack() → bool` — burer: force the gravi attack.
- `set_burer_gravi_params(cooldown_ms, min_dist, max_dist, speed, radius, hit_power)` — burer gravi wave; negative keeps a value.
- `set_burer_tele_params(max_objects, find_radius, min_dist, max_dist, fly_velocity)` — burer telekinesis; negative keeps a value.
- `get_burer_shield_active() → bool` — burer shield raised. ‡
- `set_chimera_attack_params(radius, prepare_timeout_ms, attack_timeout_ms, prepare_jumps, attack_jumps)` — chimera attack tuning.
- `get_chimera_attack_phase() → number` — chimera: 0 none, 1 rotate, 2 prepare jump. ‡
- `set_controller_tube_params(damage, see_duration_ms, min_delay_ms, min_distance)` — controller psy tube; negative keeps a value.
- `set_controller_stamina_hit(v)` — controller stamina hit.
- `poltergeist_set_actor_ignore(v)` / `poltergeist_get_actor_ignore() → bool` — poltergeist ignores the actor.
- `set_poltergeist_detection_params(near_f, far_f, far_range, speed_f, loose_speed)` — poltergeist detection.
- `set_poltergeist_height_params(h_min, h_max, change_vel, min_time_ms, max_time_ms)` — poltergeist flight height.
- `get_poltergeist_hidden() → bool` — poltergeist currently invisible. ‡
- `get_poltergeist_subtype() → number` — 1 flame, 2 telekinesis, 0 other. ‡
- `force_visibility_state(s)` / `get_visibility_state() → number` — bloodsucker: -1 unset, 0 none, 1 partial, 2 full.
- `set_invisible(v)` — bloodsucker: activate/deactivate invisibility manually.
- `set_manual_invisibility(v)` — bloodsucker: give invisibility control to script.
- `set_vis_state(v)` — bloodsucker: 1 visible, -1 invisible.
- `set_bloodsucker_vis_timing(min_delay_ms)` — bloodsucker: minimum delay between visibility changes.
- `set_alien_control(v)` — bloodsucker: alien (scripted) control mode.
- `set_enemy(obj)` — bloodsucker: set its enemy.
- `set_collision_off(v)` — bloodsucker: disable character collision.
- `set_capture_anim(enemy, anim, pos, factor)` — bloodsucker: drag-jump capture of `enemy`.
- `force_stand_sleep_animation(i)` / `release_stand_sleep_animation()` — bloodsucker: force / release a sleep animation.
- `fake_death_fall_down() → bool` / `fake_death_stand_up()` — zombie: fake death and recovery.

## Deeper

- `src/xrGame/script_game_object_script2.cpp` (`script_register_game_object1`) and
  `script_game_object_script3.cpp` (`script_register_game_object2`) — the `.def` lines.
- `src/xrGame/script_game_object3.cpp` — stalker movement/sight/animation, monster getters/tuning;
  `script_game_object2.cpp` — memory, ignore-monster thresholds.
- `src/xrGame/script_game_object_inventory_owner.cpp` — restrictions, combat flags, doors;
  `script_game_object_smart_covers.cpp` — smart-cover methods.
- `src/xrGame/script_game_object_use2.cpp` — bloodsucker/burer/poltergeist/zombie, monster infos, home.
- `src/xrGame/script_game_object4.cpp` — sounds, wounded, sight params.

## Maintenance

- Re-scan `script_register_game_object1/2` for NPC/monster `.def` lines; regenerate with
  `claudedocs/kb/lua-api/_tools/extract_lua_api.py` + `slice.py` (see `lua-api/_overview.md`).
- Drop the ‡ markers (monster getters) once the local branch includes upstream past `6082a1450`.
- If the file grows past ~350 bullets, split the monster sections into `game-object-monster.md`.
