---
domain: lua-api/conditions
tags: [lua, luabind, lua-api, condition, actor, boosters]
sources: [src/xrGame/ActorCondition_script.cpp, src/xrGame/ActorCondition.h, src/xrGame/ActorCondition.cpp, src/xrGame/EntityCondition.h, src/xrGame/EntityCondition.cpp, src/xrGame/Wound.h, src/xrGame/Wound.cpp, src/xrGame/actor_script.cpp, src/xrServerEntities/alife_space.h, gamedata/scripts/lua_help_ex.script]
related: [lua-api/_overview.md, lua-api/game-object-items.md, lua-api/items.md, lua-api/weapons.md, flows/actor-condition.md, flows/actor-survival-status.md, flows/damage-hit.md, flows/consumables-explosives.md, flows/outfit-helmet.md]
updated: 2026-12-08
verified: code
---

# Lua API — actor condition, boosters, wounds

The actor's condition object: health/power/radiation/psy deltas, satiety and alcohol, boosters, wounds,
movement limits and zone danger. The only accessor is `db.actor:cast_Actor():conditions()`, which returns
a `CActorCondition` (it inherits every `CEntityCondition` member); NPC condition objects are not exposed.
The `Change*` calls add a delta that the engine applies on the next condition update, not instantly.
Health itself is read/written through the game_object (`obj.health`, see lua-api/game-object-items.md and
its siblings).

## Health, power, radiation, psy (CEntityCondition)

- `ChangeHealth(delta)` — queue a health change; negative deltas are dropped while the entity can't be harmed (god mode etc.).
- `GetPower() → number` / `SetPower(v)` — stamina 0..1; `SetPower` writes it immediately.
- `ChangePower(delta)` — queue a stamina change.
- `GetMaxPower() → number` / `SetMaxPower(v)` — stamina cap, clamped to 0.1..1.
- `GetRadiation() → number` / `ChangeRadiation(delta)` — accumulated radiation 0..1 / queue a change.
- `GetPsyHealth() → number` / `ChangePsyHealth(delta)` — psy health 0..1 / queue a change.
- `GetEntityMorale() → number` / `ChangeEntityMorale(delta)` — morale value / queue a change.
- `GetHealthLost() → number` — health removed by the most recent hit.
- `GetWhoHitLastTimeID() → number` — object id of the last attacker.
- `IsLimping() → bool` — power or health below the limping threshold (hysteresis between begin/end values).

## Satiety, alcohol, psy bar (actor)

- `GetSatiety() → number` — actor satiety 0..1.
- `ChangeSatiety(delta)` — queue a satiety change (no-op on non-actor conditions).
- `V_Satiety() → number` — satiety decay rate (`satiety_v`, sleep variant while `actor_is_sleeping` info is set).
- `V_SatietyPower() → number` — stamina regen from satiety (`satiety_power_v`, sleep variant while sleeping).
- `V_SatietyHealth() → number` — health regen from satiety (`satiety_health_v`, sleep variant while sleeping).
- `SatietyCritical() → number` — satiety threshold below which hunger effects start (`satiety_critical`).
- `ChangeAlcohol(delta)` — add to the alcohol level immediately (no-op on non-actor conditions).
- `GetAlcohol() → number` — current alcohol level.
- `GetPsyBar() → number` / `SetPsyBar(v)` — value shown by the HUD psy indicator (clamped 0..1 on display); script-owned, the engine does not update it.

## Boosters

- `CEntityCondition.eBoostHpRestore` 0, `eBoostPowerRestore` 1, `eBoostRadiationRestore` 2, `eBoostBleedingRestore` 3, `eBoostMaxWeight` 4 — restore/weight booster types.
- `CEntityCondition.eBoostRadiationProtection` 5, `eBoostTelepaticProtection` 6, `eBoostChemicalBurnProtection` 7 — protection booster types.
- `CEntityCondition.eBoostBurnImmunity` 8, `eBoostShockImmunity` 9, `eBoostRadiationImmunity` 10, `eBoostTelepaticImmunity` 11, `eBoostChemicalBurnImmunity` 12, `eBoostExplImmunity` 13, `eBoostStrikeImmunity` 14, `eBoostFireWoundImmunity` 15, `eBoostWoundImmunity` 16 — immunity booster types (config keys `boost_*`).
- `SBooster()` — constructor; `fBoostTime` defaults to -1.
- `fBoostTime` (rw, number) — remaining duration in seconds of real time (game time ÷ time factor).
- `fBoostValue` (rw, number) — booster strength added to the matching parameter.
- `m_type` (rw, number) — booster type, one of the `eBoost*` values.
- `ApplyBooster(booster, section) → bool` — apply an SBooster if `fBoostValue > 0`; replaces a same-type booster unless the existing value×time is larger; plays `use_sound` from `section`; always true.
- `BoosterForEach(function(type, time, value) → bool)` — iterate active boosters; return true to stop.
- `ClearAllBoosters()` — remove every active booster and revert its effect.
- `BoostHpRestore(v)` / `BoostPowerRestore(v)` / `BoostRadiationRestore(v)` / `BoostBleedingRestore(v)` — add `v` to the restore rate directly; untracked and never expires, undo with `-v`.
- `BoostMaxWeight(v)` — add `v` to the carry weight boost directly; untracked, never expires.
- `BoostRadiationProtection(v)` / `BoostTelepaticProtection(v)` / `BoostChemicalBurnProtection(v)` — add to the protection boost directly; untracked.
- `BoostBurnImmunity(v)` / `BoostShockImmunity(v)` / `BoostRadiationImmunity(v)` / `BoostTelepaticImmunity(v)` — add to the immunity boost directly; untracked.
- `BoostChemicalBurnImmunity(v)` / `BoostExplImmunity(v)` / `BoostStrikeImmunity(v)` / `BoostFireWoundImmunity(v)` / `BoostWoundImmunity(v)` — add to the immunity boost directly; untracked.

## Wounds & bleeding

- `AddWound(hit_power, hit_type, bone_id) → CWound` — add a wound on a bone (power randomised ×0.5..1.5; existing wound on that bone grows).
- `ClearWounds()` — delete all wounds and stop bleeding.
- `ChangeBleeding(percent)` — heal every wound by `percent` of its size; wounds reduced to zero are destroyed.
- `BleedingSpeed() → number` — summed wound size × bleed factor, clamped 0..10.
- `WoundForEach(function(wound) → bool)` — iterate the actor's wounds as CWound; return true to stop.

## CWound

- `TotalSize() → number` — sum over all hit types.
- `TypeSize(hit_type) → number` — wound size for one hit type.
- `BloodSize() → number` — wound + fire-wound component (the bleeding part).
- `AddHit(hit_power, hit_type)` — add to one hit-type component (clamped).
- `Incarnation(percent, min_wound_size)` — heal the wound proportionally by `percent`.
- `GetBoneNum() → number` / `SetBoneNum(bone_id)` — bone the wound is on.
- `GetParticleBoneNum() → number` / `SetParticleBoneNum(bone_id)` — bone used for the blood particles.
- `GetDestroy() → bool` / `SetDestroy(bool)` — marked for removal on the next wound update.

## Movement limits (actor)

- `IsCantWalk() → bool` — stamina below the can't-walk threshold (hysteresis).
- `IsCantWalkWeight() → bool` — inventory weight above max walk weight (never in god mode); also sets the `eCantWalkWeight` flag.
- `IsCantSprint() → bool` — stamina below the can't-sprint threshold (hysteresis).
- `m_MaxWalkWeight` (rw, number) — base max walk weight (`max_walk_weight`), before outfit/artefact/booster bonuses.
- `m_fJumpPower` (rw, number) — stamina cost of a jump.
- `m_fStandPower` (rw, number) — stamina subtracted per second while standing (`stand_power`).
- `m_fJumpWeightPower` (rw, number) — extra jump stamina cost scaled by relative load (`jump_weight_power`).
- `m_fWalkWeightPower` (rw, number) — extra walking stamina cost scaled by relative load (`walk_weight_power`).
- `m_fOverweightWalkK` (rw, number) — walking load-cost multiplier when overloaded (`overweight_walk_k`).
- `m_fOverweightJumpK` (rw, number) — jump load-cost multiplier when overloaded (`overweight_jump_k`).
- `m_fAccelK` (rw, number) — walking stamina cost multiplier while running (`accel_k`).
- `m_fSprintK` (rw, number) — walking stamina cost multiplier while sprinting (`sprint_k`).

## Zones & environment (actor)

- `CActorCondition.infl_rad` 0, `infl_fire` 1, `infl_acid` 2, `infl_psi` 3, `infl_electra` 4 — influence types for the zone calls.
- `GetZoneDanger(influence_type) → number` — current danger from nearby anomalies of that type, 0..1; 0 plus a log line on a bad type.
- `GetZoneMaxPower(influence_type) → number` — the actor's max power for that influence, the reference zone danger is measured against; 0 plus a log line on a bad type.
- `GetInjuriousMaterialDamage() → number` — damage per second of the injurious material under the actor, 0 otherwise.

## Condition flags (actor)

- `m_condition_flags` (rw, flags16) — bitmask of critical states raised by the engine.
- `CActorCondition.eCriticalPowerReached` 1, `eCriticalBleedingSpeed` 4, `eCriticalSatietyReached` 8, `eCriticalRadiationReached` 16 — critical-state bits.
- `CActorCondition.eWeaponJammedReached` 32, `ePhyHealthMinReached` 64, `eCantWalkWeight` 128, `eCantWalkWeightReached` 256 — event/state bits; `eCriticalMaxPowerReached` (2) exists in C++ but is not exported.

## Deeper

- `src/xrGame/ActorCondition_script.cpp:CActorCondition::script_register` — all registrations plus the `BoosterForEach` / `WoundForEach` / `ClearAllBoosters` / `GetZone*_script` wrappers.
- `src/xrGame/actor_script.cpp:CActor::script_register` — `CActor:conditions()`.
- `src/xrGame/EntityCondition.cpp` (`CEntityCondition::AddWound`, `ChangeBleeding`, `BleedingSpeed`, `UpdateConditionTime`) and `EntityCondition.h` (`EBoostParams`, `SBooster`).
- `src/xrGame/ActorCondition.cpp` (`CActorCondition::ApplyBooster`, `UpdateBoosters`, `BoostParameters`, `IsCantWalkWeight`, `GetZoneMaxPower`).
- `src/xrGame/Wound.cpp` (`CWound`).

## Maintenance

- Re-scan `ActorCondition_script.cpp` (single registration file for SBooster, CWound, CEntityCondition, CActorCondition) and `actor_script.cpp` for the accessor.
- The `condition_flags` export lists `ePhyHealthMinReached` twice and omits `eCriticalMaxPowerReached`; update the flags section if that block changes.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff it against this file (see lua-api/_overview.md).
