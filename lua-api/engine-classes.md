---
domain: lua-api/engine-classes
tags: [lua, luabind, lua-api, client-objects, monsters, animation, ai]
sources: [src/xrGame/base_client_classes_script.cpp, src/xrGame/actor_script.cpp, src/xrGame/ai/monsters/bloodsucker/bloodsucker_script.cpp, src/xrGame/ai/monsters/bloodsucker/bloodsucker.cpp, src/xrGame/ai/stalker/ai_stalker_script.cpp, src/xrGame/ai/trader/ai_trader_script.cpp, src/xrGame/ai_crow_script.cpp, src/xrServerEntities/object_factory_script.cpp]
related: [lua-api/_overview.md, lua-api/server-entities.md, lua-api/alife.md, flows/cscript-game-object.md, flows/binder-architecture.md, flows/world-object-binders.md, flows/monster-ai-control.md, flows/animation-callbacks.md, engine/server-entities.md]
updated: 2026-12-08
verified: code
---

# Lua API — engine client classes (CGameObject, CActor, monster classes)

Luabind registrations of engine client-object C++ classes. Scripts normally work with `game_object`
(the CScriptGameObject wrapper); these classes matter for three things: their names are the client-class
strings passed to `object_factory:register` in class_registrator.script (`"CAI_Stalker"`, `"CActor"`,
`"CZombie"`, ...); they are the luabind types returned by `game_object:cast_*()` (e.g. `cast_Actor()` →
CActor), which inherit the CGameObject members below; and they give the C++ class hierarchy. Most have
only a default constructor, which exists for luabind and is not a way to create game objects (spawn with
`alife():create`).

## Base interfaces

- `DLL_Pure` — root of client classes; `DLL_Pure()` constructor; `_construct()` → DLL_Pure, script-overridable construction hook.
- `ISheduled` — scheduler interface; no members.
- `IRenderable` — renderable interface; no members.
- `ICollidable` — collision interface; `ICollidable()` constructor, no other members.

## CGameObject (bases DLL_Pure, ISheduled, ICollidable, IRenderable)

All classes in this file except the visual/animation types derive from it.

- `CGameObject()` — constructor (luabind derivation only).
- `_construct()` → DLL_Pure — construction hook, script-overridable.
- `Visual()` → IRender_Visual — the object's render visual, nil if none.
- `net_Spawn(se_abstract)` → bool — client spawn from a server object; script-overridable.
- `net_Export(packet)` / `net_Import(packet)` — network state serialisation; script-overridable.
- `use(who)` → bool — use action by another CGameObject; script-overridable.
- `getVisible()` → bool — object visibility flag.
- `getEnabled()` → bool — object enabled flag.

## CActor

- `CActor()` — constructor.
- `conditions()` → CActorCondition — actor condition object (health, power, ...; documented with CActorCondition).
- `inventory_disabled()` → bool — inventory UI blocked for the actor.
- `set_inventory_disabled(bool)` — block/unblock the actor's inventory.

## Stalkers, traders, crow

Constructor only (`ClassName()`); used as client class names in `object_factory:register`.

- `CAI_Stalker` — NPC stalker client class.
- `CAI_Trader` — trader NPC client class.
- `CAI_Crow` — crow client class.

## Monsters

Constructor only, except the bloodsucker. All derive from CGameObject.

- `CAI_Bloodsucker` — bloodsucker; `force_visibility_state(state)` forces invisibility state: -1 unset, 0 invisible, 1 partial, 2 full. No Lua call returns this type; use `game_object:force_visibility_state`.
- `CAI_Boar` — boar.
- `CBurer` — burer.
- `CCat` — cat.
- `CChimera` — chimera.
- `CController` — controller.
- `CAI_Dog` — blind dog.
- `CAI_Flesh` — flesh.
- `CFracture` — fracture.
- `CPoltergeist` — poltergeist.
- `CAI_PseudoDog` — pseudodog.
- `CPsyDog` — psy-dog.
- `CPsyDogPhantom` — psy-dog phantom.
- `CPseudoGigant` — pseudogiant.
- `CSnork` — snork.
- `CTushkano` — tushkano.
- `CZombie` — zombie.

## Visuals & animation

- `IRender_Visual` — render visual (from `CGameObject:Visual()`); `dcast_PKinematicsAnimated()` → IKinematicsAnimated, nil if the visual is not animated.
- `IKinematicsAnimated` — animated skeleton; `PlayCycle(anim_name)` plays the named animation cycle.
- `CBlend` — animation blend handle type; no members.

## Deeper

- `src/xrGame/base_client_classes_script.cpp` (`CObjectScript::script_register`, `DLL_PureScript::script_register`, `IRender_VisualScript::script_register`, `IKinematicsAnimatedScript::script_register`) — base classes; commented-out `CObject`/`ISpatial` exports live there too.
- `src/xrGame/actor_script.cpp:CActor::script_register` — CActor (also registers CActorCondition and CLevelChanger).
- `src/xrGame/ai/monsters/*/*_script.cpp` — one registration per monster class; `src/xrGame/ai/monsters/bloodsucker/bloodsucker.cpp` (`CAI_Bloodsucker::force_visibility_state`).
- `src/xrGame/script_game_object.h` (`cast_Actor` and the other `cast_*` declarations) — how scripts reach these types.

## Maintenance

- Re-scan `git grep "CGameObject>(\""` for new client-class registrations; classes with real members (items, zones, weapons, CLevelChanger) are catalogued in other lua-api files.
- Check `base_client_classes_script.cpp` for re-enabled commented exports (`CObject`, `ISpatial`, `setVisible`, `setEnabled`).
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see lua-api/_overview.md) and diff against this file.
