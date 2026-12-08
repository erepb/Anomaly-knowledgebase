---
domain: lua-api/globals
tags: [lua, luabind, lua-api, mcp, debug, time]
sources: [src/xrServerEntities/script_engine_script.cpp, src/xrServerEntities/script_ini_file_script.cpp, src/xrServerEntities/object_factory_script.cpp, src/xrServerEntities/script_net_packet_script.cpp, src/xrServerEntities/xrServer_Object_Base.cpp, src/xrServerEntities/script_storage.cpp, src/xrGame/level_script.cpp, src/xrGame/ui/UIWindow_script.cpp, src/xrGame/ui/UIWindow.cpp, src/xrGame/script_render_device_script.cpp, src/xrGame/saved_game_wrapper_script.cpp, src/xrGame/saved_game_wrapper.cpp, src/xrGame/alife_simulator_script.cpp, src/xrGame/UIGameCustom_script.cpp, src/xrGame/console_registrator_script.cpp, src/xrGame/key_binding_registrator_script.cpp, src/xrGame/fs_registrator_script.cpp, src/xrGame/game_graph_script.cpp, src/xrGame/ef_storage_script.cpp, src/xrGame/action_planner_script.cpp, src/xrGame/script_wallmarks_script.cpp, src/xrGame/player_hud_script.cpp, src/xrGame/ui_export_script.cpp, src/xrGame/script_game_object_script.cpp, src/xrGame/mcp/mcp_lua.cpp, src/3rd party/lua-extensions/script_additional_libs.cpp, src/3rd party/lua-extensions/base.cpp, src/3rd party/lua-extensions/lmarshal.c, src/3rd party/lua-extensions/lfs.c]
related: [lua-api/_overview.md, lua-api/input-console.md, lua-api/level.md, lua-api/game-hud.md, lua-api/alife.md, lua-api/files-config.md, lua-api/render-fx.md, lua-api/ui-game-screens.md, lua-api/ui-windows.md, lua-api/math-types.md, lua-api/server-entities.md, lua-api/ai-planner.md, lua-api/game-object-items.md, lua-api/imgui.md, flows/utils-libraries.md, modlayer/scripting.md]
updated: 2026-12-08
verified: code + runtime (global list from a live game, 2026-12-08)
---

# Lua API — global functions and Lua library extras

Functions the engine registers directly into `_G` (luabind `module(L)[def(...)]` with no namespace), the
`main_menu` namespace, the non-standard additions to Lua's own libraries, and the `mcp` table. Much of
what scripts use as "globals" is Lua-side, not engine: `printf`, `time_continual`, `db.actor`,
`utils_*`, `ini_sys`, `alife_object` and friends are defined in `gamedata/scripts` and
`unpacked/scripts` (`_g.script`, `_g_patches.script`) — see flows/utils-libraries.md. Three engine
globals are also rewrapped by those scripts at load: `time_global` (redefined in `_g.script` as
`device():time_global()`), `device` (cached by `_g_patches.script`) and `log` (wrapped to also feed the
Lua debugger); behavior is unchanged for callers.

## Singletons and where they are documented

- `alife() → alife_simulator|nil` — ALife simulator; nil when no game is loaded (lua-api/alife.md).
- `game_graph() → CGameGraph` — global game graph (lua-api/alife.md).
- `getFS() → FS` — virtual file system (lua-api/files-config.md).
- `get_console() → CConsole` — the console (lua-api/input-console.md).
- `get_hud() → CUIGameCustom|nil` — in-game UI (HUD, PDA, actor menu); nil in the main menu (lua-api/ui-game-screens.md).
- `main_menu.get_main_menu() → CMainMenu` — main menu object (lua-api/ui-game-screens.md).
- `get_player_hud() → player_hud` — first-person hands (lua-api/game-hud.md).
- `device() → render_device` — render device: frame time, camera, resolution, pause (lua-api/render-fx.md).
- `wallmarks_manager() → ScriptWallmarksManager` — script wallmark placement (lua-api/render-fx.md).
- `get_object_factory() → object_factory` — class registry for script classes (lua-api/server-entities.md).
- `ef_storage() → cef_storage` — evaluation-function storage (lua-api/ai-planner.md).
- `cast_planner(action) → action_planner|nil` — downcast an action to a planner (lua-api/ai-planner.md).
- `ImGui` — ImGui binding namespace (lua-api/imgui.md).

## Time

- `time_global() → number` — engine time in ms at the start of the current frame (stops while the game is paused).
- `time_global_async() → number` — ms from the engine's multimedia timer, read at call time (not frame-quantized).
- `app_ready() → bool` — true once the application finished loading.

## Ini files and string table

- `system_ini() → ini_file` — the merged `system.ltx` (all configs, DLTX applied) (lua-api/files-config.md).
- `reload_system_ini() → ini_file` — destroys and reloads `system.ltx` from disk; returns the new object (old references become invalid).
- `game_ini() → ini_file` — `game.ltx`.
- `create_ini_file(text) → ini_file` — parses an ini from a string (includes resolved against `$game_config$`).
- `get_string_table() → table` — all loaded translations as `{[id] = text}` (a copy).

## Logging and errors

- `log(msg)` — writes a line to the engine log.
- `print_stack()` — writes the current Lua call stack to the log.
- `error_log(msg)` — logs an error with a stack, then raises a fatal engine assertion (crashes the game).
- `flush()` — flushes the log file to disk.

## Colors (ARGB as numbers)

- `GetARGB(a, r, g, b) → number` — packs 0..255 components.
- `ClrGetA(c)` / `ClrGetR(c)` / `ClrGetG(c)` / `ClrGetB(c) → number` — extract a component.
- `ClrSetA(c, v)` / `ClrSetR(c, v)` / `ClrSetG(c, v)` / `ClrSetB(c, v) → number` — return the color with one component replaced.

## Fonts

All return a `CGameFont` from the UI font manager (lua-api/ui-windows.md).

- `GetFontSmall()`, `GetFontMedium()`, `GetFontDI()` — HUD stat/medium/DI fonts.
- `GetFontGraffiti19Russian()`, `GetFontGraffiti22Russian()`, `GetFontGraffiti32Russian()`, `GetFontGraffiti50Russian()` — graffiti UI fonts by size.
- `GetFontLetterica16Russian()`, `GetFontLetterica18Russian()`, `GetFontLetterica25()` — letterica UI fonts by size.

## UI cursor

- `GetCursorPosition() → vector2` / `SetCursorPosition(vector2)` — UI cursor in 1024×768 UI space.
- `GetCursorVisible() → bool` / `SetCursorVisible(bool)` — show/hide the UI cursor.
- `FitInRect(wnd, frect, border, dx16pos) → bool` — places a hint window next to the cursor inside `frect`; false if the cursor is outside it.

## Keys

`dik_to_bind`, `bind_to_dik`, `dik_to_keyname`, `key_state` are globals documented in
lua-api/input-console.md.

## Bit operations (engine)

- `bit_and(a, b)`, `bit_or(a, b)`, `bit_xor(a, b) → number` — 32-bit integer ops.
- `bit_not(a) → number` — bitwise complement.

## Environment and build info

- `command_line() → string` — the exe command line parameters.
- `user_name() → string` — OS user name.
- `IsGameTypeSingle() → bool` — true in single player (always in Anomaly).
- `IsDynamicMusic() → bool` — dynamic music option enabled.
- `IsImportantSave() → bool` — "important saves" option enabled.
- `render_get_dx_level() → number` — 0x90000 on R1/R2, 0xA0000 / 0xA0001 on R3/R4 (feature level 10.0 / 10.1+).
- `get_modded_exes_version() → number` — build date as `YYYYMMDD`.
- `get_modded_exes_name() → string` — `"Modded Exes"`.
- `script_server_object_version() → number` — server-object save version from `system.ltx [script] current_server_entity_version`.
- `editor() → bool` — false in the game exe.
- `is_enough_address_space_available() → bool` — engine memory check.
- `valid_saved_game(name) → bool` — save file exists and has a compatible ALife version.

## Scripts and misc

- `prefetch(module)` — loads and runs a script module now.
- `verify_if_thread_is_running()` — raises an error unless called inside a script coroutine.
- `add_scope_radii(scope_texture, radius)` — registers the radius used for a weapon scope texture.
- `buy_condition(...)`, `sell_condition(...)`, `show_condition(ini, section)` — default trade conditions; documented in lua-api/game-object-items.md.

## Lua library additions

Standard LuaJIT libraries are loaded (`string`, `table`, `math`, `io`, `os`, `bit`, `jit`, `ffi`); `os.execute`,
`os.rename`, `os.remove`, `os.exit` and `io.popen` are removed. `debug` is only opened when the `lua_debug` console variable is 1.

- `string.trim(s) → string` — strips leading and trailing whitespace.
- `string.trim_l(s)` / `string.trim_r(s) → string` — strip leading / trailing whitespace.
- `string.trim_w(s) → string` — first space-delimited word.
- `table.keys(t) → table` — array of the keys of `t`.
- `table.values(t) → table` — array of the values of `t`.
- `table.size(t) → number` — number of entries (counts hash part too).
- `table.random(t) → key, value` — a random entry; nothing for an empty table.
- `marshal.encode(v) → string` / `marshal.decode(s) → v` — serialize Lua values (tables, strings, numbers, booleans, functions) to a binary string and back.
- `marshal.clone(v) → v` — deep copy via encode/decode.
- `lfs.*` — LuaFileSystem: `attributes`, `dir`, `mkdir`, `rmdir`, `currentdir`, `chdir`, `touch`, `lock`, `unlock`, `lock_dir`, `setmode`, `symlinkattributes`; paths are real OS paths, not `$fs$` aliases.
- `bit.*` — LuaJIT BitOp (`band`, `bor`, `bxor`, `bnot`, `lshift`, `rshift`, `arshift`, `rol`, `ror`, `bswap`, `tobit`, `tohex`); `math` is standard Lua 5.1.

## mcp.register_tool (native MCP builds only)

`mcp` exists only in exes built with the in-engine MCP server (`src/xrGame/mcp/`); check `mcp ~= nil`.

- `mcp.register_tool(name, description, schema, fn)` — adds a tool to the MCP server's tool list. `name`: 1–64 of letters, digits, `_ - .`, not a built-in tool name; `schema`: a table JSON Schema with `type = "object"`; `fn(args)` runs on the main thread with the JSON arguments converted to a Lua table; its return value is the tool result (strings sent as-is, other values as JSON). Re-registering a name replaces description and schema. Registrations are cleared when the script state is recreated (e.g. on game load), so register from a script that runs on every load.

## Not globals despite the extractor

The inventory lists these under `_G`, but they belong elsewhere: `Load`, `AddCallback`, `Register` and the
constructor are `CUIScriptWnd` methods (lua-api/ui-windows.md); `generate_orthonormal_basis_normalized`
is `vector.generate_orthonormal_basis_normalized` (lua-api/math-types.md).

## Deeper

- `src/xrServerEntities/script_engine_script.cpp:CScriptEngine::script_register` — log/bit/time/device globals.
- `src/xrServerEntities/script_ini_file_script.cpp:CScriptIniFile::script_register` — ini globals, modded-exes info, string table.
- `src/xrGame/ui/UIWindow_script.cpp:CUIWindow::script_register` — colors, fonts, cursor, `FitInRect`.
- `src/xrGame/level_script.cpp:CLevel::script_register` — `command_line`, `IsGameTypeSingle`, `IsDynamicMusic`, `IsImportantSave`, `render_get_dx_level`.
- `src/xrServerEntities/script_storage.cpp` (library opening, `disable_os_funcs`), `src/3rd party/lua-extensions/script_additional_libs.cpp` (`open_additional_libs`).
- `src/xrGame/mcp/mcp_lua.cpp` (`mcp::l_register_tool`, `lua_call_tool`, `mcp_registrator::script_register`).

## Maintenance

- Globals come from many `script_register` functions (see `sources`); re-run `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff the `ns:_G` group (see lua-api/_overview.md).
- Not visible to the extractor: the `mcp` table and `lua-extensions` additions — re-check `mcp_lua.cpp` and `script_additional_libs.cpp` by hand; compare with the live global list (`_tools/runtime_globals.lua` via the MCP `lua` tool).
- If `_g.script` / `_g_patches.script` stop rewrapping `time_global`, `device` or `log`, update the intro.
