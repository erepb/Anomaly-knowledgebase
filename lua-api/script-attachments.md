---
domain: lua-api/script-attachments
tags: [lua, luabind, lua-api, attach, animation, physics, renderer]
sources: [src/xrGame/script_attachment_script.cpp, src/xrGame/script_attachment_manager.h, src/xrGame/script_attachment_manager.cpp, src/xrGame/script_light_script.cpp, src/xrGame/script_light_inline.h, src/xrGame/script_game_object_script3.cpp, src/xrGame/level_script.cpp, src/xrPhysics/ActorCameraCollision.cpp]
related: [lua-api/_overview.md, lua-api/render-fx.md, lua-api/physics.md, lua-api/game-object-core.md, lua-api/level.md, features/script-attachments.md, features/shader-bus.md, flows/animation-callbacks.md, flows/hud-ui-load.md]
updated: 2026-12-08
verified: code
---

# Lua API — script attachments (ScriptAttachment)

API catalog of `ScriptAttachment` (C++ `script_attachment`): a model a script hangs on a game object, on
another attachment, or in the level. What the feature is and how it updates/renders is explained in
`features/script-attachments.md`. Create one with `obj:add_attachment(name, model)` (on a game object),
`att:add_attachment(name, model)` (child of an attachment) or `level.add_attachment(name, model)`
(level-parented, world space, gets its own physics shell if the model has shapes). Look up with
`obj:get_attachment(name)` / `level.get_attachment(name)`; names are unique per parent and adding an
existing name replaces it. Rotations are in degrees (HPB order), positions in the parent bone's space;
the model path is relative to `meshes\` without `.ogf` and must be a skeletal model (asserted).

## Type

- Enum `script_attachment_type.Hud` (0, parented to a first-person HUD model), `.World` (1), `.CamAttached` (2, camera space).
- `set_type(type)` / `get_type() → number` — attachment type; invalid values become `World`.
- `set_custom_fov(deg)` / `get_custom_fov() → number` — own projection FOV for `CamAttached`.

## Hierarchy

- `set_parent(game_object | ScriptAttachment)` — re-parent (removes it from the old parent); nil is ignored.
- `set_parent_level()` — detach into level space (world-placed; creates its own physics shell).
- `get_parent() → table` — `{ object = game_object|nil, attachment = ScriptAttachment|nil, level = bool }`.
- `get_toplevel_parent() → game_object|nil` — the game object at the top of the chain.
- `add_attachment(name, model) → ScriptAttachment` — create a child attachment (replaces a same-named child).
- `get_attachment(name) → ScriptAttachment|nil` — child by name.
- `remove_attachment(name | ScriptAttachment)` — destroy a child (object form only if it is this one's child).
- `iterate_attachments(func)` — call `func(name, att)` per child; return true to stop.
- `set_name(name)` / `get_name() → string` — attachment name.

## Transform

- `set_position(vector | x, y, z)` / `get_position() → vector` — offset from the parent bone.
- `set_rotation(vector | x, y, z)` / `get_rotation() → vector` — rotation offset, HPB degrees.
- `set_origin(vector | x, y, z)` / `get_origin() → vector` — pivot point the rotation/scale is applied around.
- `set_scale(vector | number | x, y, z)` / `get_scale() → vector` — per-axis scale (re-enables a level shell).
- `get_scale_val() → number` — uniform scale, or the axis average if non-uniform (for older scripts).
- `set_parent_bone(id | name)` / `get_parent_bone() → number` — parent bone the attachment follows (name resolved on the parent's HUD model for `Hud` type).
- `get_transform() → matrix` — current world transform.
- `get_center() → vector` — centre of the visual's bounding sphere in model space (zero if invalid).
- `get_visbox() → fbox` — visual bounding box.
- `force_update_xform([recursive])` — recompute the transform now instead of on the next update.

## Model & animation

- `set_model(model[, keep_bone_callbacks])` / `get_model() → string` — swap the visual (no-op if unchanged).
- `play_motion(name[, mixin[, speed]]) → number` — play a cycle on all partitions; falls back to `idle`; returns length in ms, 0 if none.
- `play_motion(name, mixin, speed, func | func_name) → number` — same, calling the callback when the motion ends.
- `set_instance_multirender(bool)` / `get_instance_multirender() → bool` — let a model instance's visual render in several places.
- `model_instance(game_object[, hud])` — render another object's visual (or its HUD model with `hud` true) through this attachment; a non-object clears.

## Bones

- `bone_id(name) → number` / `bone_name(id) → string` — bone lookup on the attachment's model.
- `list_bones() → table` — `{ [bone_id] = bone_name }`.
- `bone_parent(id | name) → number` — parent bone id (65535 for the root or an invalid id).
- `bone_visible(id | name) → bool` — bone visibility.
- `set_bone_visible(id | name, visible, recursive)` — show/hide a bone (and children); rebuilds shapes.
- `bone_transform(id | name[, previous]) → matrix` — world bone transform (previous frame with `previous` true); bad id falls back to root.
- `bone_position(id | name) → vector` — world bone position.
- `bone_direction(id | name) → vector` — world bone orientation as HPB angles (radians).
- `bone_shape(id[, local]) → table` — `{ type = "box"|"sphere"|"cylinder", xform, obj }` or `{ error = "no bone"|"no shape" }`.
- `has_shapes() → bool` — model has any bone collision shape.

## Bone callbacks

- `bone_callback(bone, parent_bone[, overwrite])` — drive an attachment bone (id or name) from a bone of the parent object/attachment.
- `bone_callback(bone, func[, overwrite])` — drive it from `func(matrix, bone_name) → matrix` (input is the un-modified bone transform).
- `overwrite` true makes the callback replace the animated transform (`set_callback` overwrite flag); default false.
- `remove_bone_callback(id | name)` — remove a bone callback.

## Physics & collision

- `set_use_ph_shapes(bool)` / `get_use_ph_shapes() → bool` — add the model's shapes to the top-level parent's physics shell.
- `get_physics_shell() → physics_shell|nil` — the attachment's own shell (level-parented attachments with shapes).
- `ph_freeze(bool)` / `ph_frozen() → bool` — fix / release all elements of its own shell.
- `set_ph_contact_callback(func | func_name)` — own-shell contact hook `func(att, pos, vel, other_obj|nil, material_name, passable, normal) → bool` (return = collide); `""` clears.
- `set_collidable(bool)` / `get_collidable() → bool` — included in collision queries (ray picks).
- `set_obstacle(bool)` / `get_obstacle() → bool` — counts as an obstacle and is visible for AI.
- `set_visible(bool)` / `get_visible() → bool` — rendered or hidden.
- `set_cam_collide(bool)` / `get_cam_collide() → bool` — actor camera collides with it (default true).

## 3D UI on an attachment

- `set_ui(func_name)` / `get_ui() → string` — global function name returning a `CUIScriptWnd`-derived window drawn in 3D; `""` removes.
- `set_ui_bone(id | name)` / `get_ui_bone() → number` — bone the UI follows.
- `set_ui_position(vector | x, y, z)` / `get_ui_position() → vector` — UI offset.
- `set_ui_rotation(vector | x, y, z)` / `get_ui_rotation() → vector` — UI rotation (degrees).
- `set_ui_scale(vector | x, y, z)` / `get_ui_scale() → vector` — UI scale.
- `set_ui_origin(vector | x, y, z)` / `get_ui_origin() → vector` — UI pivot.

## Light

- `attach_light(attachment_script_light)` — attach a light (asserts non-nil); `detach_light() → light|nil`; `get_light() → light|nil`.
- `set_light_bone(id | name)` / `get_light_bone() → number` — bone the light follows.

## Shaders & userdata

- `get_shaders() → table` — `{ [surface_id] = { shader, texture } }` for current surfaces; `{ error = true }` without a visual.
- `get_default_shaders() → table` — same, for the model's original shaders.
- `set_shader(id, shader, texture)` — override a surface's shader/texture; id < 1 applies to all surfaces.
- `reset_shader(id)` — restore a surface's original shader/texture.
- `userdata` (rw, any) — arbitrary Lua value stored on the attachment.
- Per-attachment shader-bus values: `shader_bus.set_attachment` (see `lua-api/render-fx.md`).

## attachment_script_light — light for attachments

Subclass of `script_light` (all its properties apply: `color`, `range`, `type`, `shadow`, `volumetric`, …);
position and direction are an offset from the attachment bone set with `set_light_bone`.

- `attachment_script_light()` — create.
- `set_position(vector | x, y, z)` / `get_position() → vector` — offset from the light bone.
- `set_direction(vector | x, y, z)` — offset rotation as HPB angles (radians); `set_direction(dir, right)` ignores `right`.
- `get_direction() → vector` — offset rotation as HPB angles.

## Deeper

- `src/xrGame/script_attachment_script.cpp` (`script_attachment::script_register`).
- `src/xrGame/script_attachment_manager.cpp` (`SetParent`, `PlayMotion`, `SetBoneCallback`, `UpdateBoneCallbacks`, `ObjectContactCallback`, `SetScriptUI`, `GetShaders`).
- `src/xrGame/script_light_inline.h` (`AttachmentScriptLight`).
- Creation entry points: `src/xrGame/script_game_object_script3.cpp` (`add_attachment`), `src/xrGame/level_script.cpp` (`AddAttachment`, `GetAttachment`, `IterateAttachments`).

## Maintenance

- Re-scan the `.def(` list of `script_attachment_script.cpp` and the `attachment_script_light` block in `script_light_script.cpp`.
- If `features/script-attachments.md` changes the model (types, hierarchy), re-check the intro here.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see `lua-api/_overview.md`).
