---
domain: lua-api/ai-planner
tags: [lua, luabind, lua-api, ai, goap, planner, binder]
sources: [src/xrGame/action_base_script.cpp, src/xrGame/action_planner_script.cpp, src/xrGame/action_planner_action_script.cpp, src/xrGame/property_evaluator_script.cpp, src/xrGame/property_storage_script.cpp, src/xrGame/script_world_property_script.cpp, src/xrGame/script_world_state_script.cpp, src/xrGame/script_binder_object_script.cpp, src/xrGame/ef_storage_script.cpp, src/xrGame/action_base.h, src/xrGame/action_base_inline.h, src/xrGame/action_planner.h, src/xrGame/action_planner_inline.h, src/xrGame/action_planner_action_inline.h, src/xrGame/script_binder_object.h, src/xrGame/script_binder.cpp, src/xrGame/action_management_config.h]
related: [lua-api/_overview.md, lua-api/ai-actions.md, lua-api/ai-memory.md, lua-api/game-object-npc.md, flows/ai-planner.md, flows/binder-architecture.md, flows/lua-callback-lifecycle.md, flows/script-npc-actions.md]
updated: 2026-12-08
verified: code
---

# Lua API — GOAP planner classes and object binder

The luabind base classes scripts subclass to build GOAP behaviour (`action_base`, `planner_action`,
`action_planner`, `property_evaluator`) plus the world-state value types they exchange, the
`object_binder` base every script binder derives from, and the evaluation-function store. Scripts
subclass with `class "my_action" (action_base)`, call the base ctor `action_base.__init(self, nil, name)`,
and get a stalker's root planner with `obj:motivation_action_manager()` (see lua-api/game-object-npc.md).
Methods marked **override** are luabind virtuals: a Lua subclass method replaces the C++ one and is called
by the engine; call the base (`action_base.initialize(self)`) to keep the default behaviour. Property /
action ids are plain numbers (u32) and values are bools; stalker engine ids live in `stalker_ids`
(lua-api/ai-memory.md). Mechanics: flows/ai-planner.md.

## Globals

- `cast_planner(action_base) → action_planner|nil` — downcast an action (e.g. a `planner_action` fetched by id) to its planner interface; nil for nil/plain actions.
- `ef_storage() → cef_storage` — the global evaluation-function store (see "Evaluation functions").

## action_base — a GOAP operator

Ctor: `action_base()`, `action_base(game_object)`, `action_base(game_object, name)` — scripts usually pass `nil, name`; the planner supplies the object at setup.

- `object` (ro, game_object) — owner NPC, set by `setup`.
- `storage` (ro, property_storage) — the owning planner's property storage, set by `setup`.
- `setup(game_object, property_storage)` — **override**; called by the owning planner's setup; base stores `object`/`storage`.
- `initialize()` — **override**; called when the planner switches to this action.
- `execute()` — **override**; called every planner update while this is the current action.
- `finalize()` — **override**; called when the planner switches away (or the planner finalizes).
- `add_precondition(world_property)` — require property id = value before this action is plannable.
- `add_effect(world_property)` — declare the property value this action produces.
- `remove_precondition(id)` / `remove_effect(id)` — drop a precondition / effect by property id.
- `set_weight(number)` — plan cost of this action (default 1; clamped to the minimum weight).
- `show(prefix)` — dump to log; only registered in DEBUG builds (`LOG_ACTION`).

## planner_action — an action that is itself a sub-planner

Ctor: `planner_action()`, `planner_action(game_object)`, `planner_action(game_object, name)`. Inherits every
`action_planner` and `action_base` method/field.

- `setup(game_object, property_storage)` — **override**; base sets up both halves and makes the sub-planner's goal = this action's effects.
- `initialize()` / `finalize()` — **override**; base `finalize` also finalizes the current sub-action.
- `execute()` — **override**; base runs `action_base.execute` then the sub-planner `update()` — call it from overrides.
- `weight(world_state, world_state) → number` — **override**; plan cost between two states (base returns the `set_weight` value).
- `show(prefix)` — DEBUG builds only.

## action_planner — the solver

Ctor: `action_planner()`. A planner you create must be driven by your own `setup`/`update` calls; the
stalker motivation planner is driven by the engine.

- `object` (ro, game_object) / `storage` (ro, property_storage) — owner and the shared property storage.
- `setup(game_object)` — **override**; binds the object, clears storage and resets to uninitialized.
- `update()` — **override**; re-solves, finalizes/initializes on action switch, then executes the current action.
- `actual() → bool` — true while the cached plan is still valid (no re-solve needed).
- `add_action(id, action_base)` — register an operator; the planner takes ownership of the Lua object.
- `remove_action(id)` — unregister an operator.
- `action(id) → action_base` — registered operator by id.
- `add_evaluator(id, property_evaluator)` — register the evaluator for property `id`; planner takes ownership.
- `remove_evaluator(id)` — unregister an evaluator.
- `evaluator(id) → property_evaluator` — registered evaluator by property id.
- `current_action_id() → number` — id of the running action; only valid once `initialized()`.
- `current_action() → action_base` — the running action object.
- `initialized() → bool` — true after the first `update` picked an action; false again after finalize.
- `set_goal_world_state(world_state)` — set the target state the solver plans toward.
- `clear()` — remove every registered action and evaluator.
- `show(prefix)` — DEBUG builds only. Launch flag `-dbgact` logs action switches in release builds.

## property_evaluator — computes one world property

Ctor: `property_evaluator()`, `property_evaluator(game_object)`, `property_evaluator(game_object, name)`.

- `object` (ro, game_object) / `storage` (ro, property_storage) — set by `setup`.
- `setup(game_object, property_storage)` — **override**; called by the planner; base stores object/storage.
- `evaluate() → bool` — **override**; current value of the property (base returns false).
- `property_evaluator_const(bool)` — ctor of an evaluator that always returns the given value.

## World state values

- `property_storage()` — ctor; id→bool store shared by a planner's evaluators and actions.
- `property_storage:set_property(id, bool)` — set or insert a value.
- `property_storage:property(id) → bool` — value for id; throws if the id was never set.
- `world_property(id, bool)` — ctor; one (property id, value) pair; supports `<` and `==`.
- `world_property:condition() → number` / `world_property:value() → bool` — its id / value.
- `world_state()` / `world_state(world_state)` — ctor (empty / copy); a sorted set of world_property; supports `<` and `==`.
- `world_state:add_property(world_property)` / `remove_property(id)` — add or remove a property.
- `world_state:clear()` — remove all properties.
- `world_state:includes(world_state) → bool` — true if every property of the argument is present with the same value.
- `world_state:property(id) → world_property|nil` — lower-bound lookup: returns nil only past the end, so check `:condition()` equals `id`.

## object_binder — base of script binders

Ctor: `object_binder(game_object)`; attach with `obj:bind_object(binder)` (ownership passes to the object).
All methods are **overrides** called by the engine (flows/binder-architecture.md); base versions do nothing.

- `object` (ro, game_object) — the bound object.
- `reinit()` — object (re)initialised (engine `reinit`).
- `reload(section)` — config section (re)loaded.
- `net_spawn(cse_alife_object) → bool` — object went online; return false to fail the spawn (base true).
- `net_destroy()` — object going offline / destroyed.
- `update(delta_ms)` — scheduled update; argument is the time since last update in ms.
- `save(net_packet)` / `load(reader)` — write / read the binder's own save data.
- `net_save_relevant() → bool` — return true so the level saves this object (enables save/load); base false.
- `net_Relcase(game_object)` — another object is being destroyed; drop references to it.
- `net_import(net_packet)` / `net_export(net_packet)` — registered but never forwarded by the engine binder.

## Evaluation functions (cef_storage)

- `evaluate(name, obj[, enemy[, item[, enemy_item]]]) → number` — run the named ef_ function on online objects (`member`, `enemy`, items); logs an error and returns 0 for an unknown name. Pass all four in this form: missing item args are dereferenced.
- `evaluate(name, se_obj[, se_enemy[, se_item[, se_enemy_item]]]) → number` — same on server objects (ALife evaluation); member/enemy must be schedulable server entities.

## Deeper

- `src/xrGame/action_base.h` (`CActionBase`), `src/xrGame/action_base_inline.h` (`set_weight`, `weight`).
- `src/xrGame/action_planner_inline.h` (`CActionPlanner::update`, `setup`, `finalize`).
- `src/xrGame/action_planner_action_inline.h` (`CActionPlannerAction::setup`, `execute`).
- `src/xrGame/script_action_wrapper.h`, `script_action_planner_wrapper.h`, `script_action_planner_action_wrapper.h`, `script_property_evaluator_wrapper.h` — the luabind wrappers that dispatch overrides to Lua.
- `src/xrGame/script_binder.cpp` (`CScriptBinder`) — which binder callbacks the engine forwards.
- `src/xrGame/condition_state_inline.h` (`CConditionState::includes`, `property`).
- `src/xrGame/ef_storage_script.cpp:evaluate`.

## Maintenance

- Re-scan the `script_register` functions in `action_base_script.cpp`, `action_planner_script.cpp`, `action_planner_action_script.cpp`, `property_evaluator_script.cpp`, `property_storage_script.cpp`, `script_world_property_script.cpp`, `script_world_state_script.cpp`, `script_binder_object_script.cpp`, `ef_storage_script.cpp`.
- Check `script_binder.cpp` when binder callbacks change (e.g. if `net_import`/`net_export` get forwarded).
- The catalog is regenerated with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see lua-api/_overview.md).
