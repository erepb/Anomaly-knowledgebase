---
domain: lua-api/weapons
tags: [lua, luabind, lua-api, weapons, hud, inventory]
sources: [src/xrGame/WeaponAK74.cpp, src/xrGame/Weapon.h, src/xrGame/Weapon.cpp, src/xrGame/WeaponDispersion.cpp, src/xrGame/HudItem.h, src/xrGame/WeaponMagazined.h, src/xrGame/WeaponMagazinedWGrenade.h, src/xrGame/WeaponMagazinedWGrenade.cpp, src/xrGame/WeaponKnife_script.cpp, src/xrGame/WeaponKnife.cpp, src/xrGame/WeaponAmmo_script.cpp, src/xrGame/WeaponAmmo.cpp, src/xrGame/Missile.cpp, src/xrGame/Missile.h, src/xrGame/F1.cpp, src/xrGame/RGD5.cpp, src/xrGame/Scope.cpp, src/xrGame/WeaponBinoculars_script.cpp, src/xrGame/weaponshotgun_script.cpp, src/xrGame/weaponBM16_script.cpp, src/xrGame/script_game_object4.cpp, gamedata/scripts/lua_help_ex.script]
related: [lua-api/_overview.md, lua-api/game-object-items.md, lua-api/items.md, lua-api/conditions.md, flows/weapon-hierarchy-addons.md, flows/weapon-state-machine.md, flows/weapon-fire-callbacks.md, flows/consumables-explosives.md, flows/items-weapons-outfits-configs.md, flows/item-base.md]
updated: 2026-12-08
verified: code
---

# Lua API — weapons, ammo, grenades

Item-class exports for firearms, knives, ammo boxes and throwables. Get the object from a `game_object`
with `obj:cast_Weapon()`, `obj:cast_WeaponMagazined()`, `obj:cast_WeaponMagazinedWGrenade()`,
`obj:cast_Knife()`, `obj:cast_Binoculars()`, `obj:cast_Ammo()` or `obj:cast_Missile()` (each returns nil if
the object is not of that class); the weapon itself usually comes from `db.actor:active_item()` or
`npc:item_in_slot(inventory.slot_3)`. The game_object-level helpers (ammo counts, addon flags, HUD motions)
are in lua-api/game-object-items.md. Caveat: in Lua, `CWeaponKnife`, `CWeaponBinoculars` and every
per-model class register `CGameObject` as their base, not `CWeapon`, so call `CWeapon` members through
`cast_Weapon()`. Setters change the live instance only; they don't edit the config section.

## State enums

- `hud_state.idle` 0, `showing` 1, `hiding` 2, `hidden` 3, `bore` 4 — base HUD item states; compare with `item:get_state()`.
- `weapon_state.fire` 5, `fire2` 6, `reload` 7, `misfire` 8, `switch` 9, `switch_mode` 10, `aim_start` 11, `aim_end` 12 — weapon states continuing the hud_state numbering (`switch` = ammo type change, `switch_mode` = fire mode change, `aim_*` = rotating into/out of ADS).
- `CWeapon.eFire`, `eFire2`, `eReload`, `eMisfire`, `eSwitch`, `eSwitchMode` — the same weapon states as class constants (5..10).
- `CWeapon.eSubstateReloadBegin` 0, `eSubstateReloadInProcess` 1, `eSubstateReloadEnd` 2 — reload sub-states (shotgun-style per-shell reload).
- `CMissile.eThrowStart` 5, `eReady` 6, `eThrow` 7, `eThrowEnd` 8 — grenade/bolt throw states.

## CWeapon — identity, addons, value

- `can_kill() → bool` — true if any suitable ammo exists (magazine or owner's inventory) or the weapon uses no ammo.
- `IsGrenadeLauncherAttached() → bool` / `GrenadeLauncherAttachable() → bool` — GL attached now / GL can be attached as an addon.
- `GetGrenadeLauncherName() → string` — section of the weapon's grenade launcher addon.
- `IsScopeAttached() → bool` / `ScopeAttachable() → bool` — scope attached / scope is an attachable addon.
- `GetScopeName() → string` — section of the current scope.
- `IsSilencerAttached() → bool` / `SilencerAttachable() → bool` — suppressor attached / attachable.
- `GetSilencerName() → string` — section of the weapon's suppressor addon.
- `SetSilencerName(section) → bool` ‡ — rename the attachable suppressor to another section of the same class; refused (false) while one is attached, except during `_G.CWeapon_NetSpawn`.
- `SetSilencerBoneHidden(bool)` / `IsSilencerBoneHidden() → bool` ‡ — force-hide the suppressor bone, re-evaluates addon visibility.
- `IsSingleHanded() → bool` — weapon is flagged single-handed.
- `HandDependence() → number` — 0 none, 1 one hand, 2 two hands.
- `Cost() → number` — base cost plus the cost of attached GL/scope/suppressor.
- `Weight() → number` — item weight plus attached addons plus loaded rounds (`GetMagazineWeight`).
- `set_ef_main_weapon_type(n)` / `set_ef_weapon_type(n)` — override the AI evaluation weapon class numbers (`ef_main_weapon_type`, `ef_weapon_type`).

## CWeapon — ammo & magazine

- `GetAmmoElapsed() → number` / `SetAmmoElapsed(n)` — rounds in the magazine; setting grows/shrinks the magazine with cartridges of the current ammo type.
- `GetAmmoMagSize() → number` / `SetAmmoMagSize(n)` — magazine capacity; shrinking trims loaded rounds to the new size.
- `GetSuitableAmmoTotal(use_item_to_spawn) → number` — loaded rounds plus all compatible ammo in the owner's inventory; 999 with unlimited ammo; pass the bool (luabind has no default).
- `GetAmmoCount_forType(section | index) → number` — rounds of one ammo type (section string or 0-based index into the weapon's ammo list) on the owner's belt and ruck; 0 if unowned.
- `GetAmmoType() → number` / `SetAmmoType(index | section)` — current ammo type index (0-based); setting only changes the index used for the next reload/fill, an unknown section is ignored.
- `GetAmmoName() → string` — section of the current ammo type, "" if out of range.
- `AmmoTypeForEach(function(index, section) → bool)` — iterate the weapon's ammo list; return true to stop.
- `SwitchAmmoType(flags) → bool` — pick the next ammo type the owner has and start a reload into it; needs `flags` with bit 1 (CMD_START); false while pending.
- `GetMagazineWeight() → number` — total weight of the cartridges currently loaded.

## CWeapon — fire rate & fire modes

- `RPM() → number` / `SetRPM(seconds)` — time between shots in seconds (not rounds per minute).
- `RealRPM() → number` / `SetRealRPM(rpm)` — the same rate as rounds per minute, as in configs.
- `ModeRPM() → number` / `SetModeRPM(seconds)` — time between shots for the burst/mode rate.
- `ModeRealRPM() → number` / `SetModeRealRPM(rpm)` — burst/mode rate as rounds per minute.
- `GetFireMode() → number` — current queue size (-1 full auto, 1 single, n burst); 1 if the weapon has no fire modes.
- `GetFireModeIndex() → number` — 0-based index of the current fire mode.
- `GetFireModes() → table` — array of queue sizes from `fire_modes` (`{1}` if none).

## CWeapon — damage

- `GetHitPower() → number` / `SetHitPower(v)` — bullet hit power for the current difficulty; setting writes all difficulties.
- `GetHitPowerCritical() → number` / `SetHitPowerCritical(v)` — critical hit power, same difficulty handling.
- `GetHitImpulse() → number` / `SetHitImpulse(v)` — hit impulse.
- `GetFireDistance() → number` / `SetFireDistance(v)` — maximum bullet distance (m).

## CWeapon — dispersion & accuracy

- `GetFireDispersion() → number` / `SetFireDispersion(v)` — base fire dispersion (`fire_dispersion_base`), radians.
- `GetBaseDispersion(cartridge_k) → number` — base dispersion × suppressor factor × cartridge factor × wear factor, radians.
- `GetFirstBulletDisp() → number` / `SetFirstBulletDisp(v)` — dispersion of the first shot (first-bullet controller).
- `Get_PDM_Base() → number` / `Set_PDM_Base(v)` — player dispersion modifier, base.
- `Get_Silencer_PDM_Base()` / `Set_Silencer_PDM_Base(v)` — suppressor's PDM base coefficient.
- `Get_Scope_PDM_Base()` / `Set_Scope_PDM_Base(v)` — scope's PDM base coefficient.
- `Get_Launcher_PDM_Base()` / `Set_Launcher_PDM_Base(v)` — GL's PDM base coefficient.
- `Get_PDM_BuckShot()` / `Set_PDM_BuckShot(v)` — buckshot dispersion modifier.
- `Get_PDM_Vel_F()` / `Set_PDM_Vel_F(v)` — dispersion factor from movement velocity.
- `Get_Silencer_PDM_Vel()` / `Set_Silencer_PDM_Vel(v)` — suppressor's velocity-factor coefficient.
- `Get_Scope_PDM_Vel()` / `Set_Scope_PDM_Vel(v)` — scope's velocity-factor coefficient.
- `Get_Launcher_PDM_Vel()` / `Set_Launcher_PDM_Vel(v)` — GL's velocity-factor coefficient.
- `Get_PDM_Accel_F()` / `Set_PDM_Accel_F(v)` — dispersion factor from acceleration.
- `Get_Silencer_PDM_Accel()` / `Set_Silencer_PDM_Accel(v)` — suppressor's acceleration-factor coefficient.
- `Get_Scope_PDM_Accel()` / `Set_Scope_PDM_Accel(v)` — scope's acceleration-factor coefficient.
- `Get_Launcher_PDM_Accel()` / `Set_Launcher_PDM_Accel(v)` — GL's acceleration-factor coefficient.
- `Get_PDM_Crouch()` / `Set_PDM_Crouch(v)` — crouch dispersion modifier.
- `Get_PDM_Crouch_NA()` / `Set_PDM_Crouch_NA(v)` — crouch modifier without acceleration.
- `GetCrosshairInertion()` / `SetCrosshairInertion(v)` — crosshair inertion.
- `Get_Silencer_CrosshairInertion()` / `Set_Silencer_CrosshairInertion(v)` — suppressor's crosshair-inertion coefficient.
- `Get_Scope_CrosshairInertion()` / `Set_Scope_CrosshairInertion(v)` — scope's crosshair-inertion coefficient.
- `Get_Launcher_CrosshairInertion()` / `Set_Launcher_CrosshairInertion(v)` — GL's crosshair-inertion coefficient.

## CWeapon — camera recoil

Hip values (`cam_*` config) and aimed values (`zoom_cam_*`); angles in radians, relax speeds in rad/s.

- `GetCamRelaxSpeed()` / `SetCamRelaxSpeed(v)` — camera return speed after recoil (actor).
- `GetCamRelaxSpeed_AI()` / `SetCamRelaxSpeed_AI(v)` — return speed used for AI shooters.
- `GetCamDispersion()` / `SetCamDispersion(v)` — recoil kick per shot.
- `GetCamDispersionInc()` / `SetCamDispersionInc(v)` — kick increment per successive shot.
- `GetCamDispersionFrac()` / `SetCamDispersionFrac(v)` — fraction of the kick actually applied.
- `GetCamMaxAngleVert()` / `SetCamMaxAngleVert(v)` — maximum vertical climb.
- `GetCamMaxAngleHorz()` / `SetCamMaxAngleHorz(v)` — maximum horizontal drift.
- `GetCamStepAngleHorz()` / `SetCamStepAngleHorz(v)` — horizontal drift per shot.
- `GetZoomCamRelaxSpeed()` / `SetZoomCamRelaxSpeed(v)` — aimed relax speed.
- `GetZoomCamRelaxSpeed_AI()` / `SetZoomCamRelaxSpeed_AI(v)` — aimed relax speed for AI.
- `GetZoomCamDispersion()` / `SetZoomCamDispersion(v)` — aimed kick per shot.
- `GetZoomCamDispersionInc()` / `SetZoomCamDispersionInc(v)` — aimed kick increment.
- `GetZoomCamDispersionFrac()` / `SetZoomCamDispersionFrac(v)` — aimed kick fraction.
- `GetZoomCamMaxAngleVert()` / `SetZoomCamMaxAngleVert(v)` — aimed maximum vertical climb.
- `GetZoomCamMaxAngleHorz()` / `SetZoomCamMaxAngleHorz(v)` — aimed maximum horizontal drift.
- `GetZoomCamStepAngleHorz()` / `SetZoomCamStepAngleHorz(v)` — aimed horizontal drift per shot.

## CWeapon — misfire & busy state

- `IsMisfire() → bool` / `SetMisfire(bool)` — weapon jammed flag; setting only flips the flag.
- `GetMisfireStartCondition()` / `SetMisfireStartCondition(v)` — wear (0..1) at which a misfire chance appears.
- `GetMisfireEndCondition()` / `SetMisfireEndCondition(v)` — wear (0..1) at which the misfire chance stops growing.
- `IsPending() → bool` / `SetPending(bool)` — HUD item busy flag (animation/state change in progress; blocks actions).

## CWeapon — zoom & scopes

- `IsZoomEnabled() → bool` — weapon can aim down sights.
- `IsZoomed() → bool` — currently aiming.
- `StopZoom() → bool` — leave aim mode (plays `anm_idle_aim_end` if present); false if not zoomed.
- `IsTextureZoomActive() → bool` — aimed with a 2D scope texture shown (not while rotating in).
- `GetZoomFactor() → number` / `SetZoomFactor(v)` — current zoom (FOV) factor.
- `GetScopeZoomFactor() → number` / `SetScopeZoomFactor(v)` — scope zoom factor; setting resets the current zoom.
- `GetMinScopeZoomFactor() → number` / `SetMinScopeZoomFactor(v)` — minimum zoom for dynamic zoom; resets current zoom.
- `GetZoomStepCount() → number` / `SetZoomStepCount(v)` — dynamic zoom steps; resets current zoom.
- `IsDynamicZoom()` / `SetDynamicZoom(bool)` — variable-zoom scope flag; resets current zoom.
- `GetZoomPostprocess() → string` / `SetZoomPostprocess(section)` — post-process effector used while zoomed.
- `GetZoomType() → number` — active aim mode: 0 main sight/scope, 1 alternative aim, 2 grenade launcher.
- `ForceSetZoomType(n)` — force the aim mode index (0/1/2).
- `GetZoomRotateTime() → number` / `SetZoomRotateTime(v)` — time to rotate into ADS.

## CWeapon — shot effects

- `SetFlameParticles(name)` — muzzle-flash particle used for following shots.
- `SetSmokeParticles(name)` — muzzle-smoke particle used for following shots.
- `SetLightShotDisabled(bool)` — disable the muzzle light.

## CWeapon — first-person HUD inertia

These read/write the item's HUD measures and dereference the player HUD: only call in a loaded level.

- `GetInertionOffsetLRUD() → vector4` / `SetInertionOffsetLRUD(vector4 | l, r, u, d)` — hip inertia offsets left/right/up/down.
- `GetInertionOffsetLRUDAim() → vector4` / `SetInertionOffsetLRUDAim(vector4 | l, r, u, d)` — aimed inertia offsets.
- `GetInertionTendtoSpeed()` / `SetInertionTendtoSpeed(v)` — speed toward the inertia offset (hip).
- `GetInertionTendtoAimSpeed()` / `SetInertionTendtoAimSpeed(v)` — same, aimed.
- `GetInertionTendtoRetSpeed()` / `SetInertionTendtoRetSpeed(v)` — return speed (hip).
- `GetInertionTendtoRetAimSpeed()` / `SetInertionTendtoRetAimSpeed(v)` — return speed, aimed.
- `GetInertionMinAngle()` / `SetInertionMinAngle(v)` — minimum camera angle that triggers inertia (hip).
- `GetInertionMinAngleAim()` / `SetInertionMinAngleAim(v)` — same, aimed.
- `GetInertionAimFactor() → number` — blend between hip (1) and aimed (0) inertia.
- `UseCustomHudOffset(bool)` — use HUD offset slot 8 set via `hud_adjust.set_hud_offset` instead of the config offsets.

## CWeapon — world model, fire points, strap

- `get_CurrentFirePoint() → vector` — current muzzle point in world space (suppressor point when one is attached).
- `get_CurrentFirePoint2() → vector` — second muzzle point (GL/second barrel), world space.
- `get_CurrentFirePointSilencer() → vector` — suppressor muzzle point, world space.
- `Set_mFirePoint(vector)` / `Set_mFirePoint2(vector)` — world-model fire points in model space (NPC-held weapon).
- `Set_mFirePointSilencer(vector)` ‡ — world-model suppressor fire point.
- `Set_mShellPoint(vector)` — world-model shell ejection point.
- `Get_mOffset() → matrix` / `Set_mOffset(pos, hpb_deg)` — world model offset in an NPC's hands; rotation in degrees (H, P, B).
- `Get_mStrapOffset() → matrix` / `Set_mStrapOffset(pos, hpb_deg)` — offset when carried on the back.
- `Get_strap_bone0() → string` / `Get_strap_bone1() → string` — bones used for the strapped position.
- `Get_strapped_mode() → bool` — weapon is currently strapped (on the back).

## CWeaponMagazined

- `SetFireMode(index)` — select fire mode by 0-based index (out of range → 0) and set the queue size.
- `SetShootSound(alias)` — choose a loaded shot sound alias, e.g. "sndShot" or "sndSilencerShot"; loads nothing.

## CWeaponMagazinedWGrenade

The engine swaps the primary and GL ammo sets when switching mode, so the "2" accessors address whichever set is currently inactive.

- `GetGrenadeLauncherMode() → bool` / `SetGrenadeLauncherMode(bool)` — GL mode active; setting switches mode, no-op without an attached GL.
- `GetAmmoElapsed2() → number` / `SetAmmoElapsed2(n)` — rounds in the inactive magazine.
- `GetAmmoMagSize2() → number` — capacity of the inactive magazine.
- `GetAmmoType2() → number` / `SetAmmoType2(index)` — ammo type index of the inactive set.
- `AmmoTypeForEach2(function(index, section) → bool)` — iterate the inactive ammo list; return true to stop.

## CWeaponKnife

Getters return the current difficulty's value; setters write all difficulties. 1 = primary attack, 2 = secondary.

- `GetHit1Power()` / `SetHit1Power(v)` — primary attack hit power.
- `GetHit2Power()` / `SetHit2Power(v)` — secondary attack hit power.
- `GetHit1PowerCritical()` / `SetHit1PowerCritical(v)` — primary critical hit power.
- `GetHit2PowerCritical()` / `SetHit2PowerCritical(v)` — secondary critical hit power.
- `GetHit1Impulse()` / `SetHit1Impulse(v)` — primary hit impulse.
- `GetHit2Impulse()` / `SetHit2Impulse(v)` — secondary hit impulse.

## CWeaponAmmo (ammo boxes)

- `m_boxSize` (rw, number) — full box size in rounds.
- `m_boxCurr` (rw, number) — rounds left in this box.
- `m_tracer` (rw, bool) — rounds are tracers.
- `m_4to1_tracer` (rw, bool) — every fourth round is a tracer.
- `Weight() → number` — section weight scaled by `m_boxCurr / m_boxSize`.
- `Cost() → number` — section cost scaled by `m_boxCurr / m_boxSize`, rounded.

## CMissile & grenades

- `GetMinForce()` / `GetMaxForce()` — throw force range.
- `GetThrowForce() → number` — current throw force.
- `GetConstForce() → number` / `IsConstPower() → bool` — fixed throw force and whether it is used.
- `GetThrowPoint() → vector` / `GetThrowDir() → vector` — throw origin and direction.
- `CF1`, `CRGD5`, `CExplosiveItem` — grenade and explosive item classes, constructor only; use `cast_Missile()` (grenades) or `cast_Explosive()` for members.

## Addons and per-model classes

- `CScope`, `CSilencer`, `CGrenadeLauncher` — addon item classes, constructor only.
- `CWeaponAK74`, `CWeaponAutomaticShotgun`, `CWeaponBinoculars`, `CWeaponBM16`, `CWeaponFN2000`, `CWeaponFORT`, `CWeaponGroza`, `CWeaponHPSA`, `CWeaponLR300`, `CWeaponPM`, `CWeaponRG6`, `CWeaponRPG7`, `CWeaponShotgun`, `CWeaponSSRS`, `CWeaponSVD`, `CWeaponSVU`, `CWeaponUSP45`, `CWeaponVal`, `CWeaponVintorez`, `CWeaponWalther` — per-model client classes, constructor only; named in `class_registrator.script` `cs_register` calls to bind a clsid to a client class.
- `CWeapon()`, `CWeaponMagazined()`, `CWeaponMagazinedWGrenade()`, `CWeaponKnife()`, `CWeaponAmmo()`, `CMissile()` — luabind constructors, used by the object factory; scripts don't create items this way (use `alife_create_item`).

## Deeper

- `src/xrGame/WeaponAK74.cpp:CWeaponAK74::script_register` — registers hud_state, weapon_state, CWeapon, CWeaponMagazined, CWeaponMagazinedWGrenade.
- `src/xrGame/Weapon.h` (`CWeapon`) — inline getters/setters; `Weapon.cpp` for ammo, zoom, inertia, world-model offsets.
- `src/xrGame/WeaponDispersion.cpp` (`CWeapon::GetBaseDispersion`) — dispersion formula.
- `src/xrGame/WeaponMagazined.h` (`CWeaponMagazined::SetFireMode`, `GetFireModes_script`) and `WeaponMagazinedWGrenade.cpp` (`PerformSwitchGL`).
- `src/xrGame/WeaponKnife_script.cpp`, `WeaponAmmo_script.cpp`, `Missile.cpp:CMissile::script_register`, `F1.cpp`, `RGD5.cpp`, `Scope.cpp`.
- `src/xrGame/script_game_object4.cpp` — `SPECIFIC_CAST` definitions behind the `cast_*` methods.
- `gamedata/scripts/lua_help_ex.script` — hand-written notes for hud_state, weapon_state, CWeapon zoom, hud_adjust.

## Maintenance

- Re-scan `CWeaponAK74::script_register` (all CWeapon members live there), `WeaponKnife_script.cpp`, `WeaponAmmo_script.cpp`, `Missile.cpp`, `F1.cpp`, `RGD5.cpp`, `Scope.cpp` and the per-model `*_script.cpp` / `Weapon*.cpp` registrations.
- Entries marked ‡ exist on upstream `origin/all-in-one-vs2022-wpo` only; drop the mark once merged into the working branch.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff it against this file (see lua-api/_overview.md).
