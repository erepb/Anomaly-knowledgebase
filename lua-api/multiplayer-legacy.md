---
domain: lua-api/multiplayer-legacy
tags: [lua, luabind, lua-api, ui, multiplayer]
sources: [src/xrGame/account_manager_script.cpp, src/xrGame/login_manager_script.cpp, src/xrGame/profile_data_types_script.cpp, src/xrGame/profile_store_script.cpp, src/xrGame/DemoInfo.cpp, src/xrGame/ui/UIListBox_script.cpp, src/xrGame/ui/UIMapInfo_script.cpp, src/xrGame/ui_export_script.cpp, src/xrGame/ScriptXMLInit.cpp, src/xrGame/MainMenu.cpp]
related: [lua-api/_overview.md, lua-api/ui-windows.md, lua-api/ui-game-screens.md, flows/game-modes.md]
updated: 2026-12-08
verified: code
---

# Lua API — multiplayer / GameSpy leftovers

Classes still registered from the Call of Pripyat multiplayer, GameSpy login/profile and demo-playback
code. They are irrelevant to Anomaly, which is single-player only: the GameSpy backend is removed, the
`CMainMenu` getters for the login/account/profile managers are commented out (no Lua path to an
instance), and the MP widgets are only reachable through the `CScriptXmlInit` MP `Init*` calls of the
vanilla MP menus. Listed so an agent recognises the names and skips them.

## Classes

- `account_manager` — GameSpy account ops: `suggest_unique_nicks`, `stop_suggest_unique_nicks`, `get_suggested_unicks`, `create_profile`, `delete_profile`, `is_get_account_profiles_active`, `get_account_profiles`, `stop_fetching_account_profiles`, `get_found_profiles`, `verify_unique_nick`, `verify_email`, `verify_password`, `get_verify_error_descr`, `is_email_searching_active`, `search_for_email`, `stop_searching_email`.
- `login_manager` — GameSpy login and registry-stored credentials: `login`, `stop_login`, `login_offline`, `logout`, `set_unique_nick`, `stop_setting_unique_nick`, `save_email_to_registry`, `get_email_from_registry`, `save_password_to_registry`, `get_password_from_registry`, `save_remember_me_to_registry`, `get_remember_me_from_registry`, `save_nick_to_registry`, `get_nick_from_registry`, `get_current_profile`, `forgot_password`.
- `profile` — logged-in profile: `unique_nick`, `online`.
- `profile_store` — MP awards/best-score store: `load_current_profile`, `stop_loading`, `get_awards`, `get_best_scores`; consts `at_award_massacre`, `at_awards_count`, `bst_kills_in_row`, `bst_kinife_kills_in_row`, `bst_backstabs_in_row`, `bst_head_shots_in_row`, `bst_eye_kills_in_row`, `bst_bleed_kills_in_row`, `bst_explosive_kills_in_row`, `bst_score_types_count`.
- `award_data` — one award: `m_count`, `m_last_reward_date` (ro).
- `award_pair_t` — award map entry: `first`, `second` (ro).
- `best_scores_pair_t` — best-score map entry: `first`, `second` (ro).
- `CServerList` — server browser widget (`CScriptXmlInit:InitServerList`): ctor, `SetConnectionErrCb`, `ConnectToSelected`, `SetFilters`, `SetPlayerName`, `RefreshList`, `RefreshQuick`, `ShowServerInfo`, `NetRadioChanged`, `SetSortFunc`; consts `ece_unique_nick_not_registred`, `ece_unique_nick_expired`.
- `SServerFilters` — server-list filter flags (rw bool): ctor, `empty`, `full`, `with_pass`, `without_pass`, `without_ff`, `listen_servers`.
- `connect_error_cb` — Lua callback holder for `CServerList` connect errors: ctor `()` / `(object, function)`, `bind`, `clear`.
- `CUIMapList` — MP map-rotation editor widget (`InitMapList`): ctor, `SetWeatherSelector`, `SetModeSelector`, `OnModeChange`, `LoadMapList`, `SaveMapList`, `GetCommandLine`, `SetServerParams`, `GetCurGameType`, `StartDedicatedServer`, `SetMapPic`, `SetMapInfo`, `ClearList`, `IsEmpty`.
- `CUIMapInfo` — MP map description panel (`InitMapInfo`): ctor, `Init` (pos, size), `InitMap` (map name, version).
- `GAME_TYPE` — MP game-type ids: `GAME_UNKNOWN`, `eGameIDDeathmatch`, `eGameIDTeamDeathmatch`, `eGameIDArtefactHunt`, `eGameIDCaptureTheArtefact`.
- `Patch_Dawnload_Progress` — patch-download state from `CMainMenu:GetPatchProgress()`: `GetInProgress`, `GetStatus`, `GetFlieName`, `GetProgress`.
- `demo_info` — MP demo header from `CMainMenu:GetDemoInfo(file)`: `get_map_name`, `get_map_version`, `get_game_type`, `get_game_score`, `get_author_name`, `get_players_count`, `get_player`.
- `demo_player_info` — one player of a demo (`demo_info:get_player(i)`): `get_name`, `get_frags`, `get_deaths`, `get_artefacts`, `get_spots`, `get_team`, `get_rank`.
- Related MP widget builders on `CScriptXmlInit`: `InitServerList`, `InitMapList`, `InitMapInfo`, `InitCDkey`, `InitMPPlayerName` (`lua-api/ui-windows.md`); MP stubs on `CMainMenu` are in `lua-api/ui-game-screens.md`.

## Deeper

- `src/xrGame/account_manager_script.cpp`, `login_manager_script.cpp`, `profile_store_script.cpp`, `profile_data_types_script.cpp` — GameSpy classes (C++ namespace `gamespy_gp` / `gamespy_profile`, Lua names global).
- `src/xrGame/DemoInfo.cpp` (`demo_info::script_register`, `demo_player_info::script_register`).
- `src/xrGame/ui/UIListBox_script.cpp:CUIListBox::script_register` — `CServerList`, `SServerFilters`, `connect_error_cb`, `CUIMapList`, `GAME_TYPE`; `src/xrGame/ui/UIMapInfo_script.cpp`.
- `src/xrGame/ui_export_script.cpp` — `Patch_Dawnload_Progress`, commented-out `GetLoginMngr`/`GetAccountMngr`/`GetProfileStore`.

## Maintenance

- These registrations rarely change; on regeneration with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see `lua-api/_overview.md`) only check that no class was added or removed from the files above.
- If a modded-exes change ever re-exposes a manager getter on `CMainMenu`, move that class out of this file.
