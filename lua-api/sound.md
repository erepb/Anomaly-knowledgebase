---
domain: lua-api/sound
tags: [lua, luabind, lua-api, sound, ai]
sources: [src/xrGame/script_sound_script.cpp, src/xrGame/script_sound.cpp, src/xrGame/script_sound.h, src/xrGame/script_sound_inline.h, src/xrGame/script_sound_info_script.cpp, src/xrGame/script_sound_info.h, src/xrGame/script_game_object_use2.cpp, src/xrServerEntities/script_sound_type_script.cpp, src/xrServerEntities/ai_sounds.h, src/xrSound/SoundRender_Emitter_StartStop.cpp]
related: [lua-api/_overview.md, lua-api/render-fx.md, lua-api/level.md, lua-api/game-object-npc.md, flows/sound-music.md, engine/sound.md, flows/ai-perception.md]
updated: 2026-12-08
verified: code
---

# Lua API — sound objects, sound types, monster sound memory

`sound_object(file[, snd_type])` plays a `.ogg` from `$game_sounds$` (path relative to `sounds\`,
without extension); a missing file logs an error and falls back to `$no_sound`. The `snd_type`
argument makes AI hear the sound as that type. Keep the Lua object alive while it plays. Every `play*`
call first asks the optional global hook `_G.COnBeforePlayScriptSound(file, pos, obj)`; a returned
`{ volume_mult = n }` scales the volume, 0 vetoes the play. Level-wide sound controls (volumes, ambient
iteration) are in `lua-api/level.md`.

## sound_object — playing

- `sound_object(file)` / `sound_object(file, snd_type)` — load a sound, optionally tagged with an AI sound type.
- Enum `sound_object.looped`, `sound_object.s2d`, `sound_object.s3d` — play flags (combine looped with s2d/s3d via addition); s3d is 0.
- `play(obj[, delay[, flags]])` — play attached to `obj` (nil allowed) after `delay` seconds.
- `play_at_pos(obj, vector[, delay[, flags]])` — play at a world position (`obj` is the source, may be nil).
- `play_no_feedback(obj, flags, delay, pos, volume, freq)` — fire-and-forget play; cannot be stopped or queried afterwards.
- `attach_tail(file)` — queue another sound file to play after this one.
- `stop()` — stop now.
- `stop_deffered()` — fade out, then stop.
- `playing() → bool` — sound is currently playing.
- `length() → number` — sound length in ms.

## sound_object — parameters of a playing sound

Getters log "Sound was not launched" and return 0 (or a zero vector) when the sound is not playing;
`min_distance` / `max_distance` setters are no-ops then.

- `volume` (rw, number) — volume multiplier.
- `frequency` (rw, number) — playback frequency (pitch) multiplier.
- `min_distance` / `max_distance` (rw, number) — 3D attenuation range in metres.
- `position` (rw, vector) — position of the playing sound.
- `get_position() → vector` / `set_position(vector)` — same as the `position` property.

## sound_params — raw emitter parameters

- `position` (rw, vector), `volume` (rw, number), `frequency` (rw, number), `min_distance` (rw, number), `max_distance` (rw, number) — fields of an engine `CSound_params`.

## snd_type — AI sound type bits

Bit flags (`ESoundTypes`). Five category bits — `snd_type.weapon`, `item`, `monster`, `anomaly`, `world` — combine
with action bits (`pick_up`, `drop`, `hide`, `take`, `use`, `shoot`, `empty`, `bullet_hit`, `reload`, `die`,
`injure`, `step`, `talk`, `attack`, `eat`, `idle`, `object_break`, `object_collide`, `object_explode`,
`ambient`). Pre-combined values: `item_pick_up`, `item_drop`, `item_hide`, `item_take`, `item_use`;
`weapon_shoot`, `weapon_empty`, `weapon_bullet_hit`, `weapon_reload`; `monster_die`, `monster_injure`,
`monster_step`, `monster_talk`, `monster_attack`, `monster_eat`; `anomaly_idle`; `world_object_break`,
`world_object_collide`, `world_object_explode`, `world_ambient`. `snd_type.no_sound` is 0.

## SoundInfo — a monster's remembered sound (`monster:get_sound_info()`)

Returned by `get_sound_info()` on a monster (non-monsters log an error); all fields stay 0/nil when the
monster remembers no sound.

- `who` (rw, game_object|nil) — source of the sound, nil if gone.
- `danger` (rw, number) — 1 if the sound is considered dangerous, else 0.
- `position` (rw, vector) — where the sound was heard.
- `power` (rw, number) — perceived sound power.
- `time` (rw, number) — when it was heard (game time, ms).
- `type` (rw, number) — `snd_type` bits of the sound.
- `count` (rw, number) — number of sounds currently remembered.

## Deeper

- `src/xrGame/script_sound.cpp` (`CScriptSound::Play`, `PlayAtPos`, `PlayNoFeedback`, `script_sound_hook_volume_mult`).
- `src/xrGame/script_sound_inline.h` (setters, `Length`, `IsPlaying`).
- `src/xrServerEntities/ai_sounds.h` (`ESoundTypes` bit layout).
- `src/xrGame/script_game_object_use2.cpp` (`CScriptGameObject::GetSoundInfo`).

## Maintenance

- Re-scan `script_sound_script.cpp`, `script_sound_info_script.cpp`, `script_sound_type_script.cpp`.
- Confirm the hook name `_G.COnBeforePlayScriptSound` in `script_sound.cpp`.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` (see `lua-api/_overview.md`).
