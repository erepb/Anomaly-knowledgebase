---
domain: lua-api/render-fx
tags: [lua, luabind, lua-api, renderer, particles, postprocess, wallmark, shaders]
sources: [src/xrGame/script_light_script.cpp, src/xrGame/script_light_inline.h, src/xrGame/script_particles_script.cpp, src/xrGame/script_particles.cpp, src/xrGame/script_particles.h, src/xrGame/particle_params_script.cpp, src/xrGame/particle_params.h, src/xrGame/script_wallmarks_script.cpp, src/xrGame/script_wallmarks_manager.cpp, src/xrGame/script_lanim.cpp, src/xrGame/script_effector_script.cpp, src/xrGame/script_effector.cpp, src/xrGame/script_effector_wrapper.cpp, src/xrGame/script_render_device_script.cpp, src/xrGame/shader_bus_script.cpp, src/xrEngine/CameraManager.h, src/xrEngine/LightAnimLibrary.cpp, src/xrGame/Level.cpp, docs/shader_bus.md]
related: [lua-api/_overview.md, lua-api/script-attachments.md, lua-api/sound.md, lua-api/level.md, lua-api/globals.md, features/shader-bus.md, flows/camera-pp-effectors.md, flows/wallmarks-particles.md, flows/renderer-particles.md, flows/renderer-lighting.md, flows/renderer-wallmark-engine.md, flows/renderer-post-process.md]
updated: 2026-12-08
verified: code
---

# Lua API — render effects: lights, glows, particles, wallmarks, post-process, device, shader bus

Classes a script creates itself to put visual effects into the world: dynamic lights and glows
(`script_light()`, `script_glow()`), particle systems (`particles_object(name)`), decals
(`wallmarks_manager():place(...)`), colour animations (`color_animator(name)`), scripted post-process
effectors (a Lua subclass of `effector`), plus the render device (`device()`) and the `shader_bus`
namespace. Lights, glows and particles live as long as the Lua object does — keep a reference (e.g. in a
table) or they are collected and vanish. Camera `.anm` effectors and `.ppe` post-process files are started
with `level.add_cam_effector` / `level.add_pp_effector` (`lua-api/level.md`), not with these classes.

## script_light — dynamic light

Created with `script_light()`: a point light, range 10, white, no shadow, enabled. Registered in a global
list; its colour animation (`lanim`) is advanced each frame by `CLevel` (`Level.cpp`).

- `set_position(vector | x, y, z)` / `get_position() → vector` — world position.
- `set_direction(vector | x, y, z)` / `set_direction(dir, right)` — orientation (default right axis is +X).
- `get_direction() → vector` / `get_right() → vector` — current direction / right axis.
- `set_cone(angle)` / `get_cone() → number` — spot cone angle.
- `update()` — no-op kept for old scripts.
- `color` (rw, fcolor) — light colour; setting it clears `lanim`.
- `enabled` (rw, bool) — light on/off.
- `type` (rw, number) — 0 direct, 1 point, 2 spot, 3 omni-part, 4 reflected (`IRender_Light::LT`).
- `range` (rw, number) — radius in metres.
- `shadow` (rw, bool) — casts shadows.
- `texture` (rw, string) — projector texture.
- `lanim` (rw, string) — colour-animation name from `lanims`; nil when none.
- `lanim_brightness` (rw, number) — multiplier applied to the `lanim` colour.
- `volumetric` (rw, bool) — volumetric light; enabling it also enables `shadow`.
- `volumetric_quality` / `volumetric_distance` / `volumetric_intensity` (rw, number) — volumetric parameters (default 0.5 each).
- `hud_mode` (rw, bool) — light is rendered in HUD space.
- `ortho` (rw, bool) — orthographic projection for the light.
- `player_light` (rw, bool) — treat as the player's light; R4 SSS volumetrics scale its volumetric intensity down (×0.2).

## script_glow — billboard glow

Created with `script_glow()`: range 10, white, enabled.

- `set_position(vector | x, y, z)` — world position.
- `set_direction(vector | x, y, z)` — glow direction.
- `enabled` (rw, bool) — glow on/off.
- `texture` (rw, string) — glow texture.
- `range` (rw, number) — glow radius.
- `color` (rw, fcolor) — glow colour; setting it clears `lanim`.
- `lanim` (rw, string) / `lanim_brightness` (rw, number) — colour animation and its multiplier.

## particles_object — particle system

- `particles_object(name)` — create from a particle effect name (e.g. `"anomaly2\\teleport_out_00"`).
- `play([hud_mode])` — start at the current transform.
- `play_at_pos(vector[, hud_mode])` — move to a position and start.
- `stop()` — stop immediately; `stop_deffered()` — stop emitting and let live particles finish.
- `playing() → bool` / `looped() → bool` — playing state / effect is looped.
- `move_to(pos, vel)` — move to a position with a velocity (for emitters that inherit velocity).
- `set_position(vector)` — set the position (teleport, no velocity).
- `set_direction(vector)` — point the effect's Z axis along a direction.
- `set_orientation(yaw, pitch, roll)` — set orientation from HPB angles (radians), keeping position.
- `set_hud_mode(bool)` — render in HUD space.
- `last_position() → vector` — position of the last applied transform.
- `load_path(anm_name)` — load an object-animation path (`.anm`) for the effect to follow.
- `start_path(looped)` / `stop_path()` / `pause_path(bool)` — run, stop, pause the loaded path.

## particle_params — offsets for the `particle` action

- `particle_params([pos_offset[, angles_offset[, velocity]]])` — position / angle offsets and velocity (vectors, default zero) passed to `particle(...)` entity actions.

## ScriptWallmarksManager — decals (`wallmarks_manager()`)

`wallmarks_manager()` returns the persistent manager; a section must exist in system ini and have a
`wallmarks` list of textures (asserts otherwise).

- `ScriptWallmarksManager()` — constructor (use `wallmarks_manager()` instead).
- `place(dir, start_pos, trace_dist, size, section, ignore_obj, ttl[, random_rotation | rotation])` — ray-cast from `start_pos` along `dir`; on static geometry (not on objects, not on materials suppressing wallmarks) places a decal. Third form passes an explicit rotation; default is a random −20..20.
- `place_skeleton(obj, section, start, dir, size, ttl)` — place a decal on an object's skinned model; logs and no-ops on nil.

## color_animator — colour animation reader

- `color_animator(name)` — load a colour animation from `lanims`; asserts if not found.
- `load(name)` — switch to another animation (asserts if not found).
- `calculate(t) → fcolor` — colour at time `t` seconds (loops over the animation length).
- `length() → number` — animation length in ms.

## Post-process effectors (effector, effector_params, color, duality, noise)

Subclass `effector` in Lua (`class "my_pp" (effector)`, `super(type_id, life_time)`), override
`process(pp)` to edit `pp` and return true to keep running, then `start()`. Actor only — it uses the actor's
camera manager.

- `effector(type_id, life_time)` — constructor; `type_id` identifies the effector (used by `finish`), `life_time` in seconds.
- `start()` — add to the actor's post-process effectors (C++ takes ownership of the object).
- `finish()` — remove the actor's post-process effector with this `type_id`.
- `process(pp) → bool` — per-frame hook; base version counts down `life_time` and returns true; call it from the override.
- `effector_params()` — a post-process state (`SPPInfo`); fields below.
- `blur` / `gray` (rw, number) — blur and desaturation amounts.
- `dual` (rw, duality) — double-vision offset; `noise` (rw, noise) — film noise.
- `color_base` / `color_gray` / `color_add` (rw, color) — base colour, grayscale tint, additive colour.
- `assign(other)` — copy all values from another `effector_params`.
- `duality([h, v])` — `h`, `v` (rw, number) offsets; `set(h, v)`.
- `color([r, g, b])` — `r`, `g`, `b` (rw, number); `set(r, g, b)`.
- `noise([intensity, grain, fps])` — `intensity`, `grain`, `fps` (rw, number); `set(intensity, grain, fps)`.

## render_device (`device()`)

- `width` / `height` (ro, number) — back-buffer size in pixels.
- `time_delta` (ro, number) — last frame time in ms; `f_time_delta` (ro, number) — in seconds.
- `cam_pos` / `cam_dir` / `cam_top` / `cam_right` (ro, vector) — current camera basis.
- `fov` (ro, number) — camera field of view in degrees; `aspect_ratio` (ro, number).
- `frame` (ro, number) — frame counter; `precache_frame` (ro, number) — precache frames left after a load (0 when done).
- `time_global() → number` — game-device time in ms (stops while paused).
- `time_continual() → number` — real elapsed time in ms minus time the app was inactive (not stopped by game pause).
- `set_cam_attached_fov(deg)` / `get_cam_attached_fov() → number` — FOV for camera-attached script attachments; clamped 5..170, ≤0 resets to 83.
- `is_paused() → bool` — device is paused.
- `pause(bool)` — pause / unpause the game timer (sound keeps playing).
- `pause_ex(bool)` — pause / unpause timer and sound, and hide the "paused" caption.

## shader_bus — named shader constants (namespace)

Named float4 lanes from Lua to shaders (`bus_<id>` constants). A token from `register*` is needed to write;
values reach shaders on the next frame. Full rules (ownership is fatal on conflict, limits, lane kinds):
`docs/shader_bus.md` and `features/shader-bus.md`.

- `shader_bus.register(id, owner, description) → token|nil` — own a lane; fatal if another owner holds it; nil on bad input or full bus.
- `shader_bus.try_register(id, owner, description) → token|nil` — like `register`, but nil instead of fatal when owned elsewhere.
- `shader_bus.register_shared(id, owner, description) → token|nil` — join a shared lane (many writers, largest value wins).
- `shader_bus.set(token, x, y, z, w) → bool` — write the lane value; non-finite values are refused.
- `shader_bus.set_array(token, first, rows) → bool` — write rows `{x, y, z, w}` from 0-based row `first` (DX10/11 array lanes).
- `shader_bus.set_uint(token, a, b, c, d) → bool` — write four unsigned integers; the lane becomes a uint lane.
- `shader_bus.set_array_uint(token, first, rows) → bool` — `set_array` with unsigned rows.
- `shader_bus.set_object(token, obj, x, y, z, w) → bool` / `clear_object(token, obj) → bool` — per-object value on an `obj_*` lane.
- `shader_bus.set_attachment(token, att, x, y, z, w) → bool` / `clear_attachment(token, att) → bool` — the same for a script attachment.
- `shader_bus.set_texture(token, name) → bool` — texture shown through `$user$bus_<id>`; `""` clears.
- `shader_bus.get(id) → ok, x, y, z, w` — bound value (one frame behind `set`).
- `shader_bus.get_uint(id) → ok, a, b, c, d` — bound value as unsigned integers.
- `shader_bus.get_row(id, i) → ok, x, y, z, w` — bound row `i` (0-based).
- `shader_bus.get_object(id, obj)` / `get_attachment(id, att) → ok, x, y, z, w` — value draws of that object/attachment read.
- `shader_bus.get_pending(id) → ok, x, y, z, w` — written but not yet bound value.
- `shader_bus.get_texture(id) → string|nil` — texture bound to the lane.
- `shader_bus.writers(id[, obj | att]) → table` — rows `{owner, x, y, z, w}` per writer of a shared lane.
- `shader_bus.has(id) → bool` — lane registered by a script or declared by a shader.
- `shader_bus.describe(id)` / `owner_of(id) → string|nil` — description / owner of a registered lane.
- `shader_bus.stats(id) → ok, changes, last_change_frame, bound_frame, writes` — lane statistics.
- `shader_bus.list([include_declared]) → table` — rows per lane (`id`, `owner`, `state`, `kind`, `rows`, …) plus the legacy `shader_param_*` lanes.
- `shader_bus.version() → number` — bus API version.

## Deeper

- Lights/glows: `src/xrGame/script_light_inline.h` (`ScriptLight`, `ScriptGlow`, `AttachmentScriptLight`); per-frame update in `src/xrGame/Level.cpp` (loop over `ScriptLights`).
- Particles: `src/xrGame/script_particles.cpp` (`CScriptParticles`, `CScriptParticlesCustom::LoadPath`).
- Wallmarks: `src/xrGame/script_wallmarks_manager.cpp` (`ScriptWallmarksManager::PlaceWallmark`).
- Effectors: `src/xrGame/script_effector.cpp` (`CScriptEffector::Add`), `script_effector_wrapper.cpp`; `SPPInfo` in `src/xrEngine/CameraManager.h`.
- Device: `src/xrGame/script_render_device_script.cpp` (also the global `app_ready`); `device()` / `wallmarks_manager()` are globals (`lua-api/globals.md`).
- Shader bus: `src/xrGame/shader_bus_script.cpp`, engine `src/xrEngine/shader_bus.cpp`.

## Maintenance

- Re-scan the `.def(` / `.property(` lists of the registration files in `sources:`.
- Shader bus: if `shader_bus.version()` changes, re-check this section against `docs/shader_bus.md`.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see `lua-api/_overview.md`).
