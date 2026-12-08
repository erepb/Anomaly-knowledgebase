---
domain: lua-api/physics
tags: [lua, luabind, lua-api, physics, collision]
sources: [src/xrGame/physics_shell_scripted.cpp, src/xrGame/physics_shell_scripted.h, src/xrGame/physics_element_scripted.cpp, src/xrGame/physics_element_scripted.h, src/xrGame/physics_joint_scripted.cpp, src/xrGame/physics_joint_scripted.h, src/xrGame/physics_world_scripted.cpp, src/xrGame/physics_world_scripted.h, src/xrGame/PHSimpleCallsScript.cpp, src/xrGame/PHSimpleCalls.cpp, src/xrGame/PHSimpleCalls.h, src/xrPhysics/iphysics_scripted.h, src/xrGame/level_script.cpp, src/xrGame/script_game_object.cpp]
related: [lua-api/_overview.md, lua-api/world-objects.md, lua-api/script-attachments.md, lua-api/level.md, lua-api/game-object-core.md, flows/physics-objects-ragdoll.md, flows/physics-object-schemes.md, engine/physics-collision.md]
updated: 2026-12-08
verified: code
---

# Lua API — physics shells, elements, joints, physics world

Script wrappers over the ODE-based physics of `xrPhysics`. Get a shell with `obj:get_physics_shell()`
(nil if the object has no physics shell yet — e.g. a live NPC before it becomes a ragdoll — or is not a
physics holder), or from a script attachment (`att:get_physics_shell()`); elements and joints come from the
shell. The world is `level.physics_world()`. Wrappers are cached per engine object
(`get_script_wrapper`), so two calls return the same userdata. Vector "getters" that take a `vector`
argument fill it in place (`local v = vector(); shell:get_linear_vel(v)`). Forces and torques are in
world axes unless the name says "rel".

## physics_shell — forces & velocity

- `apply_force(x, y, z)` — apply a world-space force to the whole shell.
- `apply_torque(x, y, z)` — apply a world-space torque.
- `apply_rel_torque(x, y, z)` — apply a torque in body-local axes, distributed over elements by mass.
- `get_linear_vel(vector)` / `set_linear_vel(vector)` — read (fills the arg) / set linear velocity.
- `get_angular_vel(vector)` / `set_angular_vel(vector)` — read (fills the arg) / set angular velocity.
- `set_dynamic_limits(linear, angular)` — cap linear / angular velocity of every element.
- `set_force_exact_integration()` — force exact ODE integration for this shell's island (overrides the joint budget, capped in `CPHIsland::Step`).
- `get_mass() → number` — total mass.

## physics_shell — structure

- `get_element_by_bone_name(name)` / `get_element_by_bone_id(id) → physics_element|nil` — element for a bone; nil if the bone has none.
- `get_element_by_order(i) → physics_element` — element by storage index (asserts on a bad index).
- `get_elements_number() → number` — element count.
- `get_joint_by_bone_name(name)` / `get_joint_by_bone_id(id) → physics_joint|nil` — joint for a bone; nil if none.
- `get_joint_by_order(i) → physics_joint` — joint by storage index (asserts on a bad index).
- `get_joints_number() → number` — joint count.

## physics_shell — state, breaking, scale

- `freeze()` / `unfreeze()` — fix / release every element and toggle the frozen collision class bits.
- `block_breaking()` / `unblock_breaking()` / `is_breaking_blocked() → bool` — suspend breakable joints from breaking.
- `is_breakable() → bool` — the shell has breakable parts.
- `set_scale(vector | number)` — scale the shell (non-uniform or uniform) and re-enable it.
- `get_scale() → vector` — current shell scale.

## physics_element

- `apply_force(x, y, z)` / `apply_torque(x, y, z)` — world-space force / torque on this element.
- `get_linear_vel(vector)` / `get_angular_vel(vector)` — fill the arg with the element's velocity.
- `get_mass()` / `get_density()` / `get_volume() → number` — physical properties.
- `fix()` / `release_fixed()` / `is_fixed() → bool` — pin the element in place / release / query.
- `is_breakable() → bool` — element can break off.
- `global_transform() → matrix` — current world transform of the element.

## physics_joint

- `get_bone_id() → number` — bone the joint belongs to.
- `get_first_element()` / `get_stcond_element() → physics_element` — the two joined elements (second getter's name is misspelled in the binding).
- `get_axes_number() → number` — number of joint axes.
- `set_anchor_global(x, y, z)` / `set_anchor_vs_first_element(x, y, z)` / `set_anchor_vs_second_element(x, y, z)` — set the anchor in world space or relative to an element.
- `get_anchor(vector)` — fill the arg with the current world anchor.
- `set_axis_dir_global(x, y, z, axis)` / `set_axis_dir_vs_first_element(...)` / `set_axis_dir_vs_second_element(...)` — set an axis direction.
- `get_axis_dir(axis, vector)` — fill the arg with the current axis direction.
- `get_axis_angle(axis) → number` — current angle around an axis.
- `set_limits(low, high, axis)` — angle limits for an axis.
- `get_limits(low, high, axis) → number, number` — low/high limits for `axis`; the first two args are placeholders (out_value).
- `set_axis_spring_dumping_factors(spring, damping, axis)` / `set_joint_spring_dumping_factors(spring, damping)` — spring/damping factors for one axis / the whole joint.
- `set_max_force_and_velocity(force, velocity, axis)` — motor force and velocity (axis -1 = all in C++).
- `get_max_force_and_velocity(force, velocity, axis)` — bound without an out_value policy (unlike `get_limits`), so the out values are not returned.
- `is_breakable() → bool` — joint can break.

## physics_world (`level.physics_world()`)

- `gravity() → number` / `set_gravity(g)` — world gravity magnitude.
- `add_call(condition, action)` — queue a condition/action pair on the physics-step commander (thread-safe add); fires the action each step the condition holds until it reports obsolete.

## Scheduled physics conditions & actions

Building blocks for `physics_world:add_call`. Note: `phcondition_*` and `phaction_*` are registered without
their C++ bases (`CPHCondition` / `CPHAction`), and `phaction_constforce` takes the engine `CPhysicsShell`,
not the `physics_shell` wrapper Lua gets from `get_physics_shell()`; Lua-side scheduled calls normally use
`level.add_call(cond_fn, action_fn)` with Lua functions instead (`lua-api/level.md`).

- `phcondition_callonstep()` — condition true once the physics step count reaches a target, then obsolete.
- `set_step(n)` — absolute target physics step.
- `set_steps_interval(n)` — target = current step + n.
- `set_time_interval_s(sec)` / `set_time_interval_ms(ms)` — target = now + time, converted to fixed physics steps.
- `set_global_time_s(sec)` / `set_global_time_ms(ms)` — target from a global game time.
- `phcondition_expireonstep()` — subclass whose condition is always true, so the action runs every step until the target step.
- `phaction_constforce(shell, vector)` — action applying a constant force to a shell each step it runs.

## Deeper

- Wrappers: `src/xrGame/physics_shell_scripted.h` (`cphysics_shell_scripted`), `physics_element_scripted.h`, `physics_joint_scripted.h`, `physics_world_scripted.h`; wrapper cache `src/xrPhysics/iphysics_scripted.h` (`get_script_wrapper`).
- Scheduled calls: `src/xrGame/PHSimpleCalls.cpp` (`CPHCallOnStepCondition`, `CPHConstForceAction`), commander `src/xrGame/PHCommander.cpp`; `physics_world_scripted.cpp` (`cphysics_world_scripted::AddCall`).
- Lua-functor scheduled calls: `src/xrGame/level_script.cpp` (`add_call`, `remove_call`).
- Engine implementations: `src/xrPhysics/PHShell.cpp`, `PHElement.cpp`, `PHJoint.cpp`, `PHIsland.h` (exact integration flags).
- Getter: `src/xrGame/script_game_object.cpp` (`CScriptGameObject::get_physics_shell`).

## Maintenance

- Re-scan the `.def(` lists in the four `physics_*_scripted.cpp` files and `PHSimpleCallsScript.cpp`.
- If `get_max_force_and_velocity` gains an out_value policy, or the `phcondition_*` / `phaction_*`
  registrations gain bases, update the notes above.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see `lua-api/_overview.md`).
