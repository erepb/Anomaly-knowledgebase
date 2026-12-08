---
domain: lua-api
tags: [lua, luabind, lua-api, meta, mcp]
sources: [src/xrServerEntities/script_engine_export.cpp, src/xrServerEntities/script_engine_export.h, src/xrServerEntities/script_storage.cpp, src/xrGame/mcp/mcp_lua.cpp, src/xrGame/mcp/mcp_server.cpp, src/3rd party/lua-extensions, gamedata/scripts/lua_help_ex.script, unpacked/scripts/lua_help.script]
related: [INDEX.md, GLOSSARY.md, modlayer/scripting.md, flows/cscript-game-object.md, flows/lua-callback-lifecycle.md, flows/utils-libraries.md, engine/server-entities.md]
updated: 2026-12-08
extracted_from: origin/all-in-one-vs2022-wpo @ 6082a1450 (2026-11-27) + mcp from feat/sgi-split @ fa3f1a53d
verified: code + runtime (global names checked against a live game, 2026-12-08)
---

# Lua API catalog — overview

A catalog of **what the engine exports to Lua and what each export does**, grouped by area, so an agent
driving the game through the MCP `lua` tool (or writing a script) can find the right call without
grepping `src/`. It is deliberately shallow: one line per export with its Lua call shape. For *how* a
subsystem works, follow the `related:` links of each file into `flows/` and `engine/`.

Scope: everything registered into the game's Lua state by C++ — luabind classes/namespaces
(`export_classes` in `script_engine_export.cpp` → each class's `script_register`), the raw-C `mcp` table,
and the non-standard additions from `src/3rd party/lua-extensions` (string/table extras in
`script_additional_libs.cpp`, `marshal`, `lfs`; `os.execute`/`io.popen` and friends are removed).
**Not** covered: Lua-side globals defined in scripts (`printf`, `db.actor`, `utils_*`, `SIMBOARD`,
`ini_file_ex`, `ini_sys`, `xr_*` modules → `flows/utils-libraries.md`, `modlayer/gameplay/`), and the
renderer's separate shader-compiler Lua VM (`_compiler`, `_sampler`, `blend`, … in
`ResourceManager_Scripting.cpp` — it never shares a state with game scripts).

## Using it with the MCP

The in-engine MCP server (`src/xrGame/mcp/`, started with `-mcp`) exposes `lua`, `console`, `cvar_get`,
`cvar_list`, `log_tail`, `status`, `screenshot`, plus tools scripts register with `mcp.register_tool`
(`lua-api/globals.md`).

- `lua` runs the code on the main thread at the next frame (works in the main menu and while paused). A
  single expression is returned as-is; a block needs an explicit `return`.
- Assignments persist between calls in a private environment that reads through to `_G`; write a real
  global with `_G.name = value`. `print` output is captured into the reply.
- Results come back as JSON: game objects as `{id, name, section}`, server objects likewise, vectors as
  `{x, y, z}`, other userdata as their `tostring`. Engine log lines written during the call are returned.
- Release luabind does no argument checking on non-overloaded functions (`LUABIND_NO_ERROR_CHECKING` in
  `src/3rd party/luabind/config.hpp` unless `LUA_DEBUG`): missing trailing bool/number args read as
  false/0, a missing object/vector arg dereferences garbage and is an SEH crash, not a Lua error (e.g.
  `vector:crossproduct` takes two operands). Overloaded functions do need an exact match ("no matching
  overload" Lua error). C++ default arguments never apply from Lua. A class with a single constructor
  ignores constructor args: `vector(1,2,3)` is a zero vector — use `vector():set(1,2,3)`. When unsure of
  a signature, check the catalog line or the registration before calling.
- Functions returning C++ `BOOL` give the number 0/1, and 0 is truthy in Lua (`vector:similar`,
  `key_state`, `level.map_has_object_spot`, …): compare with `== 1`.
- Many `game_object` methods smart-cast to a specific engine class and log/return a default when the
  object is the wrong type; methods that need an online object need it in `level.object_by_id`, not
  just in `alife()`.

## Where to look

| Need | File |
|---|---|
| Global functions (time, ini, logging, singletons, colors, fonts, string/table extras, `marshal`, `lfs`, `mcp.register_tool`) | `lua-api/globals.md` |
| `level.*`: objects by id, time/weather, effectors, map spots, ray picks, vertices, input, `debug_render`, `relation_registry`, `actor_stats`, `weather` | `lua-api/level.md` |
| `game.*`: game time/`CTime`, translation, HUD motions & hand poses, world↔UI projection; `hud_adjust`, `player_hud` | `lua-api/game-hud.md` |
| Keys, key bindings, `DIK_keys`, console (`get_console()`) | `lua-api/input-console.md` |
| `game_object` basics: ids, section, position, health props, bones, visuals, shaders, physics, casts, type tests | `lua-api/game-object-core.md` |
| `game_object` inventory, trade, money, weapons/ammo/HUD on the object, artefact props, boxes | `lua-api/game-object-items.md` |
| `game_object` NPC/monster AI: memory, enemies, movement, sight, animation, sounds, smart covers, monster abilities | `lua-api/game-object-npc.md` |
| `game_object` actor tuning, info portions, news, dialogs, tasks, goodwill/relations/community/rank | `lua-api/game-object-actor-social.md` |
| Per-object engine callbacks (`callback.*`, `set_callback`) and their arguments | `lua-api/callbacks.md` |
| Weapon classes (`cast_Weapon` and subclasses, grenades, addons) | `lua-api/weapons.md` |
| Item classes: inventory item/owner/box, outfits, helmets, artefacts, detectors, consumables | `lua-api/items.md` |
| Actor/entity condition, boosters, wounds | `lua-api/conditions.md` |
| ALife simulator, story ids, game graph, offline brains/movement, spawn manager, saved games | `lua-api/alife.md` |
| `cse_*` server objects, `net_packet`, `reader`, `clsid`, object factory | `lua-api/server-entities.md` |
| Engine base classes & per-creature classes for script classes / casts | `lua-api/engine-classes.md` |
| Cars, helicopters, holders, mounted guns | `lua-api/vehicles.md` |
| Anomaly zones, lamps, projectors, physic objects, restrictors, level changers, smart-cover objects | `lua-api/world-objects.md` |
| Physics shells/elements/joints/world, scheduled physics calls | `lua-api/physics.md` |
| Lights, glows, particles, wallmarks, color animators, post-process/camera effectors, `device()`, `shader_bus` | `lua-api/render-fx.md` |
| Sound objects & sound types | `lua-api/sound.md` |
| `script_attachment` models | `lua-api/script-attachments.md` |
| GOAP classes scripts subclass (actions, planners, evaluators, world state), `object_binder` | `lua-api/ai-planner.md` |
| Scripted action commands (`entity_action`, `move`, `look`, `anim`, `sound`, `particle`, `object`, `cond`) | `lua-api/ai-actions.md` |
| Memory objects, dangers, cover points, patrols, sight params, monster infos, `hit` | `lua-api/ai-memory.md` |
| UI widget toolkit, `CUIScriptWnd`, `CScriptXmlInit`, `ui_events` | `lua-api/ui-windows.md` |
| Engine screens from Lua: HUD, actor menu, PDA, minimap, main menu, options, tasks, dialogs | `lua-api/ui-game-screens.md` |
| `vector`/`matrix`/`quaternion`/boxes/colors | `lua-api/math-types.md` |
| `ini_file`, file system (`getFS()`), token lists, flags, profile timer | `lua-api/files-config.md` |
| ImGui binding | `lua-api/imgui.md` |
| Multiplayer/gamespy leftovers (ignore for single-player) | `lua-api/multiplayer-legacy.md` |

Other references for signatures: `unpacked/scripts/lua_help.script` (vanilla engine dump of every
luabind class with C++-style signatures) and `gamedata/scripts/lua_help_ex.script` (upstream-maintained
list of modded-exes additions, plus console commands). Console variables are not Lua exports; list them
live with the MCP `cvar_list` tool.

## Marker

`‡` after an entry: present on upstream master (`origin/all-in-one-vs2022-wpo` @ `6082a1450`) but not in
the local `feat/sgi-split` build current when this catalog was written; it will be `nil` in that exe.
Drop the markers once the local branch includes upstream past `6082a1450`.

## Deeper

- `src/xrServerEntities/script_engine_export.cpp:export_classes` — the registration list (one
  `script_register` per exported class).
- `src/xrServerEntities/script_storage.cpp` — Lua state creation, std + LuaJIT + `lua_extensions` libraries.
- `src/xrGame/mcp/mcp_lua.cpp` (`lua_run`, `l_register_tool`) and `src/xrGame/mcp/mcp_server.cpp` (tool table).
- `flows/cscript-game-object.md` — how `game_object` is bound (split registration, smart-cast delegation).

## Maintenance

The catalog is generated from the source, then described by hand. Tools in `lua-api/_tools/`:

- `extract_lua_api.py <repo> <out.json>` scans `src/` (or, with env `REF=<git ref>`, that ref via
  `git show`) for luabind registrations: `module(L[, "ns"])`, `class_<...>("name")`, the
  `luabind_class_*` server-entity macros, `.def`/`def`/fields/enums/ctors. Run it for the current ref and
  the previous `extracted_from` ref and diff by (class, kind, name) to find added/removed exports; then
  update the owning lua-api file (the group → file assignment is `GROUPS`/`GO_RULES` in `slice.py`).
- `slice.py <api.json> <outdir> [<other.json>]` writes per-file inventory slices (the input the files
  were written from); entries missing from `<other.json>` are flagged `{UPSTREAM-ONLY}`.
- `runtime_globals.lua` — paste into the MCP `lua` tool to list the live global C functions, namespaces
  and userdata classes; compare with the extractor output (all namespaces and class names matched on
  2026-12-08 except the gamespy callbacks and the Lua-side classes named above).
- Not visible to the extractor: the raw-C `mcp` table (`mcp_registrator::script_register`) and
  `lua-extensions` additions — re-check those by hand. Nor are the members the `luabind_class_*`
  server-entity macros add (`(section)` ctor, overridable `on_register`/`STATE_Read`/`update`/…; see
  `xrServer_script_macroses.h`) or bound operators (`==`, `<`, `+` on `CTime`, `world_state`, …).
  Registrations under `#ifdef DEBUG` are listed by the extractor but are nil in release exes.
- Bump `extracted_from` and `updated` on every regeneration, and remove `‡` markers that no longer apply.
