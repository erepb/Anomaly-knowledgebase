---
domain: lua-api/files-config
tags: [lua, luabind, lua-api, ltx, dltx, config, filesystem]
sources: [src/xrServerEntities/script_ini_file_script.cpp, src/xrServerEntities/script_ini_file.cpp, src/xrServerEntities/script_ini_file.h, src/xrCore/Xr_ini.cpp, src/xrCore/xr_ini.h, src/xrGame/fs_registrator_script.cpp, src/xrCore/LocatorAPI.h, src/xrCore/LocatorAPI.cpp, src/xrServerEntities/script_token_list_script.cpp, src/xrServerEntities/script_token_list_inline.h, src/xrServerEntities/script_rtoken_list_script.cpp, src/xrServerEntities/script_rtoken_list_inline.h, src/xrServerEntities/script_flags_script.cpp, src/xrCore/_flags.h, src/xrServerEntities/script_engine_script.cpp]
related: [lua-api/_overview.md, lua-api/globals.md, lua-api/server-entities.md, lua-api/math-types.md, modlayer/config-ltx.md, flows/dltx-config-load.md, flows/utils-libraries.md, engine/xrCore.md]
updated: 2026-12-08
verified: code
---

# Lua API — config files, file system, tokens, flags, timers

`ini_file` reads and writes LTX files; `FS` is the virtual file system (path aliases, archives, file
lists); plus the small helpers `token_list`/`rtoken_list`, `flags16`/`flags32` and `profile_timer`.
Obtain them with the globals in lua-api/globals.md: `system_ini()` (merged `system.ltx`, DLTX applied),
`game_ini()`, `create_ini_file(text)`, `reload_system_ini()`, `getFS()`; or construct `ini_file(path)`.
Script-side safe readers (`ini:r_string_ex`, `r_bool_ex`, `r_float_ex`, `r_sec_ex`, `r_line_ex`, `r_list`,
`r_mult`) and the cached `ini_file_ex` wrapper are Lua additions in `_g.script` (flows/utils-libraries.md).

Caveats:

- The plain `r_*` readers are **fatal on a missing section or key** ("Can't find variable") — guard with
  `section_exist`/`line_exist` or use the `_ex` wrappers. Only `r_vector4` is soft (logs, returns zeros).
- Writing to a read-only ini (the default for `ini_file(path)` and `system_ini()`) is an `R_ASSERT` crash.
- Single-overload methods are called without arity checks in release builds: pass every argument
  (`w_string(sec, key, value, "")` needs the comment). A missing userdata/string argument can crash.

## ini_file — opening

- `ini_file(path)` — read-only file, `path` relative to `$game_config$` (e.g. `"items\\weapons\\w_ak74.ltx"`).
- `ini_file(path, read_only, load_at_start, save_at_end, full_path)` — full control; non-nil `full_path` replaces `path` entirely.
- `ini_file(reader, path)` — parse from a `reader` (lua-api/server-entities.md); `path` resolves `#include`s.
- `get_filename() → string` — the file name the ini was loaded from (or will save to).

## ini_file — reading

- `section_exist(section) → bool` — section present.
- `line_exist(section, key) → bool` — key present in section.
- `section_count() → number` — number of sections.
- `line_count(section) → number` — number of keys; section must exist.
- `r_string(section, key) → string` — raw value (nil for an empty value).
- `r_string_wq(section, key) → string` — value with surrounding quotes stripped.
- `r_bool(section, key) → bool` — parses on/yes/true/1-style values.
- `r_float(section, key) → number`, `r_u32(section, key) → number`, `r_s32(section, key) → number` — numeric.
- `r_vector(section, key) → vector` — "x, y, z" value.
- `r_vector4(section, key) → vector4` — "x, y, z, w"; missing key logs and returns (0, 0, 0, 0).
- `r_clsid(section, key) → number` — class id converted to the script `clsid.*` value.
- `r_token(section, key, token_list) → number` — maps the value's name to its id via a `token_list`.
- `r_line(section, index, "", "") → bool, string, string` — key/value at 0-based `index`; pass two placeholder strings.
- `section_for_each(fn)` — calls `fn(section_name)` per section in order; return true to stop. Sections removed by `fn` are skipped.

## ini_file — DLTX introspection

Answers "which mod file set this value" on DLTX-merged inis (flows/dltx-config-load.md).

- `dltx_get_section(section) → table` — `{ [key] = {name, value, filename} }`; empty table and a log line if missing.
- `dltx_get_filename_of_line(section, key) → string|nil` — file that supplied the key's final value.
- `dltx_is_override(section, key) → bool` — that file's name starts with `mod_` (a DLTX mod file).
- `dltx_print(section, key)` — logs the file name plus the section/line with sources; nil args print more (nil section = whole file).

## ini_file — writing and saving

Writes go to the in-memory ini; nothing touches disk until `save_as` or the object is destroyed with
`save_at_end` set. Writing creates the section if needed.

- `set_readonly(b)` — clear (false) before any `w_*` / `remove_*` call.
- `set_override_names(b)` — must be true to overwrite an existing key; otherwise `w_*` on an existing key asserts.
- `w_string(section, key, value, comment)` — write a string value; `comment` may be "".
- `w_bool(section, key, b, comment)` — writes "on" / "off".
- `w_float(section, key, x, comment)` — write a number.
- `w_s8`, `w_s16`, `w_s32`, `w_s64`, `w_u8`, `w_u16`, `w_u32`, `w_u64` `(section, key, n, comment)` — integer writers by width.
- `w_color(section, key, argb, comment)` — packed color number, written as "r,g,b,a" (0..255).
- `w_fcolor(section, key, fcolor, comment)` — float color.
- `w_fvector2`, `w_fvector3`, `w_fvector4` `(section, key, v, comment)` — vector2 / vector / vector4.
- `remove_line(section, key)` — delete a key (read-only ini asserts).
- `remove_section(section) → bool` — delete a section; false (and a log line) if read-only or empty name.
- `save_as(file) → bool` — write to `file` (full path; becomes the new file name) and invalidate the ini cache.
- `save_at_end(b)` — save automatically when the object is destroyed (only if not read-only).
- `close()` — destroys the C++ object now (saving if `save_at_end`); never use it afterwards, never on `system_ini()`.

## FS — paths

Path aliases come from `fsgame.ltx`: `$game_config$` (gamedata/configs), `$game_scripts$`,
`$game_textures$`, `$game_saves$`, `$logs$`, `$screenshots$`, `$app_data_root$`, `$fs_root$`, ...
Methods taking `full_path` expect an already-resolved path (from `update_path`).

- `path_exist(alias) → bool` — alias is defined.
- `update_path(alias, relative) → string` — resolve alias + relative path to a full path.
- `get_path(alias)`, `append_path(alias, root, add, recursive)` — return the unbound `FS_Path` type; calling them from Lua crashes.
- `rescan_path(alias)` — flag the alias for a rescan on next access (new files on disk become visible).
- `rescan_pathes()` — rescan all flagged paths now.

## FS — files

- `exist(full_path)` / `exist(alias, name) → fs_file|nil` — look up a file in the index (loose or archived).
- `file_length(full_path) → number` — size in bytes, -1 if missing.
- `get_file_age(full_path) → number` — modification time (Unix seconds); 4294967295 if missing.
- `get_file_age_str(full_path) → string` — modification time as `asctime` text.
- `file_copy(src, dst)` — copy, full paths.
- `file_rename(src, dst, overwrite)` — rename/move; pass `overwrite` explicitly (omitted reads false).
- `file_delete(alias, name)` / `file_delete(full_path)` — delete a loose file.
- `dir_delete(full_path, remove_files)` / `dir_delete(alias, name, remove_files)` — delete a folder; `remove_files` 1/0.
- `r_open(alias, name)` / `r_open(full_path) → reader|nil` — open for reading (`reader` API in lua-api/server-entities.md).
- `r_close(reader)` — close a reader from `r_open`; the Lua handle is dead afterwards.
- `w_open(alias, name)` — returns an `IWriter`, which has no Lua binding; unusable from Lua.
- `w_open(name)` — broken: bound to `w_close` by a bad cast; do not call.
- `w_close(writer)` — closes an `IWriter` (no way to obtain one from Lua).

## FS — listing folders

- `file_list_open(alias, flags)` / `file_list_open(alias, folder, flags) → FS_file_list` — names under the folder; wraps NULL (crash on use) if the folder is not indexed.
- `file_list_open_ex(alias, flags, mask) → FS_file_list_ex` — forces a rescan, then lists with comma-separated wildcard `mask` (`"*.ltx,*.xml"`); `alias` must be an alias.
- `FS.FS_ListFiles` (1), `FS.FS_ListFolders` (2), `FS.FS_ClampExt` (4, strip extensions), `FS.FS_RootOnly` (8, no subfolders) — `flags` bits.
- `FS.FS_sort_by_name_up` (0), `_name_down`, `_size_up`, `_size_down`, `_modif_up`, `_modif_down` (5) — `FS_file_list_ex:Sort` modes.

FS_file_list (call `Free()` when done):

- `Size() → number` — entry count.
- `GetAt(i) → string` — entry name, 0-based.
- `Free()` — release the list; the object is dead afterwards.

FS_file_list_ex (owns a copy, no `Free` needed):

- `Size() → number` — entry count.
- `GetAt(i) → FS_item` — entry, 0-based.
- `Sort(mode)` — sort in place by an `FS.FS_sort_by_*` mode.

FS_item:

- `NameShort() → string`, `NameFull() → string` — both return the name relative to the listed alias (identical).
- `Size() → number` — bytes.
- `Modif() → string` — modification time as `asctime` text (ends with a newline).
- `ModifDigitOnly() → string` — modification time as "DD/MM/YYYY HH:MM".

fs_file (returned by `exist`; all read-only):

- `name` (ro, string) — lower-case full path.
- `vfs` (ro, number) — archive index; 4294967295 for a loose file.
- `ptr` (ro, number) — offset inside the archive.
- `size_real`, `size_compressed` (ro, number) — sizes; equal when stored uncompressed.
- `modif` (ro, number) — modification time.

## token, token_list, rtoken_list

`token_list` is a name ↔ id table used by `ini_file:r_token`; `rtoken_list` is a plain string list.

- `token()` — new token; `name` (rw, string) and `id` (rw, number) fields.
- `token_list()` — new empty list.
- `add(name, id)` — append a pair (duplicates are only checked in debug builds).
- `remove(name)` — remove by name.
- `clear()` — remove all.
- `id(name) → number` — id for a name; the name must exist.
- `name(id) → string` — name for an id; the id must exist.
- `rtoken_list()` — new empty string list.
- `add(s)` — append a string.
- `remove(i)` — remove entry at 0-based `i`; out of range is ignored.
- `get(i) → string|nil` — entry at 0-based `i`; nil when out of range.
- `count() → number` — entry count.
- `clear()` — remove all.

## flags16, flags32

Bit sets (16 or 32 bits). Methods mutate self. `or` and `and` are Lua keywords: call them as
`f["or"](f, mask)`.

- `flags16()` / `flags32()` — new, all bits clear.
- `get() → number` — raw bits.
- `zero()` — clear all bits.
- `one()` — set all bits.
- `assign(f)` / `assign(mask)` — copy bits from another flags object or a number.
- `set(mask, b)` — set or clear the bits in `mask`.
- `invert()` / `invert(f)` / `invert(mask)` — flip all bits, self = ~f, or toggle `mask` bits.
- `or(mask)` / `or(f, mask)` — self |= mask, or self = f | mask.
- `and(mask)` / `and(f, mask)` — self &= mask, or self = f & mask.
- `is(mask) → bool` — all bits of `mask` set.
- `is_any(mask) → bool`, `test(mask) → bool` — any bit of `mask` set.
- `equal(f) → bool` / `equal(f, mask) → bool` — same bits (optionally only within `mask`).

## profile_timer

Accumulating CPU-tick timer for profiling script code.

- `profile_timer()` / `profile_timer(other)` — new timer, or a copy.
- `start()` — begin a measurement; nested starts only count the outermost pair.
- `stop()` — end the measurement and add the elapsed ticks.
- `time() → number` — total accumulated time in **microseconds**.
- `t1 + t2`, `t1 < t2`, `tostring(t)` — sum of two timers, compare totals, text form.

## Deeper

- `src/xrServerEntities/script_ini_file_script.cpp:CScriptIniFile::script_register` (and `section_for_each`, `r_line` helpers); `script_ini_file.cpp` (`CScriptIniFile::*` guards).
- `src/xrCore/Xr_ini.cpp` (`CInifile::r_section`, `r_string`, `w_string`, `insert_item`, `save_as`, `DLTX_*`) — fatal-on-missing and write rules.
- `src/xrGame/fs_registrator_script.cpp:fs_registrator::script_register` — FS, FS_file_list(_ex), FS_item, fs_file.
- `src/xrCore/LocatorAPI.cpp` (`CLocatorAPI::file_list_open`, `file_list`, `exist`, `get_path`) — listing and lookup.
- `src/xrServerEntities/script_token_list_script.cpp`, `script_rtoken_list_script.cpp`, `script_flags_script.cpp`, `script_engine_script.cpp` (`profile_timer_script`).

## Maintenance

- Re-scan `CScriptIniFile::script_register` (extended exports sit under `INI_FILE_EXTENDED_EXPORTS`, set in `src/build_config_defines.h`), `fs_registrator::script_register`, `CScriptTokenList`/`CScriptRTokenList`/`CScriptFlags::script_register`, and the `profile_timer` block in `CScriptEngine::script_register`.
- If the `w_open(LPCSTR)` cast in `fs_registrator_script.cpp` is fixed, or `FS_Path`/`IWriter` get bindings, update the FS entries.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff (see lua-api/_overview.md).
