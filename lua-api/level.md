---
domain: lua-api/level
tags: [lua, luabind, lua-api, camera, effector, map, relations, debug]
sources: [src/xrGame/level_script.cpp, src/xrGame/raypick.h, src/xrGame/raypick.cpp, src/xrGame/LevelDebugScript.h, src/build_config_defines.h, src/xrGame/map_manager.cpp, src/xrEngine/Environment.h]
related: [lua-api/_overview.md, lua-api/game-hud.md, lua-api/globals.md, lua-api/math-types.md, lua-api/script-attachments.md, lua-api/physics.md, lua-api/alife.md, lua-api/render-fx.md, flows/level-runtime.md, flows/camera-pp-effectors.md, flows/pda-map-news.md, flows/renderer-environment.md, flows/faction-relations-lua.md, features/script-attachments.md]
updated: 2026-12-08
verified: code
---

# Lua API — level, weather, debug_render, relations, ray picks

The `level` namespace is the script view of the loaded level (client side): online objects, game time and
weather, actor camera/post-process effectors, PDA map spots, AI level-vertex queries, input, ray picks and
script attachments. The same file registers `weather`, `debug_render`, `relation_registry`, `actor_stats`,
the `ray_pick`/`rq_result` classes and small enums. Everything here needs a loaded level
(`level.present()`); effector, statistics and camera calls dereference the actor without checks, so call
them only once the actor exists. Online objects only: `level.object_by_id(id)` returns nil for offline
objects (use `alife():object(id)` for those).

## Level & objects

- `level.present() → bool` — true when a level is loaded.
- `level.name() → string` — current level name (e.g. `l01_escape`).
- `level.object_by_id(id) → game_object|nil` — online object by id; nil arg logs a warning with a stack and returns nil.
- `level.get_view_entity() → game_object|nil` / `level.set_view_entity(obj)` — object the camera is attached to (normally the actor).
- `level.iterate_nearest(pos, radius, fn)` — calls `fn(obj)` for online objects within radius, nearest first; return true from `fn` to stop.
- `level.nearest_object(pos, radius[, clsid]) → game_object|nil, distance` — nearest online object, optionally only of one `clsid`; nil if none.
- `level.spawn_item(section, pos, level_vertex_id, parent_id, return_item)` — client-side spawn request (works for bolts, phantoms, ammo); returns nothing.
- `level.spawn_phantom(pos)` — spawns an `m_phantom` at pos.
- `level.get_bounding_volume() → fbox` — level bounding box.
- `level.client_spawn_manager() → client_spawn_manager` — per-level spawn callbacks registry (lua-api/alife.md).
- `level.physics_world() → physics_world` — physics world wrapper (lua-api/physics.md).
- `level.game_id() → number` — current game type id (single player in Anomaly).
- `level.send(packet, reliable, sequential, high_priority, send_immediately)` — sends a `net_packet` to the level server.
- `level.prefetch_sound(name)` — preloads a sound.
- `level.patrol_path_exists(name) → bool` — whether a patrol path with that name exists.
- `level.debug_object(name)`, `level.debug_actor()`, `level.check_object(obj)` — DEBUG builds only; nil in release exes.

## Game time & difficulty

- `level.get_time_days() → number` / `get_time_hours()` / `get_time_minutes()` — day of month, hour, minute of the current game time.
- `level.change_game_time(days, hours, minutes)` — advances game and environment time; no-op without ALife.
- `level.get_time_factor() → number` / `level.set_time_factor(f)` — game-time speed multiplier (server only; ignored while the weather editor is active).
- `level.get_start_time() → CTime` — game time when the game started (game.CTime, lua-api/game-hud.md).
- `level.get_game_difficulty() → number` / `level.set_game_difficulty(game_difficulty.x)` — single-player difficulty; set notifies the game.

## Weather & environment (level.*)

- `level.get_weather() → string` — current weather cycle name.
- `level.set_weather(name, forced)` — switches weather cycle; `forced` skips the blend.
- `level.set_weather_smooth(name)` — switches weather and reselects the next descriptor so it blends from the current state.
- `level.get_weather_weight() → number` / `level.set_weather_weight(w)` — current blend factor between the two weather descriptors (0..1).
- `level.set_weather_fx(name) → bool` — starts a weather effect (surge, psi storm); false on failure.
- `level.start_weather_fx_from_time(name, time) → bool` — starts a weather effect at a given offset in its timeline.
- `level.is_wfx_playing() → bool`, `level.get_wfx_time() → number`, `level.stop_weather_fx()` — weather effect state, elapsed time, stop.
- `level.rain_factor() → number` — current rain density (0..1).
- `level.rain_wetness() → number` / `level.set_rain_wetness(v)` — accumulated wetness factor, clamped 0..1.
- `level.rain_hemi() → number` — how exposed the view point is to the sky (rain hemi; falls back to the view entity's hemi light).
- `level.get_rain_volume() → number` — current rain sound volume (0 when no rain effect).
- `level.get_sun_pos() → vector`, `level.get_sun_color() → fcolor`, `level.get_sun_intensity() → number`, `level.is_sun_visible() → bool` — renderer sun state.
- `level.environment() → CEnvironment` — the environment manager; `:current()` gives the blended descriptor.

## Weather values (weather namespace)

All read/write the blended current descriptor; values revert as the weather cycle advances unless paused.

- `weather.get_value_numric(name) → number` / `weather.set_value_numric(name, v)` — numeric params: `sky_rotation`, `far_plane`, `fog_density`, `fog_distance`, `rain_density`, `thunderbolt_period`, `thunderbolt_duration`, `wind_velocity`, `wind_direction` (set in degrees), `sun_shafts_intensity`, `water_intensity`, `tree_amplitude_intensity`, `volumetric_intensity_factor`, `volumetric_distance_factor`, `bloom_threshold` (clamped 1..10), `bloom_exposure`, `bloom_sky_intensity`; unknown name returns 0.
- `weather.get_value_vector(name) → vector` / `weather.set_value_vector(name, x, y, z[, w])` — `sky_color`, `fog_color`, `rain_color`, `ambient_color`, `sun_color`, `clouds_color`, `hemisphere_color` (get also `sun_dir`).
- `weather.get_value_string(name) → string` / `weather.set_value_string(name, v)` — `clouds_texture`, `sky_texture`, `ambient` (set also `sun`, `thunderbolt_collection`).
- `weather.pause(bool)` / `weather.is_paused() → bool` — freeze the weather cycle.
- `weather.reload()` — reloads weather configs.
- `weather.boost_value(name, v)` / `weather.boost_reset()` — additive boosts for `ambient_color`, `hemisphere_color`, `fog_color`, `rain_color`, `sky_color`, `clouds_color`, `sun_color`.
- `weather.sun_time(hour, minute)` — sets the sun direction to the configured sun path at that time.

## CEnvironment / CEnvDescriptor

- `CEnvironment:current() → CEnvDescriptor` — currently blended weather descriptor.
- `fog_density` (ro, number), `far_plane` (ro, number) — CEnvDescriptor fields.

## Camera effectors

All act on the actor's camera manager (actor required).

- `level.add_cam_effector(anm_file, id, cyclic, cb_func[, fov, hud_affect, power, speed]) → number` — plays a `.anm` camera animation; returns its length (seconds); `cb_func` names a function called when it ends ("" for none; an unresolvable name is a fatal assert); non-zero fov makes it absolute-positioned.
- `level.remove_cam_effector(id)` — removes the camera effector with that id.
- `level.check_cam_effector(id) → bool` — true while it is running.
- `level.get_cam_effector_factor(id) → number` / `level.set_cam_effector_factor(id, f)` — effector power.
- `level.get_cam_effector_length(id) → number` — animation length, 0 if absent.
- `level.add_complex_effector(section, id)` / `level.remove_complex_effector(id)` — camera+pp effector defined in an ltx section.
- `level.remove_hud_motion_cam_effectors()` — removes camera effectors started by HUD motions.
- `level.set_cam_custom_position_direction(pos, hpb[, smoothing, hud_enabled, hud_affect])` — overrides the first-person camera with a fixed position and HPB direction (cutscenes); smoothing ≥ 1.
- `level.remove_cam_custom_position_direction()` — restores the normal camera.
- `level.get_active_cam() → number` / `level.set_active_cam(n)` — actor camera mode (0 first-eye, 1 look-at, 2 free-look, 3 fixed look-at); 255 if the view entity is not the actor.
- `level.is_demo_record() → bool` — true while `demo_record` free camera is active.

## Post-process effectors

- `level.add_pp_effector(ppe_file, id, cyclic)` — starts a `.ppe` post-process animation.
- `level.remove_pp_effector(id)` — stops it (fades out).
- `level.check_pp_effector(id) → bool` — true while running.
- `level.get_pp_effector_factor(id) → number` / `level.set_pp_effector_factor(id, f[, speed])` — current factor; with speed it eases toward `f`.
- `level.get_pp_effector_length(id) → number` — animation length, 0 if absent.

## HUD & input

- `level.hide_indicators()` — closes open dialogs, hides HUD and crosshair; also sets runtime god mode on the actor.
- `level.hide_indicators_safe()` — hides HUD and crosshair without closing dialogs; also sets runtime god mode.
- `level.show_indicators()` — shows HUD and crosshair; clears runtime god mode.
- `level.show_weapon(bool)` — shows/hides the first-person weapon.
- `level.add_dialog_to_render(wnd)` / `level.remove_dialog_to_render(wnd)` — draw a dialog every frame without making it an input receiver.
- `level.disable_input()` / `level.enable_input()` — blocks/unblocks all level input (keys released on disable).
- `level.is_input_captured() → bool` — true when input is disabled or a dialog holds input.
- `level.press_action(dik)` / `level.release_action(dik)` / `level.hold_action(dik)` — inject a key press/release/hold (DIK code; swapped mouse buttons honored).
- `level.actor_moving_state() → number` — actor movement state bitmask (`mstate_real`).
- `level.get_env_rads() → number` — value of the HUD radiation sensor.
- `level.get_texture_size(name) → vector2` — texture resolution in pixels; (0,0) for empty name.
- `level.take_screenshot(path, size, DxEncoding.x)` — writes a `.dds` under `$game_textures$`; no-op with HDR10 output. Bound with an int-vector2 type Lua cannot build, so the call may fail to match.

## Map spots (PDA / minimap)

- `level.map_add_object_spot(id, spot_type, hint)` — adds a spot for an object id; not saved; does not check for duplicates.
- `level.map_add_object_spot_ser(id, spot_type, hint)` — same, saved with the game.
- `level.map_has_object_spot(id, spot_type) → number` — 1 if present, else 0 (both truthy in Lua; compare with `~= 0`).
- `level.map_change_spot_hint(id, spot_type, hint)` — changes the hint text; no-op if absent.
- `level.map_remove_object_spot(id, spot_type)` — removes one spot.
- `level.map_remove_all_object_spots(id)` — removes every spot of an object.
- `level.map_get_object_spots_by_id(id) → table` — array of `{spot_type, text}`.
- `level.map_get_all_object_spots() → table` — array of `{id, spot_type, current_spot_type, hint, level_name, x, y, z}`.
- `level.map_get_object_spot_static(id, spot_type) → CUIStatic|nil` / `level.map_get_object_minimap_spot_static(id, spot_type)` — the spot's UI static on the PDA map / minimap.
- `level.map_get_spot_declaration(spot_type) → table` — `{texture, width, height}` of the spot's minimap icon; empty if unknown.
- `level.map_pan_to(level_name, x, z, zoom_in)` / `level.map_pan_to_level(level_name, zoom_in)` — pans the PDA map; no-op if the PDA map is not created.

## AI level graph & covers

- `level.vertex_id(pos) → number` — level vertex at pos; 4294967295 (u32 -1) if none.
- `level.vertex_position(lvid) → vector` — vertex position; zero vector for invalid id.
- `level.vertex_link(lvid, index) → number` — neighbour vertex in direction `index` (0..3); -1 (u32) for invalid id.
- `level.vertex_in_direction(lvid, dir, max_dist) → number` — farthest reachable vertex along dir; start vertex if none.
- `level.get_nearby_vertices(pos, radius) → table` — set `{[lvid] = true}` of vertices in radius.
- `level.get_nearby_covers(pos, radius) → table` — set `{[cover_lvid] = true}` of cover points in radius.
- `level.high_cover_in_direction(lvid, dir) → number` / `level.low_cover_in_direction(lvid, dir)` — standing/crouch cover value toward dir; 0 for invalid id.

## Ray picks & crosshair target

`ETraceTarget` selects whose pick to read: `Actor`, `Camera` (crosshair, the default), `Weapon`, `Device`
(item in the second HUD slot). Results come from the per-frame pick, no new trace.

- `level.get_target_obj([ETraceTarget]) → game_object|nil` — object under the pick.
- `level.get_target_dist([ETraceTarget]) → number` — pick distance, 0 if nothing.
- `level.get_target_element([ETraceTarget]) → number` — hit bone/element index.
- `level.get_target_pos([ETraceTarget]) → vector` — world position of the hit; zero vector if unavailable.
- `level.get_target_result([ETraceTarget]) → rq_result` — full result with material info.
- `level.ray_pick(start, dir, range, rq_target.x, rq_result, ignore_obj) → bool` — one-shot trace; fills the passed `rq_result`.
- `level.pick_material(start, dir, dist, ignore_obj) → string` — material name of static geometry hit; `"$null"` on miss or object hit.

### ray_pick class

Create with `ray_pick()` or `ray_pick(pos, dir, range, rq_target.x, ignore_obj)`.

- `set_position(v)`, `set_direction(v)`, `set_range(r)`, `set_flags(rq_target.x)` — query setup.
- `set_ignore_object(obj)` — adds an object to the ignore list (accumulates).
- `query() → bool` — runs the trace; true on hit.
- `get_result() → rq_result`, `get_object() → game_object|nil`, `get_distance() → number`, `get_element() → number` — last result.
- `get_multiply_add() → vector` — hit point (start + dir·distance).
- `get_normal() → vector` — static triangle normal; zero vector if an object was hit.

### rq_result fields

All read-only. `rq_result()` constructs an empty one for `level.ray_pick`. Material fields describe the
static triangle at `element`; they are meaningful only when `object` is nil.

- `object` (ro, game_object|nil) — object hit.
- `range` (ro, number) — hit distance.
- `element` (ro, number) — bone (object hit) or static triangle index.
- `material_name` (ro, string), `material_flags` (ro, number) — game material name and flags.
- `material_phfriction`, `material_phdamping`, `material_phspring`, `material_phbounce_start_velocity`, `material_phbouncing` (ro, number) — physics params.
- `material_flotation_factor`, `material_shoot_factor`, `material_shoot_factor_mp`, `material_bounce_damage_factor`, `material_injurious_speed`, `material_vis_transparency_factor`, `material_snd_occlusion_factor`, `material_density_factor` (ro, number) — pass-through, visibility, sound, damage params.

### rq_target

Constants `rq_target.rqtNone`, `rqtObject`, `rqtStatic`, `rqtShape`, `rqtObstacle`, `rqtBoth` (objects +
static), `rqtDyn`.

## Bullets

- `level.add_bullet(pos, dir, speed, power, impulse, sender_id, hit_type, max_dist, ammo_section, air_resistance)` — fires an engine bullet.
- `level.add_bullet(t)` — same from a table with those keys (`pos, dir, speed, power, impulse, sender, hit_type, max_dist, ammo_sect, air_resistance`, optional `senderweapon`).

## Delayed calls

Condition/action pairs polled by the level's physics commander every update.

- `level.add_call(cond_fn, action_fn)` / `level.add_call(obj, cond_fn, action_fn)` / `level.add_call(obj, "cond_method", "action_method")` — runs `action` when `cond` returns true.
- `level.remove_call(...)` — same three shapes; removes the matching pair.
- `level.remove_calls_for_object(obj)` — removes all calls bound to a Lua object.

## Sound & volume

- `level.iterate_sounds(prefix, max_count, fn)` / `level.iterate_sounds(prefix, max_count, obj, fn)` — calls fn for each existing `prefix`, `prefix0..N` `.ogg` (comma-separated prefixes allowed).
- `level.get_snd_volume() → number` / `level.set_snd_volume(v)` — master effects volume 0..1.
- `level.get_music_volume() → number` / `level.set_music_volume(v)` — music volume 0..1.

## Script attachments

- `level.add_attachment(name, model) → script_attachment` — creates a level-parented attachment (lua-api/script-attachments.md).
- `level.get_attachment(name) → script_attachment|nil` — by name.
- `level.remove_attachment(name|attachment)` — removes one.
- `level.iterate_attachments(fn)` — calls fn for each level attachment; return true to stop.

## debug_render

Draws wireframe shapes in the world for debugging. Persistent objects are keyed by number or string id;
`draw_*` calls are drawn for one frame only.

- `debug_render.add_object(id, DBG_ScriptObject.type) → DBG_ScriptObject` — creates (replacing any same id) a `line`, `sphere`, `box` or `cylinder`.
- `debug_render.get_object(id) → DBG_ScriptObject|nil` / `debug_render.remove_object(id)` — lookup / delete.
- `debug_render.draw_line(a, b, fcolor, hud)` — one-frame line.
- `debug_render.draw_box(matrix, half_size, fcolor, hud)` — one-frame box.
- `debug_render.draw_sphere(matrix, fcolor, hud)` — one-frame sphere (matrix scale = radius).
- `debug_render.draw_cylinder(matrix, length, radius, fcolor, hud)` — one-frame cylinder.
- `debug_render.get_flags() → number` / `debug_render.set_flags(n)` — a flags word stored on the level for scripts.

DBG classes (constants `DBG_ScriptObject.line`, `.sphere`, `.box`, `.cylinder`):

- `cast_dbg_sphere()`, `cast_dbg_box()`, `cast_dbg_cylinder()`, `cast_dbg_line()` — downcast; nil on wrong type.
- `color` (rw, fcolor), `hud` (rw, bool — draw in HUD space), `visible` (rw, bool) — all shapes.
- `DBG_ScriptSphere.matrix` (rw, matrix) — transform.
- `DBG_ScriptBox.matrix` (rw, matrix), `DBG_ScriptBox.size` (rw, vector) — transform and half size.
- `DBG_ScriptCylinder.matrix` (rw, matrix), `.length` (rw, number), `.radius` (rw, number).
- `DBG_ScriptLine.point_a` (rw, vector), `.point_b` (rw, vector).

## relation_registry

Goodwill values are integers; communities are faction names (`stalker`, `bandit`, ...).

- `relation_registry.community_goodwill(community, obj_id) → number` — community's goodwill toward an object.
- `relation_registry.set_community_goodwill(community, obj_id, v)` / `relation_registry.change_community_goodwill(community, obj_id, delta)`.
- `relation_registry.community_relation(from, to) → number` / `relation_registry.set_community_relation(from, to, v)` — faction-to-faction relation.
- `relation_registry.get_general_goodwill_between(from_id, to_id) → number` — personal + community-to-object + faction relation; 0 with an error if either is not a trader-type server object.

## actor_stats

Actor statistics (PDA ranking). Actor required.

- `actor_stats.add_points(section, detail_key, count, points)` — adds counted points.
- `actor_stats.add_points_str(section, detail_key, text)` — adds a text entry.
- `actor_stats.get_points(section) → number` — total points of a section.

## DxEncoding

Screenshot encodings for `level.take_screenshot`: `DxEncoding.A8R8G8B8`, `DXT1`, `DXT5`, `BC7`.

## Deeper

- `src/xrGame/level_script.cpp:CLevel::script_register` — all registrations above (`level`, `weather`, `debug_render`, `relation_registry`, `actor_stats`, `ray_pick`, `rq_result`, enums).
- `src/xrGame/raypick.h` (`CRayPick`, `script_rq_result`), `src/xrGame/LevelDebugScript.h` (`DBG_Script*`).
- `src/xrGame/level_script.cpp` (`add_cam_effector`, `set_cam_position_direction`, `ui2world`, weather getters/setters).
- `src/xrGame/map_manager.cpp` (`CMapManager::AddMapLocation`) — map spot backing store.

## Maintenance

- Re-scan `src/xrGame/level_script.cpp:CLevel::script_register`; the `#ifdef NAMESPACE_LEVEL_EXPORTS` block (defined in `src/build_config_defines.h`) and `#ifdef DEBUG` entries decide what exists.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff (see lua-api/_overview.md); `level`/`weather`/`debug_render` groups map to this file.
