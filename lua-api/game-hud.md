---
domain: lua-api/game-hud
tags: [lua, luabind, lua-api, hud, animation, time]
sources: [src/xrGame/level_script.cpp, src/xrGame/xr_time.h, src/xrGame/xr_time.cpp, src/xrGame/player_hud_script.cpp, src/xrGame/player_hud.h, src/xrGame/player_hud.cpp, src/xrGame/game_cl_single.cpp]
related: [lua-api/_overview.md, lua-api/level.md, lua-api/globals.md, lua-api/ui-game-screens.md, lua-api/files-config.md, flows/animation-callbacks.md, flows/hud-ui-load.md, flows/ui-scaling.md, flows/pda-map-news.md]
updated: 2026-12-08
verified: code
---

# Lua API — game, game.CTime, hud_adjust, player_hud

The `game` namespace mixes game-time access, string translation, first-person HUD animation (hand
motions, blend animations, hand poses), world↔UI projection, prefetching and a few UI helpers.
`game.CTime` is the game-time value class. `hud_adjust` exposes the HUD-offset tuning and hand IK used by
the HUD editor; `get_player_hud()` returns the `player_hud` singleton. HUD calls act on the actor's
first-person hands and assume they exist (a loaded level with the actor); hand indices are 0 = right,
1 = left, 2 = both where noted.

## Game time

- `game.time() → number` — game time in ms, truncated to 32 bits (wraps; use `get_game_time` for dates).
- `game.get_game_time() → CTime` — current game time (ALife clock when ALife runs, else level clock).

## game.CTime

Construct with `game.CTime()` (zero) or `game.CTime(other)`. Supports `<`, `<=`, `>`, `>=`, `==`, `+`, `-`
between CTimes.

- `set(y, mo, d, h, mi, s, ms)` — sets an absolute date-time.
- `setHMS(h, m, s)` / `setHMSms(h, m, s, ms)` — sets a duration (date 1/1/1 plus the time).
- `get(0,0,0,0,0,0,0) → y, mo, d, h, mi, s, ms` — splits into components (pass seven placeholder numbers).
- `add(t)` / `sub(t)` — in-place add/subtract another CTime; `sub` clamps at 0.
- `diffSec(t) → number` — `self - t` in seconds (negative if earlier).
- `dateToString(game.CTime.DateToDay|DateToMonth|DateToYear) → string` — formatted date at that precision.
- `timeToString(game.CTime.TimeToHours|TimeToMinutes|TimeToSeconds|TimeToMilisecs) → string` — formatted time.

## Strings & language

- `game.translate_string(id) → string` — string-table translation; returns the id if missing.
- `game.reload_language()` — reloads string tables for the current language.

## HUD motions (hands)

- `game.play_hud_motion(hand, section, anm, mix_in, speed) → number` — plays a scripted hands animation from an ltx section; returns length in ms (0 if the section is missing).
- `game.stop_hud_motion()` — stops the scripted hands animation.
- `game.hud_motion_allowed() → bool` — false while the held items are busy (pending/bore) or a scripted motion runs.
- `game.set_hud_motion_lock(target, time)` — camera lock amount (0..1) and blend time for scripted motions.
- `game.get_motion_length(section, anm, speed) → number` — motion length in ms; 0 if missing.
- `game.motion_exists(model_path, motion) → bool` — loads the model and checks for a motion.
- `game.list_hand_motions(section) → table` — `{alias = {base, item, speed, base_speed}}` for a hands section.
- `game.get_hand_motion_marks(motion) → table` / `game.set_hand_motion_marks(motion, t)` — motion marks as `{mark_name = {{begin=, ["end"]=}, ...}}`; set replaces all marks.
- `game.set_part_cycle_time(part, fraction, set_time)` — jumps a bone-part's running animation to `fraction` of its length (or to `set_time` if non-zero); part 0 = item + both hands.

## Hand poses

- `game.set_hand_pose(hand, section, anm, accrue, falloff)` — overrides the hand(s) pose from a hands motion; blend in/out speeds.
- `game.force_set_hand_pose(hand, section, anm)` — same, instant and without mixing.
- `game.clear_hand_pose(hand, accrue, falloff)` — removes the pose override.

## HUD blend animations (camera-style .anm layers)

- `game.play_hud_anm(name, part, speed, power, looped, no_restart, pivot_bone)` — plays an additive `.anm` layer on the hands (part 0 = right-hand model, 1 = left-hand model, 2 = both); `pivot_bone` optional.
- `game.stop_hud_anm(name, force)` / `game.stop_all_hud_anms(force)` — stop one / all layers.
- `game.set_hud_anm_time(name, time) → number` — retimes a playing layer to finish in `time` seconds; returns the new speed, 0 if not playing.

## Actor controls

- `game.only_allow_movekeys(bool)` / `game.only_movekeys_allowed() → bool` — block every action except movement.
- `game.set_actor_allow_ladder(bool)` — allow/forbid climbing ladders.
- `game.actor_weapon_lowered() → bool` / `game.actor_lower_weapon(bool)` — weapon safe mode; lowering is a no-op for weapons that cannot be lowered.
- `game.get_actor_alcohol() → number` — actor's alcohol level, 0 without actor.
- `game.set_nv_lumfactor(f)` — night-vision luminance factor passed to the shader.

## World ↔ UI projection

UI coordinates are in the 1024×768 UI space.

- `game.world2ui(pos[, hud, allow_offscreen]) → vector2` — projects a world point; x = -9999 when behind the camera or off-screen (unless allowed).
- `game.world2ui_with_depth(pos[, hud, allow_offscreen]) → vector` — same, z = view distance (negative behind camera).
- `game.world2ui_many(points, hud, allow_offscreen) → table` — array of `vector` results for an array of positions.
- `game.ui2world(ui_pos) → vector, id` — ray-casts from the camera through a UI point (vector2 or vector); returns hit position and object id (65535 if none; zero vector if off-screen).
- `game.ui2world_offscreen(ui_pos) → vector, id` — same, accepts points outside the screen.

## Prefetch & assets

- `game.prefetch_texture(name)` / `game.prefetch_model(name)` — preload a texture / visual.
- `game.model_prefetched(name) → bool` — whether a visual is already loaded.
- `game.get_visual_userdata(visual) → ini_file|nil` — the OGF's embedded userdata as an ini (nil if missing).
- `game.list_lanims() → table` — names of all light/color animations.
- `game.level_names() → table` — array of level names from game.ltx `[levels]`, adjusted by the spawn-overlay level cuts.

## UI & misc

- `game.reload_ui_xml()` — rebuilds HUD UI as on a resolution change.
- `game.get_resolutions() → string` — comma-separated list of supported video modes.
- `game.top_input_receiver() → bool` — true if a dialog currently receives input.
- `game.start_tutorial(name)` / `game.stop_tutorial()` / `game.has_active_tutorial() → bool` — UI sequencer tutorials defined in `ui/game_tutorials.xml` (by node name).
- `game.change_game_news_show_time(news_item_wnd, seconds)` — restarts the fade of a news list item with a new duration.
- `game.update_pda_news_from_uiwindow(news_item_wnd)` — writes an edited news item's caption/text/icon back into the actor's news log.
- `game.open_originals_link()` — opens the official store page in the browser.

## hud_adjust

Live HUD-offset tuning (the HUD editor) and first-person IK. Offsets: `off` 0 = position, 1 = rotation.

- `hud_adjust.enabled(bool)` — turns HUD adjust mode on/off.
- `hud_adjust.set_vector(off, idx, x, y, z)` — sets an adjust offset: idx 0..9 hands offsets (normal, aim, GL, aim_alt, safemode, …), 10/11 fire point / shell point, 12 item object, 20 script UI (rotation in degrees).
- `hud_adjust.set_value(name, v)` — `scope_zoom_factor`, `gl_zoom_factor`, `scope_zoom_factor_alt`, `attach_scale`.
- `hud_adjust.set_hud_offset(type, idx, x, y, z | vector)` — writes the held item's hands offset (`type` 0 pos / 1 rot; idx as in `set_vector`).
- `hud_adjust.get_hud_transform() → matrix` — current hands HUD transform.
- `hud_adjust.remove_hud_model(section)` — drops and reloads the HUD model of a held item with that section.
- `hud_adjust.hands_bone_anim_pos(bone_id) → matrix` — animated bone matrix; ids 0..20 left-hand skeleton, higher right-hand.
- `hud_adjust.set_hand_target_transform(hand, matrix)` — IK target for hand 0/1 (also enables it).
- `hud_adjust.set_hand_target_enabled(hand, bool)` / `hud_adjust.get_hand_target_enabled(hand) → bool` — IK target toggle.
- `hud_adjust.set_arm_ik_enabled(hand, bool)` / `hud_adjust.get_arm_ik_enabled(hand) → bool` — arm IK toggle (set accepts 2 = both).

## player_hud

- `get_player_hud() → player_hud` — the first-person hands singleton (global function).
- `set_hands(section)` — loads an arms model from a section and keeps it as a script override.
- `reset_hands()` — restores the default arms.
- `player_hud()` — constructor; not useful from scripts (use `get_player_hud()`).

## game_difficulty

`game_difficulty.novice`, `stalker`, `veteran`, `master` — values for `level.set_game_difficulty`.

## Deeper

- `src/xrGame/level_script.cpp:CLevel::script_register` — the `game` (incl. `CTime`) and `hud_adjust` modules; HUD helpers (`PlayHudMotion`, `set_hand_pose`, `world2ui_with_depth`, `ui2world`).
- `src/xrGame/xr_time.h` (`xrTime`), `src/xrGame/xr_time.cpp` (`get_time`, `get_time_struct`).
- `src/xrGame/player_hud.cpp` (`player_hud::script_anim_play`, `PlayBlendAnm`, `set_part_cycle_time`, `load_script`).
- `src/xrGame/player_hud_script.cpp:player_hud::script_register`, `src/xrGame/game_cl_single.cpp` (`game_difficulty`).

## Maintenance

- Re-scan the `module(L, "game")` and `module(L, "hud_adjust")` blocks in `src/xrGame/level_script.cpp`, plus `player_hud_script.cpp` and the `game_difficulty` export in `game_cl_single.cpp`.
- Regenerate with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff against this file (see lua-api/_overview.md).
