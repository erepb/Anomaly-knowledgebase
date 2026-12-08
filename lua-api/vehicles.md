---
domain: lua-api/vehicles
tags: [lua, luabind, lua-api, vehicle, holder, helicopter, weapons]
sources: [src/xrGame/CarScript.cpp, src/xrGame/Car.h, src/xrGame/Car.cpp, src/xrGame/CarInput.cpp, src/xrGame/CarNew.cpp, src/xrGame/CarDrone.cpp, src/xrGame/helicopter_script.cpp, src/xrGame/Helicopter2.cpp, src/xrGame/holder_custom_script.cpp, src/xrGame/holder_custom.h, src/xrGame/WeaponStatMgunIR.cpp, src/xrGame/WeaponStatMgun.h, src/xrGame/WeaponStatMgun.cpp, src/xrGame/WeaponStatMgunFire.cpp, src/xrGame/script_game_object_script3.cpp, src/xrGame/script_game_object.cpp, src/xrGame/script_game_object2.cpp, src/build_config_defines.h]
related: [lua-api/_overview.md, lua-api/world-objects.md, lua-api/physics.md, lua-api/game-object-core.md, flows/vehicles-holder.md, flows/helicopter-ai.md, flows/cscript-game-object.md]
updated: 2026-12-08
verified: code
---

# Lua API — vehicles, helicopters, holders, mounted guns

Engine classes for things an actor or NPC can sit in or operate: cars (`CCar`), helicopters
(`CHelicopter`), the shared holder interface (`holder`, C++ `CHolderCustom`) and the stationary machine
gun (`CWeaponStatMgun`). Get them from a `game_object`: `obj:get_car()`, `obj:get_helicopter()`,
`obj:get_stmgun()` (each logs an error and then hits `NODEFAULT` on the wrong class — a fatal error in
debug builds, undefined in release, so check `obj:clsid()`/section first), `obj:get_holder_class()` (logs
an error and returns nil if not a holder), and `actor:get_current_holder()` / `npc:get_current_holder()`
(the vehicle the actor or a stalker is in, else nil). Entering/leaving is done on the actor with
`attach_vehicle` / `detach_vehicle` / `get_attached_vehicle` (`lua-api/game-object-core.md`). All registrations
below are compiled in: `CAR_NEW`, `HOLDERCUSTOM_NEW`, `STATIONARYMGUN_NEW` and `PROJECTOR_NEW` are defined
in `build_config_defines.h`.

## holder (CHolderCustom) — shared by CCar and CWeaponStatMgun

- `engaged() → bool` — true while someone occupies the holder.
- `Owner() → game_object|nil` — the occupant.
- `Action(id, flags)` — forwards an action id to the concrete holder (see the class enums below); flags 1 = start/on, else stop/off.
- `SetParam(id, vector)` — forwards a vector parameter (desired aim position/direction) to the concrete holder.
- `SetEnterLocked(bool)` / `SetExitLocked(bool)` — forbid getting in / getting out.

## CCar — weapon (only if the car has a mounted weapon)

- Enum `CCar.eWpnDesiredDir`, `eWpnDesiredPos`, `eWpnActivate`, `eWpnFire`, `eWpnAutoFire`, `eWpnToDefaultDir` — ids for `Action` / `SetParam`.
- `Action(id, flags)` — car-weapon action (e.g. `eWpnFire` with flags 1 starts, else stops firing); no-op without a weapon.
- `SetParam(id, vector)` — set weapon aim target (`eWpnDesiredPos`) or direction (`eWpnDesiredDir`); no-op without a weapon.
- `HasWeapon() → bool` — car has a mounted weapon.
- `CanHit() → bool` — weapon is allowed to fire (aimed); false without a weapon.
- `FireDirDiff() → number` — difference between current and desired fire direction; 0 without a weapon.
- `IsObjectVisible(game_object) → bool` — whether the car's visual memory sees the object now.

## CCar — driving & engine

- `CurrentVel() → vector` — linear velocity of the physics shell (m/s).
- `GetSpeed() → number` — forward speed (velocity projected on the car's forward axis), m/s; negative when reversing.
- `SetTargetSpeed(mps)` / `ClearTargetSpeed()` — engage / release the speed governor.
- `SetThrottle(k)` — throttle, clamped to 0..1.
- `SetSteer(k)` — steering, clamped to -1..1; |k| < 0.01 returns wheels to idle.
- `HandBreak()` / `ReleaseHandBreak()` — apply / release the handbrake.
- `StartEngine()` / `StopEngine()` / `IsActiveEngine() → bool` — engine on/off and state.
- `GetRPM()` / `SetRPM(v)` — current engine RPM value.
- `EnginePower() → number` — engine power; `EngineCurTorque() → number` — current power / RPM.
- `RefWheelMaxSpeed() → number` — max reference-wheel angular speed for the current gear.
- `TransmissionUp()` / `TransmissionDown()` — shift gear; `Transmission(n)` — select gear n (ignored if out of range).
- `CurrentTransmission() → number` — current gear index.
- `GetWheelFriction()` / `SetWheelFriction(mu)` — wheel friction factor (read from the first wheel, set on all).

## CCar — doors

- `IsDoor(bone_id) → bool` — the bone is a door.
- `DoorOpen(bone_id)` / `DoorClose(bone_id)` / `DoorUse(bone_id)` / `DoorSwitch(bone_id) → bool` — operate a door; false if the bone is not a door.

## CCar — health, fuel, explosion

- `GetfHealth()` / `SetfHealth(v)` — car health (CEntity health; `ChangefHealth` treats 1 as full).
- `ChangefHealth(delta)` — add to health, clamped to 0..1.
- `GetfFuel()` / `SetfFuel(v)` — fuel amount; `ChangefFuel(delta)` — add fuel, clamped to 0..tank.
- `GetfFuelTank()` / `SetfFuelTank(v)` — tank capacity.
- `GetfFuelConsumption()` / `SetfFuelConsumption(v)` — fuel consumption rate.
- `SetExplodeTime(ms)` — arm a delayed explosion fuse after `ms` milliseconds.
- `ExplodeTime() → number` — remaining fuse time in ms (whole seconds × 1000); 0 if no fuse is armed.
- `CarExplode()` — blow the car up now.
- `PlayDamageParticles()` / `StopDamageParticles()` — start / stop damage smoke particles.
- `CCar` also inherits `explosive` methods (`explode`, `Initiator`, ...) — see `lua-api/world-objects.md`.

## CCar — camera, scopes, drone, use text

- `SetUseAction(text)` — the "use" tip text shown for the car.
- `GetZoomFactor() → number` — zoom factor of the active scope, or of the aim/default view.
- `GetViewportNear()` / `SetViewportNear(v)` — near clip distance of the car camera.
- `IsScopeEnable() → bool` — the car defines scopes; `GetScopeSize() → number` — scope count.
- `GetScopeActive()` / `SetScopeActive(i)` — active scope index (setter ignores out-of-range).
- `CCarDrone_GetPowerEfficiency() → number` / `CCarDrone_SetPowerEfficiency(n)` — drone power efficiency; 0 / no-op if the car is not a drone.
- `VisualCamera_GetDesireAngle() → vector` — desired visual-camera angles.
- `VisualCamera_GetRotXCur()` / `VisualCamera_GetRotYCur() → number` — current visual-camera pitch / yaw (radians, sign-inverted).

## CHelicopter — state

- Enums: `CHelicopter.eAlive` / `eDead` (life state); `eMovNone`, `eMovToPoint`, `eMovPatrolPath`, `eMovRoundPath`, `eMovLanding`, `eMovTakeOff` (movement); `eEnemyNone`, `eEnemyPoint`, `eEnemyEntity` (hunt); `eBodyByPath`, `eBodyToPoint` (body).
- `GetState() → number` — `eAlive` / `eDead`.
- `GetMovementState()` / `GetHuntState()` / `GetBodyState() → number` — the `eMov*` / `eEnemy*` / `eBody*` state.
- `GetfHealth()` / `SetfHealth(v)` — helicopter health.
- `isVisible(game_object) → bool` — helicopter currently sees the object.
- `GetRealAltitude() → number` — distance to static geometry straight below (ray up to 1000 m).
- `GetSafeAltitude() → number` — configured safe flight altitude.

## CHelicopter — movement

- `GetCurrVelocity() → number` / `GetCurrVelocityVec() → vector` — current linear speed / velocity.
- `GetMaxVelocity()` / `SetMaxVelocity(v)` — max linear speed.
- `SetLinearAcc(fw, bw)` — forward / braking linear acceleration.
- `SetSpeedInDestPoint(v)` / `GetSpeedInDestPoint(n) → number` — speed on reaching the destination (getter takes an ignored number arg).
- `SetOnPointRangeDist(d)` / `GetOnPointRangeDist()` — distance at which a point counts as reached.
- `SetDestPosition(vector)` — fly to a point.
- `GetDistanceToDestPosition() → number` — distance left to the destination.
- `GoPatrolByPatrolPath(path_name, start_idx)` — fly along a patrol path from a point index.
- `GoPatrolByRoundPath(center, radius, clockwise)` — circle around a point.
- `LookAtPoint(vector, do_it)` — turn the body toward a point (do_it false releases).

## CHelicopter — combat

- `SetEnemy(game_object | vector)` — attack an object or a point; `ClearEnemy()` — drop the target.
- `SetFireTrailLength(v)` — desired length of the strafing fire trail.
- `UseFireTrail() → bool` / `UseFireTrail(bool)` — get / set strafing with a fire trail.
- `SetBarrelDirTolerance(v)` — aim tolerance before firing.
- `TurnLighting(bool)` / `TurnEngineSound(bool)` — searchlight / engine sound on or off.
- `StartFlame()` — start burning; `Die()` — kill the helicopter; `Explode()` — explode it.
- `m_use_rocket_on_attack` (rw, bool) / `m_use_mgun_on_attack` (rw, bool) — weapons used when attacking.
- `m_min_rocket_dist` / `m_max_rocket_dist` (rw, number) — rocket attack distance band.
- `m_min_mgun_dist` / `m_max_mgun_dist` (rw, number) — machine-gun attack distance band.
- `m_time_between_rocket_attack` (rw, number) — rocket attack interval (u32, ms).
- `m_syncronize_rocket` (rw, bool) — fire rockets from both launchers together.
- `m_flame_started` / `m_light_started` / `m_exploded` / `m_dead` (ro, bool) — status flags.

## CWeaponStatMgun — control

- Enum `CWeaponStatMgun.eWpnActivate`, `eWpnFire`, `eWpnDesiredPos`, `eWpnDesiredDir`, `eWpnDesiredAng`, `eWpnReload` — action/param ids.
- `Action(id, flags)` — `eWpnFire` (flags 1 start, else stop), `eWpnActivate` (1 activate + bone control, else deactivate), `eWpnReload` (start reload).
- `SetParam(id, vector)` — aim: `eWpnDesiredPos` (world point), `eWpnDesiredDir` (direction), `eWpnDesiredAng` (x, y angles).
- `IsWorking() → bool` — currently firing.
- Enum `CWeaponStatMgun.eStateIdle`, `eStateFire`, `eStateReload`; `GetState() → number` — current state.
- `GetStateDelay() → number` — seconds left in the current state (counts down during reload); `GetReloadDelay() → number` — reload duration.
- `GetOwner() → game_object|nil` — who operates the gun.
- `GetFirePos() → vector` / `GetFireDir() → vector` — muzzle position / direction.
- `ExitPosition() → vector` — where the operator is placed on exit.

## CWeaponStatMgun — limits, operator pose, dispersion

- `GetTraverseLimitHorz()` / `SetTraverseLimitHorz(vector2)` — yaw limits; setter takes degrees, getter returns radians.
- `GetTraverseLimitVert()` / `SetTraverseLimitVert(vector2)` — pitch limits (clamped ±90°); setter degrees, getter radians.
- `GetActorOffsets()` / `SetActorOffsets(vector)` — operator offset relative to the gun.
- Enum `CWeaponStatMgun.eAnimBody`, `eAnimLegs`; `GetAnimation(id) → string` / `SetAnimation(id, name)` — operator body/legs animation.
- `GetBaseDispersion(cartridge_k) → number` — base dispersion scaled by a cartridge factor.
- `GetFireDispersion(with_cartridge, for_crosshair) → number` — current fire dispersion.

## CWeaponStatMgun — ammo

- `GetAmmoMagSize() → number` — magazine size.
- `GetAmmoElapsed()` / `SetAmmoElapsed(n)` — rounds in the magazine (setter clamps to 0..mag size).
- `GetAmmoType()` / `SetAmmoType(i)` — ammo type index; setting unloads and reloads the magazine immediately.
- `SetNextAmmoTypeOnReload(i)` — ammo type for the next reload (index taken modulo the type count).

## Deeper

- Registration: `src/xrGame/CarScript.cpp` (`CCar::script_register`), `src/xrGame/helicopter_script.cpp`, `src/xrGame/holder_custom_script.cpp`, `src/xrGame/WeaponStatMgunIR.cpp` (`CWeaponStatMgun::script_register`).
- Getters: `src/xrGame/script_game_object2.cpp` (`CScriptGameObject::get_car`, `get_stmgun`, `get_current_holder`), `src/xrGame/script_game_object.cpp` (`get_helicopter`, `get_custom_holder`).
- Car internals: `src/xrGame/Car.cpp`, `CarInput.cpp` (weapon/velocity), `CarNew.cpp` (scopes), `CarDrone.cpp`.
- Mounted gun: `src/xrGame/WeaponStatMgun.cpp` (`CWeaponStatMgun::Action`, `SetParam`), `WeaponStatMgunFire.cpp` (ammo, states).
- Helicopter: `src/xrGame/Helicopter2.cpp`, `HelicopterMovementManager.cpp`.

## Maintenance

- Re-scan `.def(` lists in the four registration files above; check the `#ifdef CAR_NEW` / `HOLDERCUSTOM_NEW` /
  `STATIONARYMGUN_NEW` blocks still match `build_config_defines.h`.
- Re-check the getter behavior on wrong class (`NODEFAULT` in `get_car` / `get_helicopter` / `get_stmgun`).
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see `lua-api/_overview.md`).
