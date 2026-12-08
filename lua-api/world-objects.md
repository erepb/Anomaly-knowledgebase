---
domain: lua-api/world-objects
tags: [lua, luabind, lua-api, anomaly, zone, lamp, explosive, physics]
sources: [src/xrGame/CustomZone_script.cpp, src/xrGame/HairsZone_script.cpp, src/xrGame/MosquitoBald_script.cpp, src/xrGame/mincer_script.cpp, src/xrGame/ZoneCampfire.cpp, src/xrGame/HangingLamp.cpp, src/xrGame/HangingLamp.h, src/xrGame/searchlight_script.cpp, src/xrGame/searchlight.cpp, src/xrGame/searchlight.h, src/xrGame/PhysicObject_script.cpp, src/xrGame/PhysicObject.cpp, src/xrGame/ExplosiveScript.cpp, src/xrGame/Explosive.cpp, src/xrGame/space_restrictor_script.cpp, src/xrGame/script_zone_script.cpp, src/xrGame/actor_script.cpp, src/xrGame/smart_cover_object_script.cpp, src/xrGame/script_game_object_script3.cpp, src/xrGame/script_game_object4.cpp]
related: [lua-api/_overview.md, lua-api/vehicles.md, lua-api/physics.md, lua-api/render-fx.md, lua-api/game-object-core.md, lua-api/game-object-npc.md, flows/anomaly-zones.md, flows/zones-anomaly-configs.md, flows/anomaly-field-binders.md, flows/world-object-binders.md, flows/physics-object-schemes.md, flows/restrictors-active-sr.md, flows/smart-cover.md, flows/consumables-explosives.md]
updated: 2026-12-08
verified: code
---

# Lua API — world objects (zones, lamps, projectors, physic objects, explosives)

Engine classes of placed level objects. Most of them are registered only so that
`class_registrator.script` can bind a clsid to a client class through `object_factory` (`cs_register`):
they expose just a default constructor, and Lua never constructs or calls them directly. The few with
methods are reached from a `game_object`: `obj:get_campfire()`, `obj:get_projector()`,
`obj:get_physics_object()` (all return nil on the wrong class), `obj:get_hanging_lamp()` (logs an error,
then `NODEFAULT` — fatal in debug, undefined in release — on the wrong class) and `obj:cast_Explosive()`.
Zone behavior (enable/disable, power), level-changer state and smart-cover queries are `game_object`
methods (`enable_anomaly`, `set_anomaly_power`, `enable_level_changer`, `get_smart_cover_description`, …),
catalogued in `lua-api/game-object-core.md` / `lua-api/game-object-npc.md`.

## Factory-only client classes (constructor only)

- `CCustomZone()` — base anomaly zone class.
- `CMincer()` — gravitational anomaly (`zone_mincer_s` / `zone_galant_s` clsids).
- `CMosquitoBald()` — generic damaging anomaly zone.
- `CRadioactiveZone()` — radiation field zone.
- `CTorridZone()` — torrid anomaly zone (`zone_torrid_s`).
- `CHairsZone()` — burnt fuzz anomaly zone (`zone_bfuzz_s`).
- `CAmebaZone()` — ameba anomaly zone.
- `CNoGravityZone()` — no-gravity anomaly zone.
- `CDestroyablePhysicsObject()` — breakable physics object.
- `CSpaceRestrictor()` — space restrictor.
- `CLevelChanger()` — level-change zone (not registered in `BENCHMARK_BUILD`).
- `ce_script_zone()` — script restrictor client class (`DLL_Pure`-based; used for `script_restr`).
- `ce_smart_zone()` — smart terrain client class (`DLL_Pure`-based).
- `smart_cover_object()` — smart cover client class.

## CZoneCampfire (via `obj:get_campfire()`)

- `CZoneCampfire()` — factory constructor.
- `turn_on()` — light the campfire; only does anything on R2/R3/R4 renderers.
- `turn_off()` — extinguish it.
- `is_on() → bool` — campfire is lit.

## hanging_lamp (CHangingLamp, via `obj:get_hanging_lamp()`)

- `hanging_lamp()` — factory constructor.
- `turn_on()` — switch light and glow on; no-op if the lamp is broken (dead).
- `turn_off()` — switch the lamp off.
- `is_on() → bool` — lamp is switched on.
- `set_color_animator(name, flicker, flicker_chance, flicker_delay, framerate)` — set a color animation (`lanims` name); framerate 0 keeps the animation's own.
- `reset_color_animator()` — restore the default color animation, framerate and color.
- `is_flickering() → bool` — flicker mode is enabled.

## CProjector (searchlight, via `obj:get_projector()`)

- `CProjector()` — factory constructor.
- Enum `CProjector.eActive`, `eSwitch`, `eDesiredPos`, `eDesiredDir`, `eDesiredAng` — action/param ids.
- `Action(id, flags, section)` — `eActive`: flags 1 enables bone (aim) control, else disables; `eSwitch`: lights matching `section` on (1) / off; `""` matches all.
- `SetParam(id, vector, section)` — aim the controls matching `section` (`""` = all) at a point (`eDesiredPos`), direction (`eDesiredDir`) or angles (`eDesiredAng`).

## CPhysicObject (via `obj:get_physics_object()`)

- `CPhysicObject()` — factory constructor.
- `run_anim_forward()` / `run_anim_back()` — play the object's animation forward / backward, stopping at the end; logs and no-ops without an animation.
- `stop_anim()` — stop the animation.
- `anim_time_get() → number` / `anim_time_set(t)` — current animation time in seconds; set ignores values outside 0..length.
- `play_bones_sound()` / `stop_bones_sound()` — play / stop the model's bone-animation sounds; logs if none are loaded.
- `set_door_ignore_dynamics()` / `unset_door_ignore_dynamics()` — make a door's shell ignore / respect contacts with dynamic objects; asserts the shell exists.

## explosive (CExplosive, via `obj:cast_Explosive()`; also a base of `CCar`)

- `explode()` — detonate the object now.
- `Initiator() → number` — id of whoever set off the explosion (falls back to the object's own id).
- `SetInitiator(id)` — set the id credited with the explosion.
- `LoadExplosiveSection(section)` / `LoadExplosiveSection(ini_file, section)` — reload explosion parameters from `system.ltx` or a given ini.

## Deeper

- Factory binding: `unpacked/scripts/class_registrator.script` (`cs_register(object_factory, ...)`), engine side `src/xrServerEntities/object_factory_script.cpp`.
- Campfire: `src/xrGame/ZoneCampfire.cpp` (`CZoneCampfire::turn_on_script`).
- Lamp: `src/xrGame/HangingLamp.cpp` (`CHangingLamp::script_register`, `SetLanim`, `TurnOn`).
- Projector: `src/xrGame/searchlight.cpp` (`CProjector::Action`, `CProjector::SetParam`, `SProjectorControl`).
- Physic object: `src/xrGame/PhysicObject.cpp` (`run_anim_forward`, `set_door_ignore_dynamics`).
- Explosive: `src/xrGame/Explosive.cpp` (`CExplosive::Explode`, `Initiator`, `LoadExplosiveSection`).
- Getters: `src/xrGame/script_game_object4.cpp` (`get_campfire`, `get_physics_object`), `script_game_object2.cpp` (`get_projector`), `script_game_object.cpp` (`get_hanging_lamp`).

## Maintenance

- Re-scan the registration files in `sources:`; the zone/restrictor files rarely change beyond constructors.
- Check `#ifdef PROJECTOR_NEW` / `STATIONARYMGUN_NEW` (gates `CProjector` and the extra `explosive` methods) in `build_config_defines.h`.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see `lua-api/_overview.md`).
