"""Usage: py slice.py <api.json> <outdir> [<api_other.json>]  (entries missing from api_other are flagged {UPSTREAM-ONLY})"""
import json, re, os, sys, collections

e = json.load(open(sys.argv[1]))
OUTDIR = sys.argv[2]
head = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else e
key = lambda x: (x.get("cls") or "ns:" + str(x["ns"]), x["kind"], x["name"])
head_keys = {key(x) for x in head}

GO_RULES = [
    ("actor_social", r"^(get|set)_actor_|actor_look|^actor_|info_portion|^has_info|dont_has_info|game_news|talk|dialog|^give_task|task_state|active_task|^get_task|goodwill|relation|sympathy|character_|^profile_name|^rank|community|reputation|sound_voice_prefix|^(enable|disable|is)_(trade|inv_upgrade)|switch_to_|^(get|set)_additional_max|max_walk_weight|max_weight|get_total_weight|update_weight|ui_luminosity|actor_visibility|zoom_inertion|anomalies_|inside_anomaly|get_talking_npc|scope_ui|can_be_harmed|set_trader_|external_sound|^jump$|allow_sprint|^(hide|restore)_weapon|^set_character_icon|team|squad|group|change_team|^info_"),
    ("items", r"inventory|ammo|weapon|item|slot|belt|ruck|trade|money|upgrade|^cost$|^condition$|set_condition|^mass$|weight|inv_grid|upgr_icon|deadbody|inv_box|artefact|outfit|detector|torch|night_vision|attachable|magazine|addon|hud_|grenade|scope|silencer|launch|remaining_uses|max_uses|^eat$|^use$|drop|^buy_|^sell_|^show_condition|sell_item|buy_item|marked_dropped|transfer|take_item|give_money|switch_state|get_current_motion|^get_state$|play_hud_motion|fire_point|fire_bone|is_pending|set_pending|explode|set_initiator|g_fireParams|best_weapon|active_item|^set_queue_size|strapped|can_select_weapon|is_there_items|take_items_enabled|^is_on_belt|^cast_(InventoryItem|CustomOutfit|Helmet|Artefact|Ammo|Weapon|Knife|Binoculars|WeaponMagazined|WeaponMagazinedWGrenade|EatableItem|Medkit|Antirad|FoodItem|BottleItem|Missile|Explosive|InventoryOwner|InventoryBox)"),
    ("npc", r"memory|^see$|visib|enemy|danger|corpse|movement|path|patrol|sight|body_state|mental|desired|dest_|vertex|animation|anim|sound|cover|loophole|combat|planner|^action|reset_action_queue|^command$|^object(_count|_id)?$|^best_|ignore_monster|monster|burer|poltergeist|chimera|controller|bloodsucker|ability_|can_attack|influence|panic|melee|home|berserk|capture|fake_death|alien|invisib|vis_state|stand_sleep|anti_aim|restriction|accessible|door|vision|fov|range|head_orientation|^set_npc_position|^aim|sniper|fire_queue|can_kill|fire_make_sense|hit_anim|wounded|special_danger|extrapolate|^set_sight|^set_item$|body_turning|^debug_planner|^motivation|^bind_object|^binded_object|^set_hit_redirect|set_view_distance|set_health_restore_boost|set_movement_hold|phantom|location_on_path|^set_home|^remove_home|get_current_direction|^set_enable_movement_collision|^make_object_visible|^enable_memory|^set_visual_memory|smart_cover|in_smart_cover|^set_fov|^set_range|^accuracy$|^get_enemy_strength|^get_sound_info|^max_ignore|^restore_max|^can_throw|group_throw|register_in_combat|^make_enemy_visible|^find_best_cover|^idle_|^lookout_|^suitable|death_sound|^get_object_(visible_distance|luminocity)|^who_hit|^skip_transfer|^set_collision_off|^set_custom_panic|^set_default_panic|^set_capture_anim|^play_cycle|^add_animation|^clear_animations|^set_override|^clear_override|^force_visibility|^get_visibility|^set_vision|^set_visible_enemy"),
    ("core", r".*"),
]

def go_theme(name):
    for t, rx in GO_RULES:
        if re.search(rx, name):
            return t

# group -> agent file bucket
GROUPS = {
    "world0": [],
    "globals": ["ns:_G", "ns:main_menu"],
    "level": ["ns:level", "ns:weather", "ns:debug_render", "ns:relation_registry", "ns:actor_stats", "ray_pick", "rq_result", "rq_target", "ETraceTarget", "CEnvironment", "CEnvDescriptor", "DBG_ScriptObject", "DBG_ScriptBox", "DBG_ScriptCylinder", "DBG_ScriptLine", "DBG_ScriptSphere", "DxEncoding"],
    "game_hud": ["ns:game", "CTime", "ns:hud_adjust", "player_hud", "game_difficulty"],
    "alife": ["alife_simulator", "alife_object_iterator", "alife_object_without_actor_iterator", "story_ids", "spawn_story_ids", "CGameGraph", "GameGraph__CVertex", "GameGraph__LEVEL_MAP__value_type", "CALifeMonsterBrain", "CALifeHumanBrain", "CALifeMonsterDetailPathManager", "CALifeMonsterMovementManager", "CALifeMonsterPatrolPathManager", "CALifeSmartTerrainTask", "client_spawn_manager", "CSavedGameWrapper"],
    "server": ["cse_*", "ipure_*", "cpure_server_object", "MEMBERS__value_type", "net_packet", "reader", "ClientID", "object_factory", "clsid", "CSE_AbstractVisual"],
    "items": ["CWeapon*", "hud_state", "weapon_state", "CMissile", "CRGD5", "CF1", "CExplosiveItem", "CGrenadeLauncher", "CScope", "CSilencer", "CCustomOutfit", "CHelmet", "CStalkerOutfit", "*Artefact", "CBlackDrops", "CElectricBall", "CFadedBall", "CMercuryBall", "CEatableItem", "CFoodItem", "CBottleItem", "CMedkit", "CAntirad", "CInventoryItem", "CInventoryOwner", "CInventoryBox", "*Detector", "CPda", "CTorch", "inventory", "CActorCondition", "CEntityCondition", "CWound", "SBooster"],
    "engine_classes": ["CGameObject", "DLL_Pure", "ISheduled", "IRenderable", "ICollidable", "IRender_Visual", "IKinematicsAnimated", "CBlend", "CActor", "CAI_*", "CBurer", "CCat", "CChimera", "CController", "CFracture", "CPoltergeist", "CPseudoGigant", "CPsyDog", "CPsyDogPhantom", "CSnork", "CTushkano", "CZombie"],
    "world": ["CWeaponStatMgun", "CCar", "CHelicopter", "holder", "physics_*", "ph*", "CPhysicObject", "CDestroyablePhysicsObject", "explosive", "hanging_lamp", "CProjector", "C*Zone", "CMosquitoBald", "CMincer", "CHairsZone", "ce_script_zone", "ce_smart_zone", "CSpaceRestrictor", "CLevelChanger", "smart_cover_object", "CZoneCampfire"],
    "render_fx": ["script_light", "script_glow", "particles_object", "particle_params", "ScriptWallmarksManager", "color_animator", "effector", "effector_params", "color", "duality", "noise", "render_device", "ns:shader_bus"],
    "sound": ["sound_object", "sound_params", "snd_type", "SoundInfo"],
    "attachments": ["ScriptAttachment", "script_attachment_type", "attachment_script_light"],
    "ai": ["action_base", "action_planner", "planner_action", "property_evaluator", "property_evaluator_const", "property_storage", "world_state", "world_property", "entity_action", "move", "look", "anim", "sound", "particle", "object", "cond", "act", "MonsterSpace", "memory_object", "game_memory_object", "entity_memory_object", "visible_memory_object", "sound_memory_object", "hit_memory_object", "not_yet_visible_object", "memory_info", "danger_object", "cover_point", "patrol", "CSightParams", "stalker_ids", "monster_state", "MonsterHitInfo", "MonsterEnemyInfo", "MonsterHomeInfo", "MonsterMovementInfo", "monster_*", "bloodsucker_visibility", "chimera_attack_phase", "poltergeist_subtype", "object_binder", "cef_storage", "rotation", "object_params", "hit"],
    "ui": ["CUI*", "CScriptXmlInit", "ui_events", "EDDListType", "ns:ActorMenu", "CMainMenu", "COptionsManager", "CGameFont", "StaticDrawableWrapper", "UIHint", "CDialogHolder", "CServerList", "SServerFilters", "connect_error_cb", "GAME_TYPE", "Patch_Dawnload_Progress", "CGameTask", "task", "CPhrase*", "demo_info", "demo_player_info", "account_manager", "login_manager", "profile", "profile_store", "award_*", "best_scores_pair_t"],
    "input": ["key_bindings", "DIK_keys", "CConsole"],
    "imgui": ["ns:ImGui", "ImGui*"],
    "data": ["vector", "vector2", "vector4", "matrix", "quaternion", "fbox", "Frect", "Fobb", "Fsphere", "Fcylinder", "fcolor", "flags16", "flags32", "token", "token_list", "rtoken_list", "ini_file", "FS", "fs_file", "FS_item", "FS_file_list", "FS_file_list_ex", "profile_timer"],
    "callbacks": ["callback"],
}
SKIP = {"_compiler", "_dx10options", "_dx10sampler", "_sampler", "blend", "cmp_func", "stencil_op", "@type"}

import fnmatch
def bucket(g):
    if g == "CWeaponStatMgun":
        return "world"
    for b, pats in GROUPS.items():
        for p in pats:
            if fnmatch.fnmatchcase(g, p):
                return b
    return None

out = collections.defaultdict(lambda: collections.defaultdict(list))
unassigned = collections.Counter()
for x in e:
    g = x.get("cls") or "ns:" + str(x["ns"])
    if g in SKIP or g.startswith("@"):
        continue
    if g == "game_object":
        b = "go_" + (go_theme(x["name"]) if x["kind"] in ("method", "property") else "core")
    elif g in ("ns:_G", "ns:None") and x["file"].endswith(("script_game_object_script.cpp", "script_game_object_script2.cpp")):
        b = "go_core" if x["kind"] != "function" else "go_items"
        if x["kind"] == "const":
            g = "game_object (constants)"
    elif g == "ns:None" and "uiscriptwnd" in x["file"]:
        g = "CUIScriptWnd"; b = "ui"; x = dict(x, kind="method", orig_key=key(x))
    elif g == "ns:None":
        continue
    else:
        b = bucket(g)
    if not b:
        unassigned[g] += 1
        continue
    out[b][g].append(x)

os.makedirs(OUTDIR, exist_ok=True)
for b, groups in out.items():
    lines = []
    total = 0
    for g, xs in groups.items():
        files = sorted({x["file"] for x in xs})
        cdef = next((x for x in xs if x["kind"] == "class"), None)
        hdr = f"## {g}"
        if cdef:
            hdr += f"  [C++ {cdef['ctype']}" + (f"; bases/wrapper: {cdef['bases']}" if cdef["bases"] else "") + "]"
        if xs[0]["ns"] not in (None, "_G") and not g.startswith("ns:"):
            hdr += f"  [registered inside namespace '{xs[0]['ns']}']"
        lines.append(hdr)
        lines.append("files: " + ", ".join(files))
        for x in xs:
            if x["kind"] == "class":
                continue
            total += 1
            up = "" if x.get("orig_key", key(x)) in head_keys else "  {UPSTREAM-ONLY}"
            impl = f"  <- {x['impl']}" if x.get("impl") else ""
            note = f"  // {x['note']}" if x.get("note") else ""
            lines.append(f"- {x['kind']} {x['name']}{impl}{note}{up}")
        lines.append("")
    open(os.path.join(OUTDIR, f"{b}.txt"), "w", encoding="utf-8").write("\n".join(lines))
    print(b, len(groups), "groups", total, "entries", sum(len("\n".join(lines)) for _ in [0]) // 1000, "KB")
print("UNASSIGNED", dict(unassigned))
