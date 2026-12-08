---
domain: lua-api/input-console
tags: [lua, luabind, lua-api, input, keybind, console]
sources: [src/xrGame/key_binding_registrator_script.cpp, src/xrGame/xr_level_controller.h, src/xrGame/xr_level_controller.cpp, src/xrGame/console_registrator_script.cpp, src/xrEngine/XR_IOConsole_get.cpp, src/xrEngine/XR_IOConsole.cpp, src/xrEngine/xr_input.cpp]
related: [lua-api/_overview.md, lua-api/globals.md, lua-api/level.md, flows/options-runtime.md, flows/ui-debug-tools.md, flows/lua-callback-lifecycle.md]
updated: 2026-12-08
verified: code
---

# Lua API — keys, key bindings, console

Keyboard/mouse codes (`DIK_keys`), game actions (`key_bindings`), the global helpers that map between
them, and the console object returned by `get_console()`. Key events themselves reach scripts through
callbacks (`on_key_press` etc., see flows/lua-callback-lifecycle.md); injecting input is
`level.press_action(dik)` (lua-api/level.md). Console variables are not Lua exports: read them with
`get_console():get_*`, list them with the MCP `cvar_list` tool.

## Key helpers (global functions)

- `dik_to_bind(dik) → number` — game action (`key_bindings.*`) bound to a key in the current key group; the unexported `kNOTBINDED` id (larger than any `key_bindings` value) if none.
- `bind_to_dik(action[, idx]) → number` — key bound to an action; without idx the primary, else the alternative binding; 0 if unbound.
- `dik_to_keyname(dik, localize) → string|nil` — engine key name (e.g. `kF1`, `kLSHIFT`) or, with localize = true, its localized label; nil for unknown codes.
- `key_state(dik) → number` — 1 while the key/mouse button is held, else 0 (a number: test `== 1`, 0 is truthy in Lua).

## DIK_keys

`DIK_keys.<NAME>` holds DirectInput scan codes, the values key callbacks pass and the helpers above take.
Names follow DirectInput: letters `DIK_A`..`DIK_Z`, digits `DIK_0`..`DIK_9`, `DIK_F1`..`DIK_F15`,
`DIK_NUMPAD0`..`DIK_NUMPAD9`, `DIK_NUMPADENTER`, `DIK_ADD`, `DIK_SUBTRACT`, `DIK_MULTIPLY`, `DIK_DIVIDE`,
`DIK_DECIMAL`, modifiers `DIK_LSHIFT`, `DIK_RSHIFT`, `DIK_LCONTROL`, `DIK_RCONTROL`, `DIK_LMENU` /
`DIK_RMENU` (Alt), `DIK_LWIN`, `DIK_RWIN`, `DIK_APPS`, navigation `DIK_UP`, `DIK_DOWN`, `DIK_LEFT`,
`DIK_RIGHT`, `DIK_HOME`, `DIK_END`, `DIK_PRIOR` (PgUp), `DIK_NEXT` (PgDn), `DIK_INSERT`, `DIK_DELETE`,
editing `DIK_RETURN`, `DIK_ESCAPE`, `DIK_BACK`, `DIK_TAB`, `DIK_SPACE`, punctuation (`DIK_MINUS`,
`DIK_EQUALS`, `DIK_GRAVE`, `DIK_LBRACKET`, `DIK_SEMICOLON`, …), lock keys (`DIK_CAPITAL`, `DIK_NUMLOCK`,
`DIK_SCROLL`), `DIK_PAUSE`, `DIK_SYSRQ`, and Japanese-keyboard keys (`DIK_KANA`, `DIK_KANJI`, `DIK_YEN`, …).
Mouse buttons are `DIK_keys.MOUSE_1` (left) .. `MOUSE_8`; there is no mouse-wheel code here.

## key_bindings

`key_bindings.<kACTION>` are the game action ids (`EGameActions`) used by `dik_to_bind` / `bind_to_dik`
and by binding-based input callbacks. Pattern: `k` + action name.

- Movement: `kFWD`, `kBACK`, `kL_STRAFE`, `kR_STRAFE`, `kLEFT`, `kRIGHT`, `kUP`, `kDOWN`, `kJUMP`, `kCROUCH`, `kACCEL`, `kSPRINT_TOGGLE`, `kL_LOOKOUT`, `kR_LOOKOUT`, `kFREELOOK`.
- Camera: `kCAM_1`, `kCAM_2`, `kCAM_3`, `kCAM_ZOOM_IN`, `kCAM_ZOOM_OUT`, `kCAM_AUTOAIM`.
- Weapons & items: `kWPN_1`..`kWPN_6`, `kWPN_NEXT`, `kWPN_FIRE`, `kWPN_ZOOM`, `kWPN_ZOOM_INC`, `kWPN_ZOOM_DEC`, `kWPN_RELOAD`, `kWPN_FUNC`, `kWPN_FIREMODE_PREV`, `kWPN_FIREMODE_NEXT`, `kSAFEMODE`, `kARTEFACT`, `kTORCH`, `kNIGHT_VISION`, `kDETECTOR`, `kNEXT_SLOT`, `kPREV_SLOT`, `kDROP`, `kUSE`, `kQUICK_USE_1`..`kQUICK_USE_4`.
- UI & system: `kINVENTORY`, `kACTIVE_JOBS` (PDA), `kSCORES`, `kPAUSE`, `kSCREENSHOT`, `kQUIT`, `kCONSOLE`, `kQUICK_SAVE`, `kQUICK_LOAD`.
- Mod-assignable: `kCUSTOM1`..`kCUSTOM25` — free actions scripts bind for their own features.
- Multiplayer leftovers: `kCHAT`, `kCHAT_TEAM`, `kBUY`, `kSKIN`, `kTEAM`, `kVOTE_BEGIN`, `kVOTE`, `kVOTEYES`, `kVOTENO`, `kSHOW_ADMIN_MENU`, `kSPEECH_MENU_0`, `kSPEECH_MENU_1`.

## CConsole

Obtained with `get_console()` (global). Commands are console strings, e.g. `"snd_volume_eff 0.5"`.

- `execute(cmd)` — runs a console command now; the calling script location is recorded for the log.
- `execute_deferred(cmd)` — queues the command on the engine event queue; it runs on a later frame.
- `execute_script(file)` — runs `cfg_load <file>` (a console script).
- `show()` / `hide()` — open/close the console.
- `get_string(cvar) → string|nil` — current value as text (works for any command; nil if unknown).
- `get_integer(cvar) → number` — integer or mask cvar value; 0 if not an integer/mask.
- `get_float(cvar) → number` — float cvar value; 0 and a log line if not a float.
- `get_bool(cvar) → bool` — mask or integer cvar as bool; false otherwise.
- `get_token(cvar) → string` — current token value of a token cvar (same as `get_string`).
- `get_token_list(cvar) → table` — array of allowed token names; empty if not a token cvar.
- `get_variable_bounds(cvar) → table` — `{min, max}` for float/integer cvars; empty table otherwise.

## Deeper

- `src/xrGame/key_binding_registrator_script.cpp:key_binding_registrator::script_register` — helpers + both enums.
- `src/xrGame/xr_level_controller.cpp` (`dik_to_keyname`, `get_action_dik`, `get_binded_action`, the `keyboards` / `actions` tables).
- `src/xrGame/console_registrator_script.cpp:console_registrator::script_register` (`console_execute`, `get_console_bounds`).
- `src/xrEngine/XR_IOConsole_get.cpp` (`CConsole::GetString`/`GetInteger`/`GetFloat`/`GetBool`).

## Maintenance

- Re-scan `key_binding_registrator_script.cpp` (new `EGameActions` or DIK codes) and `console_registrator_script.cpp`.
- Regenerate with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff (see lua-api/_overview.md); the `input` group in `slice.py` maps here.
