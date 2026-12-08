---
domain: lua-api/server-entities
tags: [lua, luabind, lua-api, alife, server, net, save]
sources: [src/xrServerEntities/xrServer_Objects_script.cpp, src/xrServerEntities/xrServer_Objects_script2.cpp, src/xrServerEntities/xrServer_Objects_ALife_script.cpp, src/xrServerEntities/xrServer_Objects_ALife_script2.cpp, src/xrServerEntities/xrServer_Objects_ALife_script3.cpp, src/xrServerEntities/xrServer_Objects_ALife_Items_script.cpp, src/xrServerEntities/xrServer_Objects_ALife_Items_script2.cpp, src/xrServerEntities/xrServer_Objects_ALife_Items_script3.cpp, src/xrServerEntities/xrServer_Objects_ALife_Monsters_script.cpp, src/xrServerEntities/xrServer_Objects_ALife_Monsters_script2.cpp, src/xrServerEntities/xrServer_Objects_ALife_Monsters_script4.cpp, src/xrServerEntities/xrserver_objects_alife_monsters_script3.cpp, src/xrServerEntities/xrServer_Objects_Alife_Smartcovers_script.cpp, src/xrServerEntities/xrServer_script_macroses.h, src/xrServerEntities/object_factory_script.cpp, src/xrServerEntities/script_net_packet_script.cpp, src/xrServerEntities/script_reader_script.cpp, src/xrGame/alife_online_offline_group.cpp]
related: [lua-api/_overview.md, lua-api/alife.md, lua-api/engine-classes.md, engine/server-entities.md, flows/alife-online-offline.md, flows/se-stalker.md, flows/se-others.md, flows/scripted-squad.md, flows/save-load.md, flows/binder-architecture.md]
updated: 2026-12-08
verified: code
---

# Lua API — server entities (cse_*), net_packet, reader, object factory

Server objects are the persistent ALife records of every game object. Scripts get them from
`alife():object(id)`, `alife():create(...)`, `alife():story_object(sid)`, `alife():actor()`, or as `self` in
an `se_*` script class (`class "se_stalker" (cse_alife_human_stalker)`, registered through
`object_factory`). A `cse_*` object is the offline/serialised state: writing fields of an online object
does not update the client object. `net_packet` / `reader` are the binary streams of `STATE_Read/Write`,
binder `save/load` and `net_Export/Import`.

## Class hierarchy

Derived classes inherit every member of their bases (luabind multiple inheritance).

- `cpure_server_object` ← `ipure_server_object` ← `ipure_alife_load_save_object` ← (`ipure_alife_load_object`, `ipure_alife_save_object`)
- `cse_abstract` ← `cpure_server_object`
  - `cse_spectator`, `cse_temporary`, `cse_alife_graph_point` ← `cse_abstract`
  - `cse_alife_object_climable` ← (`cse_shape`, `cse_abstract`)
  - `CSE_AbstractVisual` ← (`cse_visual`, `cse_abstract`)
  - `cse_alife_object` ← `cse_abstract`
    - `cse_alife_dynamic_object` ← `cse_alife_object`
      - `cse_alife_space_restrictor` ← (`cse_alife_dynamic_object`, `cse_shape`)
        - `cse_alife_level_changer`, `cse_alife_team_base_zone` ← `cse_alife_space_restrictor`
        - `cse_alife_smart_zone` ← (`cse_alife_space_restrictor`, `cse_alife_schedulable`)
      - `cse_custom_zone` ← (`cse_alife_dynamic_object`, `cse_shape`)
        - `cse_anomalous_zone` ← `cse_custom_zone`; `cse_zone_visual` ← (`cse_anomalous_zone`, `cse_visual`)
        - `cse_torrid_zone` ← (`cse_custom_zone`, `cse_motion`)
      - `cse_smart_cover` ← `cse_alife_dynamic_object`
      - `cse_alife_online_offline_group` ← (`cse_alife_dynamic_object`, `cse_alife_schedulable`) — squads
      - `cse_alife_dynamic_object_visual` ← (`cse_alife_dynamic_object`, `cse_visual`)
        - `cse_alife_inventory_box`, `cse_alife_object_breakable`, `cse_alife_mounted_weapon`, `cse_alife_object_projector` ← `cse_alife_dynamic_object_visual`
        - `cse_alife_ph_skeleton_object`, `cse_alife_car`, `cse_alife_stmgun`, `cse_alife_object_hanging_lamp`, `cse_alife_object_physic` ← (`cse_alife_dynamic_object_visual`, `cse_ph_skeleton`)
        - `cse_alife_helicopter` ← (`cse_alife_dynamic_object_visual`, `cse_motion`, `cse_ph_skeleton`)
        - `cse_alife_trader` ← (`cse_alife_dynamic_object_visual`, `cse_alife_trader_abstract`)
        - `cse_alife_item` ← (`cse_alife_dynamic_object_visual`, `cse_alife_inventory_item`)
          - `cse_alife_item_torch`, `_ammo`, `_detector`, `_artefact`, `_pda`, `_document`, `_grenade`, `_explosive`, `_bolt`, `_custom_outfit`, `_helmet` ← `cse_alife_item`
          - `cse_alife_item_weapon` ← `cse_alife_item`
            - `cse_alife_item_weapon_shotgun`, `cse_alife_item_weapon_auto_shotgun`, `cse_alife_item_weapon_magazined` ← `cse_alife_item_weapon`
            - `cse_alife_item_weapon_magazined_w_gl` ← `cse_alife_item_weapon_magazined`
        - `cse_alife_creature_abstract` ← `cse_alife_dynamic_object_visual`
          - `cse_alife_creature_crow`, `cse_alife_creature_phantom` ← `cse_alife_creature_abstract`
          - `cse_alife_creature_actor` ← (`cse_alife_creature_abstract`, `cse_alife_trader_abstract`, `cse_ph_skeleton`)
          - `cse_alife_monster_abstract` ← (`cse_alife_creature_abstract`, `cse_alife_schedulable`)
            - `cse_alife_monster_zombie` ← `cse_alife_monster_abstract`
            - `cse_alife_monster_rat` ← (`cse_alife_monster_abstract`, `cse_alife_inventory_item`)
            - `cse_alife_monster_base` ← (`cse_alife_monster_abstract`, `cse_ph_skeleton`); `cse_alife_psydog_phantom` ← `cse_alife_monster_base`
            - `cse_alife_human_abstract` ← (`cse_alife_trader_abstract`, `cse_alife_monster_abstract`)
              - `cse_alife_human_stalker` ← (`cse_alife_human_abstract`, `cse_ph_skeleton`)
- Mix-in bases with no base of their own: `cse_shape`, `cse_visual`, `cse_motion`, `cse_ph_skeleton`, `cse_alife_inventory_item`, `cse_alife_trader_abstract`, `cse_alife_group_abstract`; `cse_alife_schedulable` ← `ipure_schedulable_object`.

## Classes with no members of their own

- Interfaces / mix-ins: `ipure_alife_load_object`, `ipure_alife_save_object`, `ipure_alife_load_save_object`, `ipure_server_object`, `cpure_server_object`, `ipure_schedulable_object`, `cse_alife_schedulable`, `cse_alife_group_abstract`, `cse_shape`, `cse_motion`, `cse_ph_skeleton` — type plumbing only.
- Concrete classes (only constructor + inherited/overridable members): `cse_spectator`, `cse_temporary`, `cse_alife_graph_point`, `cse_alife_object_climable`, `cse_alife_dynamic_object`, `cse_alife_dynamic_object_visual`, `cse_alife_ph_skeleton_object`, `cse_alife_space_restrictor`, `cse_alife_inventory_box`, `cse_alife_object_projector`, `cse_alife_helicopter`, `cse_alife_car`, `cse_alife_object_breakable`, `cse_alife_mounted_weapon`, `cse_alife_team_base_zone`, `cse_alife_object_hanging_lamp`, `cse_alife_smart_zone`, `cse_alife_trader`, `cse_custom_zone`, `cse_anomalous_zone`, `cse_torrid_zone`, `cse_zone_visual`, `cse_alife_creature_crow`, `cse_alife_creature_phantom`, `cse_alife_creature_actor`, `cse_alife_monster_rat`, `cse_alife_monster_zombie`, `cse_alife_monster_base`, `cse_alife_human_stalker`, `cse_alife_psydog_phantom`, `cse_alife_item` and all `cse_alife_item_*` except `cse_alife_item_weapon`.

## Constructors & script-overridable virtuals

Every class registered through the `luabind_class_*` macros (all concrete `cse_*` classes above, plus
`cse_alife_object`, `cse_alife_creature_abstract`, `cse_alife_monster_abstract`, `cse_alife_human_abstract`,
`CSE_AbstractVisual`) gets a `(section)` constructor and a tiered set of virtuals that an `se_*` Lua
subclass may override (call the base as `cse_x.method(self, ...)`) and any instance may call.

- `cse_xxx(section)` — constructor; used from a script class `__init(self, section)`, never called directly to spawn (use `alife():create`).
- All tiers: `STATE_Write(packet)` / `STATE_Read(packet, size)` — save/load the spawn state; `init()` → cse_abstract.
- ALife tier (from `cse_alife_object`): `can_switch_online()` / `can_switch_offline()` / `interactive()` / `used_ai_locations()` / `can_save()` → bool.
- Dynamic tier (from `cse_alife_dynamic_object`): `on_spawn()`, `on_before_register()`, `on_register()`, `on_unregister()`, `switch_online()`, `switch_offline()`, `keep_saved_data_anyway()` → bool.
- Items (`cse_alife_item*`): `bfUseful()` → bool.
- Creatures (`cse_alife_creature_*`, actor): `g_team()` / `g_squad()` / `g_group()` → number; `on_death(killer_se)`.
- Monsters (`cse_alife_monster_*`, `cse_alife_human_*`, psydog phantom): `update()` — offline tick.
- Smart zone (`cse_alife_smart_zone`): `update()`, `smart_touch(se_monster)`, `enabled(se_monster)` → bool, `suitable(se_monster)` → number, `register_npc(se_monster)`, `unregister_npc(se_monster)`, `task(se_monster)` → CALifeSmartTerrainTask, `detect_probability()` → number.
- Squad (`cse_alife_online_offline_group`): `update()`, `get_current_task()` → CALifeSmartTerrainTask.

## cse_abstract — every server object

- `id` (ro, number) — object id.
- `parent_id` (ro, number) — owner id, 65535 if none.
- `script_version` (ro, number) — script data version stored with the object.
- `position` (rw, vector) — position.
- `angle` (rw, vector) — orientation in radians (`y` is yaw).
- `section_name()` → string — spawn section.
- `name()` → string — unique object name (`name_replace`).
- `clsid()` → number — script clsid (compare with `clsid.*`).
- `spawn_ini()` → ini_file — the object's custom data as an ini.
- `STATE_Read(packet, size)` / `STATE_Write(packet)` — spawn-state serialisation (overridable).
- `UPDATE_Read(packet)` / `UPDATE_Write(packet)` — update-state serialisation.

## cse_alife_object

- `online` (ro, bool) — currently online.
- `m_level_vertex_id` (ro, number) — level (AI map) vertex.
- `m_game_vertex_id` (ro, number) — game graph vertex.
- `m_story_id` (ro, number) — story id, or the invalid value.
- `move_offline()` → bool / `move_offline(bool)` — whether the object may move while offline (clears/sets the no-move flag).
- `visible_for_map()` → bool / `visible_for_map(bool)` — map-visibility flag.
- `can_switch_online(bool)` / `can_switch_offline(bool)` — set the switch flags (the no-arg forms are the overridable getters).
- `use_ai_locations(bool)` — set whether the object uses AI-map locations.
- `draw_level_position()` → vector — position used for map drawing (monsters override with their path position).

## Visual, level changer, physics, smart cover, stationary gun

- `visual_name()` → string — `cse_visual`: visual path, "" if none.
- `set_visual_name(path)` — `cse_visual`: set visual path; empty string is refused (logged).
- `getStartupAnimation()` → string — `CSE_AbstractVisual`: startup animation name.
- `dest_game_vertex_id` (ro, number) — `cse_alife_level_changer`: destination game vertex.
- `dest_level_vertex_id` (ro, number) — `cse_alife_level_changer`: destination level vertex.
- `dest_position` (ro, vector) — `cse_alife_level_changer`: destination position.
- `set_yaw(radians)` — `cse_alife_object_physic`: sets `angle.y`.
- `description()` → string — `cse_smart_cover`: smart cover description id.
- `set_available_loopholes(table)` — `cse_smart_cover`: table of loophole availability.
- `get_ammo_magsize()` → number — `cse_alife_stmgun`: magazine size.
- `get_ammo_elapsed()` / `set_ammo_elapsed(n)` — `cse_alife_stmgun`: rounds loaded.
- `get_ammo_type()` / `set_ammo_type(n)` — `cse_alife_stmgun`: ammo type index.

## Items

- `condition` (rw property, number) — `cse_alife_inventory_item`: condition 0..1; values outside 0..1 are refused (logged).
- `has_upgrade(upgrade_section)` → bool — `cse_alife_inventory_item`: upgrade installed.
- `add_upgrade(upgrade_section)` — `cse_alife_inventory_item`: record an upgrade (no-op if present).
- `get_ammo_elapsed()` / `set_ammo_elapsed(n)` — `cse_alife_item_weapon`: rounds in the magazine.
- `get_ammo_magsize()` → number — `cse_alife_item_weapon`: `ammo_mag_size` from the section, 0 if absent.
- `clone_addons(se_weapon)` — `cse_alife_item_weapon`: copy addon flags from another weapon.

## Characters (cse_alife_trader_abstract — stalkers, traders, actor)

- `community()` → string — faction name.
- `profile_name()` / `set_profile_name(profile)` — character profile id.
- `character_name()` → string — translated display name.
- `character_name_str()` → string — untranslated name string id.
- `set_character_name(str)` — sets name string and its translation; renames the online inventory owner too.
- `set_character_display_name(name)` — sets only the displayed name (empty restores the translated name); updates the online owner. ‡
- `rank()` / `set_rank(n)` — character rank value (`cse_alife_human_abstract` re-exports both).
- `reputation()` → number — reputation value.
- `character_icon()` → string — icon texture name of the specific character.

## Creatures & monsters

- `health()` → number — `cse_alife_creature_abstract`: health.
- `alive()` → bool — `cse_alife_creature_abstract`: alive.
- `team` / `squad` / `group` (rw, number) — `cse_alife_creature_abstract`: legacy team/squad/group bytes.
- `o_torso()` → rotation — `cse_alife_creature_abstract`: torso rotation.
- `group_id` (ro, number) — `cse_alife_monster_abstract`: owning squad id, 65535 if none.
- `m_smart_terrain_id` (rw, number) — `cse_alife_monster_abstract`: assigned smart terrain id.
- `smart_terrain_id()` → number — same value as a method.
- `clear_smart_terrain()` — sets the smart terrain id to 65535.
- `smart_terrain_task_activate()` / `smart_terrain_task_deactivate()` — set/clear the "task reached" flag.
- `brain()` → CALifeMonsterBrain / CALifeHumanBrain — offline brain (human version on `cse_alife_human_abstract`), see lua-api/alife.md.
- `rank()` → number — `cse_alife_monster_abstract`: monster rank.
- `travel_speed()` / `travel_speed(v)` — offline travel speed used on levels other than the actor's.
- `current_level_travel_speed()` / `current_level_travel_speed(v)` — offline travel speed used on the actor's level (`m_fCurrentLevelGoingSpeed`).
- `kill()` — removes from its squad and sets health to 0 (no death processing; prefer `alife():kill_entity`).
- `has_detector()` → bool — a detector item is among its children.
- `force_set_goodwill(goodwill, who_id)` — force this monster's goodwill towards object `who_id`.

## Squads (cse_alife_online_offline_group)

- `register_member(id)` / `unregister_member(id)` — add/remove a living monster to/from the squad.
- `commander_id()` → number — first member's id, 65535 if empty.
- `squad_members()` → iterator of MEMBERS__value_type — `for m in squad:squad_members() do m.id, m.object end`.
- `npc_count()` → number — member count.
- `add_location_type(mask)` / `clear_location_types()` — terrain location masks on the squad and its members.
- `force_change_position(pos)` — move the squad record on the current level (vertices derived from position).

MEMBERS__value_type:

- `id` (ro, number) — member id.
- `object` (ro, cse_alife_monster_abstract) — member server object.

## object_factory & clsid

- `get_object_factory()` → object_factory — global; the factory is also passed to `class_registrator.register(object_factory)`.
- `register(client_class, server_class, clsid, script_clsid)` / `register(class, clsid, script_clsid)` — bind Lua/engine class names (strings like `"CAI_Stalker"`, `"se_stalker.se_stalker"`) to an engine CLASS_ID text (`"AI_STL_S"`) and a script clsid name; logs if a class is not found.
- `script_clsid(clsid_text)` → number — script clsid index for an engine CLASS_ID text.
- `clsid.<script_clsid_name>` — enum of every registered factory entry, e.g. `clsid.script_stalker`, `clsid.script_actor`, `clsid.smart_terrain`, `clsid.wpn_ak74_s`, `clsid.zone_mincer`; values are indices in the sorted factory list, not stable across builds. The same mapping is the plain global table `clsid_table`.

## ClientID

- `ClientID()` — constructor.
- `value()` → number — raw id.
- `set(n)` — set raw id.
- `==` — compares two ClientIDs.

## net_packet — writing

`net_packet()` creates an empty packet. Write and read in the same order; `script_server_object_version()`
(global) gives the current script object version for versioned `STATE_Read`.

- `w_begin(type)` — reset the packet and write a u16 message type.
- `w_tell()` → number — current write size in bytes.
- `w_u8(n)` / `w_u16(n)` / `w_s16(n)` / `w_u32(n)` / `w_s32(n)` / `w_u64(n)` / `w_s64(n)` — integers.
- `w_float(x)` — 32-bit float.
- `w_bool(b)` — bool as one byte.
- `w_vec3(v)` — vector (3 floats).
- `w_float_q16(x, min, max)` / `w_float_q8(x, min, max)` — float quantised to 16/8 bits within min..max.
- `w_angle16(rad)` / `w_angle8(rad)` — angle quantised over 0..2π.
- `w_dir(v)` — unit direction compressed to 16 bits.
- `w_sdir(v)` — direction + magnitude (compressed direction plus float).
- `w_stringZ(s)` — zero-terminated string.
- `w_matrix(m)` — 4x4 matrix.
- `w_clientID(cid)` — ClientID.
- `w_chunk_open8(pos)` / `w_chunk_close8(pos)` / `w_chunk_open16(pos)` / `w_chunk_close16(pos)` — size-prefixed chunk; the open call returns its position through a number out-parameter, which Lua number arguments do not receive.

## net_packet — reading

- `r_begin(type)` → number — rewind the read cursor and skip the u16 message type (the argument is ignored); returns receive time.
- `r_seek(pos)` / `r_tell()` → number — read cursor.
- `r_elapsed()` → number — unread bytes.
- `r_advance(n)` — skip n bytes.
- `r_eof()` → bool — nothing left to read.
- `r_u8()` / `r_s8()` / `r_u16()` / `r_s16()` / `r_u32()` / `r_s32()` / `r_u64()` / `r_s64()` → number — integers (each also has an out-parameter overload).
- `r_float()` → number — 32-bit float.
- `r_bool()` → bool — one byte.
- `r_vec3(v)` — reads into the passed vector.
- `r_stringZ()` → string — zero-terminated string.
- `r_dir(v)` / `r_sdir(v)` — read a compressed direction (with magnitude for sdir) into the passed vector.
- `r_matrix(m)` — read into the passed matrix.
- `r_clientID()` → ClientID.
- `r_float_q16(x, min, max)` / `r_float_q8(x, min, max)` / `r_angle16(x)` / `r_angle8(x)` — only float out-parameter forms are bound, so the read value does not reach Lua; they still advance the cursor.

## reader — binder `load(reader)` and save-file streams

- `r_seek(pos)` / `r_tell()` → number — cursor.
- `r_elapsed()` → number — unread bytes.
- `r_advance(n)` — skip n bytes.
- `r_eof()` → bool — nothing left.
- `r_u8()` / `r_s8()` / `r_u16()` / `r_s16()` / `r_u32()` / `r_s32()` / `r_u64()` / `r_s64()` → number — integers.
- `r_float()` → number — 32-bit float.
- `r_bool()` → bool — one byte.
- `r_vec3(v)` — reads into the passed vector.
- `r_stringZ()` → string — zero-terminated string.
- `r_float_q16(min, max)` / `r_float_q8(min, max)` → number — dequantised float.
- `r_angle16()` / `r_angle8()` → number — angle in radians.
- `r_dir(v)` / `r_sdir(v)` — compressed direction into the passed vector.

## Deeper

- `src/xrServerEntities/xrServer_script_macroses.h` — `luabind_class_*` macros: constructor and per-tier overridable virtuals (`INHERIT_*`, `luabind_virtual_*`).
- `src/xrServerEntities/xrServer_Objects_script.cpp` (`CSE_Abstract::script_register`) — `cse_abstract` and interfaces.
- `src/xrServerEntities/xrServer_Objects_ALife_Monsters_script4.cpp` (`CSE_ALifeMonsterAbstract::script_register`) — monster helpers.
- `src/xrServerEntities/xrserver_objects_alife_monsters_script3.cpp` (`CSE_ALifeOnlineOfflineGroup::script_register`) — squads; behavior in `src/xrGame/alife_online_offline_group.cpp`.
- `src/xrServerEntities/xrServer_Objects_ALife_Monsters_script.cpp` (`CSE_ALifeTraderAbstract::script_register`) — character name/profile helpers.
- `src/xrServerEntities/object_factory_script.cpp` (`CObjectFactory::register_script`) — `clsid` enum and `clsid_table`.
- `src/xrServerEntities/script_net_packet_script.cpp`, `src/xrServerEntities/script_reader_script.cpp` — stream bindings; `src/xrCore/net_utils.h` (`NET_Packet`), `src/xrCore/FS.h` (`IReader`).

## Maintenance

- Re-scan all `xrServer_Objects*_script*.cpp` in `src/xrServerEntities/`; classes declared through `luabind_class_*` macros carry bases and virtuals the extractor does not expand — re-check the hierarchy and tiers by hand.
- `set_character_display_name` is upstream-only (marked ‡); drop the mark once merged into the working branch.
- `set_loopholes_table_checker` on `cse_smart_cover` is editor-only (`XRSE_FACTORY_EXPORTS`) and absent in the game build; keep it out.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see lua-api/_overview.md) and diff against this file.
