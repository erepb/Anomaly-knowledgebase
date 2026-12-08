---
domain: lua-api/game-object-core
tags: [lua, luabind, lua-api, physics, zone, animation]
sources: [src/xrGame/script_game_object.h, src/xrGame/script_game_object_script.cpp, src/xrGame/script_game_object_script2.cpp, src/xrGame/script_game_object_script3.cpp, src/xrGame/script_game_object.cpp, src/xrGame/script_game_object2.cpp, src/xrGame/script_game_object3.cpp, src/xrGame/script_game_object4.cpp, src/xrGame/script_game_object_use.cpp, src/xrGame/script_bind_macroses.h, src/build_config_defines.h]
related: [lua-api/_overview.md, lua-api/game-object-items.md, lua-api/game-object-npc.md, lua-api/game-object-actor-social.md, lua-api/callbacks.md, lua-api/engine-classes.md, lua-api/vehicles.md, lua-api/world-objects.md, lua-api/physics.md, lua-api/script-attachments.md, flows/cscript-game-object.md, features/script-attachments.md, flows/anomaly-zones.md, flows/physics-objects-ragdoll.md, flows/vehicles-holder.md]
updated: 2026-12-08
verified: code
---

# Lua API — game_object: core

`game_object` is the Lua face of every online engine object (C++ `CScriptGameObject`). Get one with
`level.object_by_id(id)` (nil when the object is offline), `db.actor` / `get_actor()`, `db.storage[id].object`,
or as an argument of an engine callback (`lua-api/callbacks.md`). This file covers what applies to any object:
identity, transform, health-style properties, bones/visuals/shaders, physics, zones, holders, type tests and
casts. Siblings: `lua-api/game-object-items.md` (inventory, trade, weapons, artefacts),
`lua-api/game-object-npc.md` (AI, memory, movement, sight, monsters), `lua-api/game-object-actor-social.md`
(actor tuning, info portions, dialogs, tasks, relations).

Caveats: most methods smart-cast to one engine class and, on the wrong type, log an error and return a default
(0, -1, false, nil); some instead crash (noted below). Release luabind skips the arity check on methods with a
single overload: omitted trailing bool/number args read as false/0 (so `xform()` means `xform(false)`), but an
omitted object/vector arg can crash. Overloaded methods (all `bone_*`, `inside`, `set_callback`) need an exact
argument count. A `game_object` held across frames dangles once the object is destroyed; re-fetch by id.

## Identity & ids

- `id() → number` — object id (u16), same as the server-object id.
- `story_id() → number` — story id, or 4294967295 (invalid u32) when none.
- `section() → string` — config section name.
- `name() → string` — unique object name.
- `clsid() → number` — engine class id; compare with `clsid.*` constants.
- `parent() → game_object|nil` — owner (e.g. the inventory owner of an item); nil when not parented.
- `spawn_ini() → ini_file|nil` — the object's spawn custom data (logic ini).

## Transform & position

- `position() → vector` — world position.
- `direction() → vector` — forward direction vector of the object's transform.
- `angle() → vector` — heading/pitch/bank (radians) from the world matrix.
- `center(hud) → vector` — center of the bounding sphere; `hud=true` uses the HUD model of a HUD item.
- `xform(hud) → matrix` — world matrix; `hud=true` gives a HUD item's HUD transform.
- `bounding_box(hud) → Fbox` — local bounding box of the visual (HUD model when `hud=true`).
- `force_set_position(pos, enable)` — teleport any physics-shell holder (items, bodies, NPCs, cars); `enable=true` wakes the shell.
- `force_set_rotation(hpb, enable)` — set rotation from an HPB vector (radians) keeping position; physics-shell holders.
- `force_set_angle(hpb, activate)` — like `force_set_rotation`; needs a physics shell (with `activate=true` and no shell it crashes).
- `set_spatial_type(n)` / `get_spatial_type() → number` — raw `spatial.type` bit mask (render/collision registration flags).

## Health-style properties (living entities)

Fields on `CEntityAlive` objects (actor, stalkers, monsters); reading on other objects logs an error and gives -1.

- `health` (rw, number 0..1) — current health; assignment sets the absolute value.
- `psy_health` (rw, number) — psy health.
- `power` (rw, number) — stamina.
- `satiety` (rw, number) — satiety; actor only (the setter is a no-op on NPCs).
- `radiation` (rw, number) — accumulated radiation.
- `morale` (rw, number) — entity morale.
- `bleeding` (rw, number) — read: current bleeding speed; write: heals wounds by that fraction (not an absolute set).
- `change_health(d)` / `change_psy_health(d)` / `change_power(d)` / `change_satiety(d)` / `change_radiation(d)` / `change_morale(d)` — add a delta to the condition value.
- `set_health_ex(hp)` — set health directly on any `CEntity`, clamped to -0.01..1 (bypasses condition logic).
- `max_health() → number` — max health; -1 if not an entity.
- `alive() → bool` — false for dead or non-entity objects.
- `death_time() → number` — level time (ms) of death.
- `game_death_time() → CTime` — game time of death.
- `kill(who, bypass)` — kill, crediting `who` (nil = self). For the actor, unless `bypass=true` it only fires `callback.actor_before_death` and the actor survives.
- `hit(hit)` — apply a `hit` object (power, type, direction, bone name, draftsman) via a GE_HIT event.
- `invulnerable() → bool` / `invulnerable(bool)` — damage immunity; NPCs/monsters (`CCustomMonster`) only.
- `disable_hit_marks() → bool` / `disable_hit_marks(bool)` — hide the actor's hit-direction marks; actor only.

## Script control & callbacks

- `script(bool, name)` / `get_script() → bool` / `get_script_name() → string` — take or release script control of an NPC/monster under a script name (for `command()` actions).
- `set_callback(callback.X, fn[, obj])` / `set_callback(callback.X)` — set or clear a per-object engine callback; arguments per type in `lua-api/callbacks.md`.
- `set_fastcall(fn, obj)` — run `fn(obj)` every physics step until it returns true; one per object (replaces the previous).

## Bones

`hud=true` reads the HUD model of a HUD item, or the actor's first-person hands; otherwise the world visual.
Ids are numbers; 65535 means "no bone".

- `bone_id(name[, hud]) → number` / `get_bone_id(name[, hud])` — bone index by name; 65535 if missing.
- `bone_name(id[, hud]) → string` — bone name; "" if invalid.
- `bone_position(id|name[, hud]) → vector` — world position of the bone; an invalid bone falls back to the root bone.
- `bone_direction(id|name[, hud]) → vector` — HPB angles (radians) of the bone's world matrix.
- `bone_transform(id|name[, hud[, prev]]) → matrix` — bone world matrix; `prev=true` gives last frame's (HUD models only).
- `bone_parent(id|name[, hud]) → number` — parent bone id; 65535 for the root or an out-of-range id.
- `list_bones(hud) → table` — `{ [bone_id] = bone_name }` for every bone.
- `GetBulletCheckVisual() → bool` / `SetBulletCheckVisual(bool)` — whether bullets validate hits against the visual mesh (section default `bullet_check_visual`).

## Visual & shaders

- `get_visual_name() → string` / `set_visual_name(visual, force)` — read or swap the model (sends GE_CHANGE_VISUAL; actor/stalker change visual properly); `force` is ignored.
- `get_shaders(hud) → table` — `{ [child_id] = {shader=, texture=} }` per submesh; `{error=true}` if no skeleton.
- `get_default_shaders(hud) → table` — same shape, the original (unmodified) shader/texture per submesh.
- `set_shader(id, shader, texture, hud)` — override shader/texture of submesh `id`; `id < 1` applies to all submeshes.
- `reset_shader(id, hud)` — restore submesh `id` (or all, `id < 1`) to defaults.
- `get_legs_shaders() → table` / `set_legs_shader(id, shader, texture)` / `reset_legs_shader(id)` — same for the actor's first-person legs model; actor only, empty/no-op when legs are inactive.

## Attachments

Script-attached models (`script_attachment`, see `lua-api/script-attachments.md`).

- `add_attachment(name, model) → script_attachment` — attach a new model under `name`.
- `get_attachment(name) → script_attachment|nil` — attachment by name.
- `remove_attachment(name|attachment)` — detach and destroy.
- `iterate_attachments(fn)` — call `fn(name, attachment)` for each; return true to stop.

## Physics & particles

- `get_physics_shell() → physics_shell|nil` — the object's physics shell (nil if none or not activated).
- `get_physics_object() → CPhysicObject|nil` — cast to a physic object.
- `set_const_force(dir, value, ms)` — apply a constant force along `dir` for `ms` milliseconds; needs a physics shell.
- `start_particles(effect, bone)` / `stop_particles(effect, bone)` — play/stop a particle effect on a visible bone (asserts the bone exists).
- `get_luminocity() → number` / `get_luminocity_hemi() → number` — lighting at the object as computed by the renderer (0 if not rendered).
- `iterate_feel_touch(fn)` — call `fn(id)` for each object in this object's touch list; no-op if it has no touch feeler.

## Use & tip text

Usable objects (`CUsableScriptObject`: physic objects, NPCs, inventory boxes).

- `set_tip_text(text)` / `set_tip_text_default()` — set or restore the "use" prompt text.
- `set_nonscript_usable(bool)` — whether the engine itself may handle "use" (false = only scripts react via `callback.use_object`).

## Holders & vehicles

- `get_holder_class() → holder` — this object as a holder (car, mounted gun); logs if not a holder.
- `get_current_holder() → holder|nil` — the holder the actor (or stalker) is currently in.
- `get_car() → CCar` — this object as a car; crashes if it is not one.
- `get_helicopter() → CHelicopter` — this object as a helicopter; crashes if not one.
- `get_stmgun() → CWeaponStatMgun` — this object as a mounted gun; crashes if not one.
- `get_projector() → CProjector|nil` — this object as a searchlight.
- `get_hanging_lamp() → hanging_lamp` — this object as a lamp; crashes if not one.
- `get_campfire() → CZoneCampfire|nil` — this object as a campfire zone.
- `attach_vehicle(vehicle, force)` — put the actor (or a stalker) into a holder object.
- `detach_vehicle(force)` — take the actor (or a stalker) out of its holder.
- `get_attached_vehicle() → game_object|nil` — holder object the actor/stalker is attached to.

## Zones, anomalies, restrictors, level changers

- `inside(pos[, eps]) → bool` — whether a point (sphere of radius `eps`) is inside a space restrictor/zone.
- `active_zone_contact(id) → bool` — whether object `id` is currently inside this script zone.
- `get_restrictor_type() → number` / `set_restrictor_type(t)` — restrictor type (255 if not a restrictor); the setter also registers the restrictor for non-none types.
- `force_set_restrictor_type(t)` — change type, unregistering/re-registering the restrictor; invalid types are rejected.
- `enable_anomaly()` / `disable_anomaly()` / `is_enabled_anomaly() → bool` — anomaly zone on/off; anomaly zones only (crashes otherwise, as do the next four).
- `get_anomaly_power() → number` / `set_anomaly_power(p)` — zone max power.
- `get_anomaly_radius() → number` / `set_anomaly_radius(r)` — zone effective radius.
- `set_anomaly_position(pos)` — move the anomaly zone.
- `set_idle_particles(effect, idle_light)` — replace the zone's idle particle effect.
- `enable_level_changer(bool)` / `is_level_changer_enabled() → bool` — toggle a level changer; no-op on other objects.
- `set_level_changer_invitation(text)` — prompt text of a level changer.

## Devices, patrol points, misc

- `is_device_enabled() → bool` / `set_device_enabled(bool)` — on/off flag of a PDA or custom device.
- `psy_factor() → number` / `set_psy_factor(v)` — PDA psy factor; PDA only.
- `power_critical() → number` — the item's lowest usable battery charge; inventory items only.
- `set_previous_point(i)` / `set_start_point(i)` / `get_current_point_index() → number` — patrol point index of an NPC/monster's patrol path manager.
- `set_aim_params(max_angle, min_angle, min_speed, predict_time)` — stalker aiming parameters; stalker only.
- `reset_bone_protections(imm_sect, bone_sect)` — reload a stalker's hit immunities and bone protection from sections; stalker only.
- `destroy_object()` — request destruction of the object (GE_DESTROY); safe to call repeatedly.

## Type tests

Each returns true when the object is (derives from) the engine class.

- `is_entity_alive() → bool` — `CEntityAlive` (actor, stalkers, monsters, crows).
- `is_actor() → bool` — the actor.
- `is_helmet() → bool` — helmet item.
- `is_space_restrictor() → bool` — any space restrictor (includes zones).
- `is_anomaly() → bool` — anomaly zone (`CCustomZone`).
- `is_stalker() → bool` — stalker NPC (`CAI_Stalker`).
- `is_trader() → bool` — trader NPC (`CAI_Trader`).

Other type tests: item ones (`is_weapon`, `is_outfit`, `is_inventory_item`, …) in
`lua-api/game-object-items.md`; `is_monster` / `is_custom_monster` in `lua-api/game-object-npc.md`.

## Casts (non-item)

Return the object as the named engine class, or nil. Classes are documented in `lua-api/engine-classes.md`,
`lua-api/vehicles.md` and `lua-api/world-objects.md`; item casts are in `lua-api/game-object-items.md`.

- `cast_Actor() → CActor|nil` — actor.
- `cast_Car() → CCar|nil` — car.
- `cast_Heli() → CHelicopter|nil` — helicopter.
- `cast_CustomZone() → CCustomZone|nil` — any anomaly zone.
- `cast_TorridZone() → CTorridZone|nil` — torrid (moving/burning) zone.
- `cast_MosquitoBald() → CMosquitoBald|nil` — mosquito-bald type zone.
- `cast_ZoneCampfire() → CZoneCampfire|nil` — campfire zone.

## game_object constants

Integer values on the class: `game_object.friend`.

- Relation types: `friend`, `neutral`, `enemy`, `dummy` — returned by `relation()`, used by `set_relation()`.
- Action types: `movement`, `watch`, `animation`, `sound`, `particle`, `object`, `action_type_count` — `entity_action` parts; also the 2nd arg of `callback.action_*`.
- Path types: `game_path`, `level_path`, `patrol_path`, `no_path` — for `set_path_type()`.
- ALife movement selection: `alifeMovementTypeMask`, `alifeMovementTypeRandom` — for `set_movement_selection_type()`.
- PDA message kinds: `dialog_pda_msg`, `info_pda_msg`, `no_pda_msg` (legacy).
- Actor relation actions: `relation_kill` (0), `relation_attack` (1), `relation_fight_help_human` (2), `relation_fight_help_monster` (4) — bits of `get_actor_relation_flags()`.

## Deeper

- `src/xrGame/script_game_object_script.cpp:CScriptGameObject::script_register` — chains the three registration functions; also registers `callback`, `inventory`, `monster_state` enums.
- `src/xrGame/script_game_object_script2.cpp:script_register_game_object1` — properties, ids/transform, relation/action/path constants.
- `src/xrGame/script_game_object_script3.cpp:script_register_game_object2` — bones, zones, holders, casts, type tests, attachments, shaders.
- `src/xrGame/script_game_object.cpp` (bones, shaders, `get_shaders`/`set_shader_tex` helpers), `script_game_object3.cpp` (anomaly/restrictor, force_set_*), `script_game_object4.cpp` (`TEST_OBJECT_CLASS`, `SPECIFIC_CAST` macros).
- `src/xrGame/script_bind_macroses.h` — `BIND_FUNCTION10/01` macros behind the health properties.
- `flows/cscript-game-object.md` — how the class is split and delegates to engine classes.

## Maintenance

- Re-scan `script_register_game_object1` (script_game_object_script2.cpp) and `script_register_game_object2` (script_game_object_script3.cpp) for `.def`/`.property`/`.enum_` changes; the item/NPC/actor parts live in the sibling files.
- Several exports are behind `build_config_defines.h` switches (`GAME_OBJECT_EXTENDED_EXPORTS`, `GAME_OBJECT_TESTING_EXPORTS`, `ENABLE_CAR`, `CBULLETMANAGER_EX`, `STATIONARYMGUN_NEW`, `PROJECTOR_NEW`); re-check them if a define is turned off.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and `slice.py` (see `lua-api/_overview.md`); this file's slice is `go_core`.
