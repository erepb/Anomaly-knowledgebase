---
domain: lua-api/ui-game-screens
tags: [lua, luabind, lua-api, ui, hud, pda, tasks, dialogs]
sources: [src/xrGame/UIGameCustom_script.cpp, src/xrGame/UIGameCustom.h, src/xrGame/UIGameCustom.cpp, src/xrGame/ui/UIActorMenu_script.cpp, src/xrGame/ui/UIActorMenu.h, src/xrGame/ui/UIActorMenuInventory.cpp, src/xrGame/ui/UIPdaWnd.h, src/xrGame/ui/UIPdaWnd.cpp, src/xrGame/ui/UIMainIngameWnd.h, src/xrGame/ui/UIHudStatesWnd.h, src/xrGame/ui/UIHudStatesWnd.cpp, src/xrGame/UIZoneMap.h, src/xrGame/ui/UIMap.h, src/xrGame/ui/UIWindow_script.cpp, src/xrGame/ui/UIMMShniaga.h, src/xrGame/ui_export_script.cpp, src/xrGame/MainMenu.h, src/xrGame/ui/UIOptionsManagerScript.cpp, src/xrGame/ui/UIOptionsManager.cpp, src/xrGame/GameTask_script.cpp, src/xrGame/GameTask.h, src/xrGame/GameTask.cpp, src/xrGame/GameTaskDefs.h, src/xrGame/PhraseDialog_script.cpp, src/xrGame/PhraseDialog.h, src/xrGame/PhraseDialog.cpp, src/xrGame/PhraseScript.h, gamedata/scripts/lua_help_ex.script]
related: [lua-api/_overview.md, lua-api/ui-windows.md, lua-api/globals.md, lua-api/game-object-actor-social.md, lua-api/multiplayer-legacy.md, flows/hud-ui-load.md, flows/gameplay-ui-screens.md, flows/actor-menu-inventory-ui.md, flows/pda-map-news.md, flows/pda-tabs.md, flows/tasks.md, flows/task-system-lua.md, flows/dialog-trade.md, flows/dialog-system-lua.md, flows/options-runtime.md, flows/ui-news-tips.md]
updated: 2026-12-08
verified: code
---

# Lua API — engine UI screens, HUD, tasks & dialogs

Engine-owned screens and HUD parts that scripts reach, plus the task and dialog objects the UI shows.
Entry points: `get_hud()` → `CUIGameCustom` (in-game HUD/dialog holder, nil while no HUD exists), the `ActorMenu` namespace (actor menu, PDA, main HUD window, messages window), and
`main_menu.get_main_menu()` → `CMainMenu`. These objects are singletons owned by the engine: the exported
constructors (`CUIActorMenu()`, `CUIPdaWnd()`, `CUIMainIngameWnd()`, …) only exist for luabind and do not
create a usable screen — always fetch the live instance. All inherit `CUIWindow` (`lua-api/ui-windows.md`).
Tasks are created with `CGameTask()` and handed to `db.actor:give_task(...)`; dialog phrases are built in
a dialog XML `<init_func>` (game_object task/dialog calls: `lua-api/game-object-actor-social.md`).

## HUD: get_hud() / CUIGameCustom

- `AddCustomStatic(id, single_instance) → StaticDrawableWrapper` — show the `ui_custom_msgs.xml` static `id` on the HUD (its `ttl` attribute sets expiry); with `single_instance` returns the existing one.
- `GetCustomStatic(id) → StaticDrawableWrapper` — the shown static `id`, nil if none.
- `RemoveCustomStatic(id)` — remove it.
- `StaticDrawableWrapper.m_endTime` (rw, number) — expiry in `Device.fTimeGlobal` seconds; -1 = never.
- `StaticDrawableWrapper:wnd() → CUIStatic` — the static (set text via `wnd():TextControl():SetText(...)`).
- `GetWindow() → CUIWindow` — root HUD window; attach custom HUD children here.
- `AddDialogToRender(wnd)` / `RemoveDialogToRender(wnd)` — draw/stop drawing a non-modal window on the HUD (`CDialogHolder`).
- `HideActorMenu()` — close the actor menu if open, then call `actor_menu_inventory.CUIActorMenu_OnHideActorMenu`.
- `UpdateActorMenu()` — if the actor menu is open, refresh the actor's lists and the selected cell.
- `CurrentItemAtCell() → game_object` — item under the actor-menu selection; nil if the cell has no item (no check for "no cell selected").
- `HidePdaMenu()` — no-op (body commented out).
- `show_messages()` / `hide_messages()` — show/hide the news/messages window.
- `TalkMenuSetVisible(bool)` — show/hide the talk (dialog) window in single-player.
- `enable_fake_indicators(bool)` — switch the HUD zone-hazard indicators to script-driven values.
- `update_fake_indicators(type, power)` — set a fake indicator: type 0 radiation, 1 fire, 2 acid, 3 psi; power is the hit power before the actor's protections.

## Actor menu: ActorMenu namespace & CUIActorMenu

- `ActorMenu.get_actor_menu() → CUIActorMenu` — the inventory/trade/loot/upgrade window.
- `ActorMenu.get_menu_mode() → number` — current mode: 0 undefined (closed), 1 inventory, 2 trade, 3 upgrade, 4 dead-body/box search.
- `ActorMenu.get_pda_menu() → CUIPdaWnd` — the PDA.
- `ActorMenu.get_maingame() → CUIMainIngameWnd` — main HUD window.
- `ActorMenu.get_messages_menu() → CUIMessagesWindow` — news/messages window.
- `IsShown() → bool` / `ShowDialog(hide_indicators)` / `HideDialog()` — state / open / close (actor menu and PDA).
- `get_drag_item() → game_object` — currently selected/dragged item, nil if none.
- `ToSlot(item, force_place, slot) → bool` — move an item from the actor's bag into `slot`; false if the item is not in the bag.
- `ToBelt(item, use_cursor_pos) → bool` — move an item from the bag to the belt; false if not in the bag.
- `highlight_section_in_slot(section, list_type, slot)` — highlight cells holding `section` in the `EDDListType` list (`slot` used for `iActorSlot`).
- `highlight_for_each_in_slot(func, list_type, slot)` — highlight cells for which `func(item_obj)` returns true.
- `refresh_current_cell_item()` — rebuild the selected cell's stack in the actor bag.
- `EDDListType` — `iActorBag`, `iActorBelt`, `iActorSlot`, `iActorTrade`, `iDeadBodyBag`, `iInvalid`, `iPartnerTrade`, `iPartnerTradeBag`, `iQuickSlot`, `iTrashSlot` (drag-drop list ids).

## PDA: CUIPdaWnd

- `GetActiveSection() → string` — active tab section (`""` if none).
- `SetActiveSubdialog(section)` — switch tab: `eptTasks`/`eptRanking`/`eptLogs` are engine windows, others come from `pda.set_active_subdialog(section)`.
- `SetActiveDialog(wnd)` / `GetActiveDialog() → CUIWindow` — set/get the shown sub-window directly (no tab sync).
- `GetTabControl() → CUITabControl` — the PDA tab strip.
- `RebuildTabs()` — resync dynamic tabs from `pda_dynamic_tabs.build_extra_tabs`; not for mod code (registry calls it).
- `SetPdaXml(file)` / `GetPdaXml() → string` — swap the PDA layout XML and rebuild the window.

## Main HUD window: CUIMainIngameWnd & parts

- `UIStaticDiskIO` (ro, CUIStatic) — disk-activity icon.
- `UIStaticQuickHelp` (ro, CUITextWnd) — quick-help text.
- `UIMotionIcon` (ro, CUIMotionIcon) — stance/movement icon (no extra methods).
- `UIZoneMap` (ro, CUIZoneMap) — HUD minimap.
- `m_ui_hud_states` (ro, CUIHudStatesWnd) — health/stamina/ammo block.
- `m_ind_bleeding`, `m_ind_radiation`, `m_ind_starvation`, `m_ind_weapon_broken`, `m_ind_helmet_broken`, `m_ind_outfit_broken`, `m_ind_overweight` (ro, CUIStatic) — status indicators.
- `m_ind_boost_psy`, `m_ind_boost_radia`, `m_ind_boost_chem`, `m_ind_boost_wound`, `m_ind_boost_weight`, `m_ind_boost_health`, `m_ind_boost_power`, `m_ind_boost_rad` (ro, CUIStatic) — booster indicators.
- `m_QuickSlotText1` … `m_QuickSlotText4` (ro, CUITextWnd) — quick-slot key labels.
- `GetQuickSlotIcons() → table` — 1-based array of the quick-slot icon `CUIStatic`s.
- `CUIZoneMap.disabled` (rw, bool) — stop updating and drawing the HUD minimap.
- `CUIZoneMap.visible` (ro, bool) — minimap visibility.
- `CUIZoneMap:MapFrame() → CUIWindow` / `Background() → CUIStatic` — clip frame / background static.
- `CUIHudStatesWnd`: `m_back`, `m_ui_weapon_icon`, `m_radia_damage` (ro, CUIStatic) — background, weapon icon, radiation-damage static.
- `CUIHudStatesWnd`: `m_ui_weapon_cur_ammo`, `m_ui_weapon_fmj_ammo`, `m_ui_weapon_ap_ammo`, `m_ui_weapon_third_ammo`, `m_fire_mode`, `m_ui_grenade` (ro, CUITextWnd) — ammo/fire-mode/grenade texts.
- `CUIHudStatesWnd`: `m_ui_weapon_ammo_color_active`, `m_ui_weapon_ammo_color_inactive` (ro, number) — ammo text colors.
- `CUIHudStatesWnd`: `m_ui_health_bar`, `m_ui_stamina_bar`, `m_ui_psy_bar` (ro, CUIProgressBar) — status bars.
- `CUIHudStatesWnd`: `m_ui_health_bar_show`, `m_ui_stamina_bar_show`, `m_ui_psy_bar_show` (rw, bool) — whether each bar is shown.
- `CUIMessagesWindow()` — news/messages window class (no extra methods; toggle via `get_hud():show_messages()`).

## Standalone minimap: CUIMiniMapWidget

A script-created map widget with its own spot pool (`CUIMiniMapWidget()`, attach to a window, then `init`).

- `init(level_name) → bool` / `init(level_name, shader) → bool` — build the map (`""` = current level), optional shader for all quads; false if the level has no map.
- `has_map() → bool` — init succeeded.
- `map_texture() → string` / `set_map_texture(tex)` — level map texture in use / override (`""` restores).
- `set_zoom_span(meters)` — metres of world covered by the widget height.
- `set_active_point(pos) → bool` — centre on a world position; false if clamped to level bounds.
- `set_heading(radians)` / `set_rotate(bool)` — map rotation, used while rotate is on (else north-up).
- `set_texture_color(color)` — tint of the level and world map.
- `set_update_interval(ms)` — spot rebuild period; 0 = every frame.
- `local_of(pos) → vector2` — widget-local position of a world point (zero before init).
- `spot_at(x, y) → number` — object id of the spot under a widget-local point, 65535 if none.
- `spot_count() → number` / `pointer_count() → number` — spots / off-screen pointers currently drawn.
- `set_global_visible(bool)` / `set_global_texture(tex)` — draw the world map underneath / its texture (`""` restores).
- `set_spot_shader(shader)` — shader for spots and pointers (`""` = init shader).
- `set_spot_texture(spot_type, tex, w, h)` — replace a spot type's icon (screen units).
- `set_spot_height_textures(spot_type, above, below)` — icons when the spot is above/below the actor.
- `clear_spot_textures()` — drop all spot icon overrides.
- `set_spot_scale(scale)` — multiplier on every spot size.
- `set_spot_color(id, color)` — tint one object's spot and pointer; 0 restores.
- `set_spot_type_visible(spot_type, bool)` / `clear_spot_type_filter()` — hide/show a spot type / reset.
- `set_pointers_visible(bool)` — draw pointers for off-screen spots.
- `set_pointer_type(spot_type, bool)` / `clear_pointer_types()` — opt spot types into pointers (none by default) / reset.
- `set_pointer_target(id)` / `clear_pointer_target()` — one object keeps a pointer even from another level.
- `set_pointer_scale(scale)` — pointer size multiplier; 0 uses the spot scale.
- `set_pointer_texture(tex, x, y, w, h)` / `set_pointer_texture(spot_type, tex, x, y, w, h)` — pointer art (rect in texture pixels) for all / one type.
- `clear_pointer_texture()` — drop pointer art overrides.

## Binocular overlay: CUIBinocularsVision ‡

- `CUIBinocularsVision(lt, rt, lb, rb, frame_size)` ‡ — target-marking overlay with four corner textures and corner size (vector2).
- `CUIBinocularsVision(section)` ‡ — default corners, speed/color/sounds from `vis_frame_speed`, `vis_frame_color`, `found_snd`, `catch_snd` of an ini section.
- `SetFrameColor(color)` ‡ / `SetSpeed(speed)` ‡ — frame color / frame animation speed.
- `SetRelationColors(friend, neutral, enemy)` ‡ — frame colors per relation.
- `SetFoundSound(path)` ‡ / `SetCatchSound(path)` ‡ — sounds on target found / caught.

## Main menu: main_menu, CMainMenu, CUIMMShniaga

- `main_menu.get_main_menu() → CMainMenu` — the main-menu object (also a dialog holder).
- `CMainMenu:GetPlayerName() → string` — always `"Stalker"` (profile lookup removed).
- `CMainMenu:GetGSVer() → string` — always `""` (GameSpy removed).
- `CMainMenu:ValidateCDKey() → bool` — CD-key check; shows an error dialog when invalid (MP leftover).
- `CMainMenu:GetCDKey() → string` — CD key from the registry (MP leftover).
- `CMainMenu:GetPatchProgress() → Patch_Dawnload_Progress` / `CancelDownload()` — patch download state / stop flag (MP leftover).
- `CMainMenu:GetDemoInfo(file) → demo_info` — MP demo header (`lua-api/multiplayer-legacy.md`).
- `CUIMMShniaga` — main-menu animated button column (built with `CScriptXmlInit:InitMMShniaga`).
- `CUIMMShniaga.epi_main`, `epi_new_game`, `epi_new_network_game` — page ids.
- `SetPage(page_id, xml_file, xml_path)` — load a page's buttons from XML.
- `ShowPage(page_id)` — switch the visible page.
- `SetVisibleMagnifier(bool)` — show/hide the highlight magnifier.

## Options: COptionsManager

`COptionsManager()` drives options widgets bound to console variables; groups are the option-group names
the options XML assigns to its items.

- `SaveBackupValues(group)` — remember the group's current values for undo.
- `SetCurrentValues(group)` — reload the group's widgets from their console variables.
- `SaveValues(group)` — write changed widget values to their console variables.
- `UndoGroup(group)` — restore changed values from the backup.
- `OptionsPostAccept()` — run pending `vid_restart` / `snd_restart` and clear the flags.
- `SendMessage2Group(group, message)` — send a string message to every item of the group.
- `NeedSystemRestart() → bool` / `NeedVidRestart() → bool` — a changed option requires a game / video restart.
- `GetRendererName(index) → string` — renderer token name at `index`, `""` past the end.
- Unknown group names assert (`invalid group name`).

## Tasks: CGameTask & task enum

- `CGameTask()` — new task object; fill it, then `db.actor:give_task(task, time, check_existing, timer)` (the actor takes ownership).
- `set_id(id)` / `get_id() → string` — task id.
- `set_title(str)` / `get_title() → string` — title.
- `set_description(str)` — description.
- `set_priority(n)` / `get_priority() → number` — list priority.
- `set_type(task.storyline|task.additional)` / `get_type() → number` — task type.
- `set_icon_name(tex)` / `get_icon_name() → string` — icon texture.
- `set_map_location(spot_type)` / `get_map_location() → string` — map-spot type for the target.
- `set_map_object_id(id)` / `get_map_object_id() → number` — object the spot is attached to (65535 = none).
- `set_map_hint(str)` — map-spot hint text.
- `create_map_location(on_load)` — create the spot from location + object id; no-op if either is unset.
- `remove_map_locations(notify)` — clear location/object id; removes the spot unless `notify`.
- `change_map_location(spot_type, object_id)` — replace the spot and set the task back to in progress.
- `add_complete_info(info)` / `add_fail_info(info)` — task completes / fails when the actor has ALL listed infos.
- `add_complete_func(name)` / `add_fail_func(name)` — `"module.func"` called with the task id; completes/fails when all return true.
- `add_on_complete_info(info)` / `add_on_fail_info(info)` — infos given to the actor on complete / fail.
- `add_on_complete_func(name)` / `add_on_fail_func(name)` — functions called on complete / fail.
- `task.fail` (0), `task.in_progress` (1), `task.completed` (2), `task.task_dummy` (65535) — task states.
- `task.storyline` (0), `task.additional` (1) — task types.

## Dialogs: CPhraseDialog, CPhrase, CPhraseScript

A dialog whose XML has no `<phrase_list>` calls its `<init_func>` with a `CPhraseDialog` to build the
phrase graph from Lua. Function names are `"module.func"` strings resolved when the dialog runs.

- `CPhraseDialog:AddPhrase(text, phrase_id, prev_phrase_id, goodwill_level) → CPhrase` — add a phrase and link it after `prev_phrase_id` (`""` = start); an existing id only gets the link and returns nil.
- `CPhrase:GetPhraseScript() → CPhraseScript` — the phrase's conditions/actions.
- `CPhraseScript:AddPrecondition(func)` — phrase available only if `func` returns true.
- `CPhraseScript:AddAction(func)` — `func` runs when the phrase is said.
- `CPhraseScript:AddHasInfo(info)` / `AddDontHasInfo(info)` — available only if the actor has / lacks `info`.
- `CPhraseScript:AddGiveInfo(info)` / `AddDisableInfo(info)` — give / remove the actor's `info` when said.
- `CPhraseScript:SetScriptText(func)` — `func` returns the phrase text at runtime.

## Deeper

- `src/xrGame/UIGameCustom_script.cpp:CUIGameCustom::script_register` and `src/xrGame/UIGameCustom.cpp` (`AddCustomStatic`, `HideActorMenu`, `update_fake_indicators`).
- `src/xrGame/ui/UIActorMenu_script.cpp:CUIActorMenu::script_register` — actor menu, PDA, main HUD window, minimap widget, `ActorMenu` namespace; `src/xrGame/ui/UIActorMenuInventory.cpp` (`CUIActorMenu::ToSlotScript`, `ToBeltScript`).
- `src/xrGame/ui/UIPdaWnd.cpp` (`CUIPdaWnd::SetActiveSubdialog`, `RebuildExtraTabs`).
- `src/xrGame/ui/UIMap.h:CUIMiniMapWidget`; `src/xrGame/ui/UIHudStatesWnd.cpp:CUIHudStatesWnd::FakeUpdateIndicatorType`.
- `src/xrGame/ui_export_script.cpp:UIRegistrator::script_register` — `CMainMenu`, `main_menu`, `CGameFont`.
- `src/xrGame/ui/UIOptionsManager.cpp` — group operations behind `COptionsManager`.
- `src/xrGame/GameTask.cpp` (`CGameTask::UpdateState`, `CommitScriptHelperContents`) — how complete/fail conditions are evaluated.
- `src/xrGame/PhraseDialog.cpp` (`CPhraseDialog::load_shared`, `AddPhrase`) and `src/xrGame/PhraseScript.cpp` — dialog graph and phrase script helper.
- `CUIBinocularsVision` ‡: `src/xrGame/ui/UIBinocularsVision_script.cpp` on `origin/all-in-one-vs2022-wpo`.

## Maintenance

- Re-scan `UIGameCustom_script.cpp`, `ui/UIActorMenu_script.cpp`, `ui_export_script.cpp`, `ui/UIOptionsManagerScript.cpp`, `GameTask_script.cpp`, `PhraseDialog_script.cpp`, and the `CUIMMShniaga` block in `ui/UIWindow_script.cpp`.
- Check `EMenuMode` in `ui/UIActorMenu.h` and `ETaskState`/`ETaskType` in `GameTaskDefs.h` when the numeric lists above might drift.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff (see `lua-api/_overview.md`); drop `‡` once the local branch contains upstream past `6082a1450`.
