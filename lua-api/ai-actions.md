---
domain: lua-api/ai-actions
tags: [lua, luabind, lua-api, ai, script-control, monsters]
sources: [src/xrGame/script_entity_action_script.cpp, src/xrGame/script_movement_action_script.cpp, src/xrGame/script_watch_action_script.cpp, src/xrGame/script_animation_action_script.cpp, src/xrGame/script_sound_action_script.cpp, src/xrGame/script_particle_action_script.cpp, src/xrGame/script_object_action_script.cpp, src/xrGame/script_action_condition_script.cpp, src/xrGame/script_monster_action_script.cpp, src/xrGame/script_monster_hit_info_script.cpp, src/xrGame/script_entity_action_inline.h, src/xrGame/script_movement_action.h, src/xrGame/script_watch_action.h, src/xrGame/script_sound_action.h, src/xrGame/script_particle_action.h, src/xrGame/script_object_action.h, src/xrGame/script_entity.cpp]
related: [lua-api/_overview.md, lua-api/ai-planner.md, lua-api/ai-memory.md, lua-api/game-object-npc.md, flows/script-npc-actions.md, flows/monster-ai-control.md]
updated: 2026-12-08
verified: code
---

# Lua API — scripted NPC actions (entity_action and its parts)

Value objects a script builds and queues on an NPC, monster, trader or vehicle with
`obj:command(entity_action, high_priority)` (see lua-api/game-object-npc.md). An `entity_action` bundles one
of each part — `move`, `look`, `anim`, `sound`, `particle`, `object`, `act` — plus a `cond` that says when the
action is finished. The queue only runs while the object is under script control (`obj:script(true, name)`);
`command` copies the action, so editing the Lua object afterwards has no effect. Mechanics:
flows/script-npc-actions.md. Enum values are numbers on the class table, e.g. `move.run`, `look.point`.

## entity_action — the bundle

Ctors: `entity_action()`, `entity_action(entity_action)` (copy).

- `set_action(part)` — copy a `move`, `look`, `anim`, `sound`, `particle`, `object`, `cond` or `act` into the bundle (one slot per type; last set wins).
- `move() / look() / anim() / sound() / particle() / object() → bool` — whether that part has completed.
- `time() → bool` — true once the `cond` lifetime (ms) has elapsed (also true with no lifetime: the unsigned -1 default wraps).
- `all() / completed() → bool` — true when every part flagged in `cond` is done; always false on the first call, true from the second if no flags are set.

## cond — completion condition

Ctors: `cond()`, `cond(flags)`, `cond(flags, time_ms)` — `flags` is a sum of the values below; `time_ms` is a lifetime measured from when the action starts (ms of level time; -1 = none).

- Flags: `cond.move_end`, `look_end`, `anim_end`, `sound_end`, `object_end`, `time_end`, `act_end` — the action completes when every flagged part is done.

## move — movement part

Stalker / human ctors (body, move, path come from the enums below; `speed` optional):
- `move(body, move_type, path_type, game_object[, speed])` — walk to an object.
- `move(body, move_type, path_type, patrol[, speed])` — follow a patrol path.
- `move(body, move_type, path_type, vector[, speed])` — go to a position.
- `move(vector, speed)` — straight to a position with no path building.
- `move(input_keys[, speed])` — vehicle control keys (`move.fwd + move.left` …).

Monster ctors (`act` is a `move.<monster>` value; `dist` = distance to path end at which the move counts as done, -1 default; `speed_param` = `move.default|force`):
- `move(act, vector[, dist[, speed_param]])`, `move(act, patrol[, dist[, speed_param]])`, `move(act, game_object[, dist[, speed_param]])`.
- `move(act, level_vertex_id, vector[, dist])` — target vertex + position.
- `move()` — empty part.

Setters:
- `body(v)` / `move(v)` / `path(v)` — set body state / movement type / path type.
- `object(game_object)` — set the object to walk to.
- `position(vector)` — set the target position.
- `input(keys)` — set vehicle input keys.
- `patrol(path, name)` — takes the engine `CPatrolPath`, which is not exported; use the ctor with a `patrol` instead.
- `completed() → bool` — this part done.

Enums:
- body: `move.crouch`, `move.standing`.
- move type: `move.walk`, `move.run`, `move.stand`.
- path: `move.line`, `move.curve` (both smooth), `move.dodge`, `move.criteria`, `move.curve_criteria` (both smooth-criteria).
- input keys (bit flags): `move.none`, `fwd`, `back`, `left`, `right`, `up`, `down`, `handbrake`, `on`, `off` (engine on/off).
- monster move: `move.walk_fwd`, `walk_bkwd`, `run_fwd`, `drag`, `jump`, `steal`, `walk_with_leader`, `run_with_leader`.
- monster speed param: `move.default`, `move.force`.

## look — sight part

Ctors: `look()`, `look(type)`, `look(type, vector)` (direction or point, per type), `look(type, game_object[, bone_name])`;
searchlight forms `look(vector, vel_x, vel_y)` and `look(game_object, vel_x, vel_y)` (bone turn speeds).

- `object(game_object)` — look at an object.
- `direct(vector)` — look along a direction.
- `type(sight_type)` — set the sight type.
- `bone(name)` — bone of the watched object to aim at.
- `completed() → bool` — this part done.
- Enum: `look.path_dir`, `search`, `danger` (cover sight type), `point`, `fire_point`, `cur_dir`, `direction`. Full sight-type list is `CSightParams` (lua-api/ai-memory.md).

## anim — animation part

Ctors: `anim()`, `anim(name[, use_movement_controller])`, `anim(mental_state)`, monster `anim(monster_anim, index)`.

- `anim(name)` — set the animation to play.
- `type(mental_state)` — set mental state (`anim.free|danger|panic`).
- `completed() → bool` — this part done.
- Mental state enum: `anim.free`, `anim.danger`, `anim.panic`.
- Monster anim enum: `anim.stand_idle`, `capture_prepare`, `sit_idle`, `lie_idle`, `eat`, `sleep`, `rest`, `attack`, `look_around`, `turn`.

## sound — sound part

Ctors (`pos_offset`, `angles` are vectors, default zero; `looped` default false; sound is a path string or a `sound_object`):
- `sound(path, bone[, pos_offset[, angles[, looped]]])` — play attached to a bone.
- `sound(path, vector[, angles[, looped]])` — play at a world position.
- `sound(sound_object, bone, pos_offset[, angles[, looped]])` / `sound(sound_object, vector[, angles[, looped]])` — same with a prebuilt `sound_object`.
- `sound(monster_sound_type[, delay])` — monster sound by type (`sound.idle` …).
- `sound(path, bone, head_anim)` — trader speech with a `MonsterSpace.head_anim_*` face animation.
- `sound()` — empty part.

Setters:
- `set_sound(path|sound_object)` — set the sound.
- `set_sound_type(snd_type)` — AI-perceived sound type (`snd_type` enum).
- `set_bone(name)` / `set_position(vector)` / `set_angles(vector)` — attach bone / position / angle offset.
- `completed() → bool` — this part done.
- Monster sound enum: `sound.idle`, `eat`, `attack`, `attack_hit`, `take_damage`, `die`, `threaten`, `steal`, `panic`.

## particle — particle part

Ctors: `particle()`, `particle(name, bone[, particle_params[, auto_remove]])`, `particle(name, particle_params[, auto_remove])` — `particle_params(pos, angles, velocity)` gives offsets.

- `set_particle(name, auto_remove)` — set the effect.
- `set_bone(name)` / `set_position(vector)` / `set_angles(vector)` / `set_velocity(vector)` — placement.
- `completed() → bool` — this part done.

## object — item / weapon part

Ctors: `object()`, `object(action)`, `object(game_object, action[, queue_size])` (queue_size = fire burst), `object(bone_name, action)`.

- `action(state)` — set what to do with the item.
- `object(game_object|bone_name)` — set the target item (or bone).
- `completed() → bool` — this part done.
- Enum: `object.idle`, `show`, `hide`, `take`, `drop`, `strap`, `aim1`, `aim2`, `reload` (= `reload1`), `reload2`, `fire1`, `fire2`, `switch1`, `switch2`, `activate`, `deactivate`, `use`, `turn_on`, `turn_off`, `dummy`.

## act — monster global action

Ctors: `act()`, `act(type)`, `act(type, game_object)` (target, e.g. enemy or corpse).

- Enum: `act.rest`, `act.eat`, `act.attack`, `act.panic`.

## MonsterSpace — shared monster constants

- `MonsterSpace.sound_script` — first monster sound id reserved for scripts.
- `MonsterSpace.head_anim_normal`, `head_anim_angry`, `head_anim_glad`, `head_anim_kind` — trader face animations for `sound(path, bone, head_anim)`.

## Deeper

- `src/xrGame/script_entity_action_inline.h` (`CScriptEntityAction::CheckIfActionCompleted`, `SetAction`).
- `src/xrGame/script_entity.cpp` (`CScriptEntity::AddAction`, `ProcessScripts`) — queueing and high-priority insert.
- `src/xrGame/script_movement_action.cpp`, `script_movement_action_inline.h` — ctor variants and goal types.
- `src/xrGame/script_watch_action_inline.h`, `script_sound_action_inline.h`, `script_particle_action_inline.h`, `script_object_action_inline.h`.
- `src/xrGame/CarInput.cpp` — how `move` input keys drive vehicles.

## Maintenance

- Re-scan `script_register` in `script_entity_action_script.cpp`, `script_movement_action_script.cpp`, `script_watch_action_script.cpp`, `script_animation_action_script.cpp`, `script_sound_action_script.cpp`, `script_particle_action_script.cpp`, `script_object_action_script.cpp`, `script_action_condition_script.cpp`, `script_monster_action_script.cpp`, and the `MonsterSpace` class in `script_monster_hit_info_script.cpp`.
- The catalog is regenerated with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see lua-api/_overview.md).
