---
domain: lua-api/math-types
tags: [lua, luabind, lua-api, math, xrcore, collision]
sources: [src/xrServerEntities/script_fvector_script.cpp, src/xrServerEntities/script_fmatrix_script.cpp, src/xrServerEntities/script_fcolor_script.cpp, src/xrCore/_vector3d.h, src/xrCore/_vector2.h, src/xrCore/_vector4.h, src/xrCore/_matrix.h, src/xrCore/_quaternion.h, src/xrCore/_fbox.h, src/xrCore/_color.h, src/xrEngine/device.h, src/3rd party/luabind/luabind/src/function.cpp, src/3rd party/luabind/luabind/src/class_rep.cpp, src/3rd party/luabind/out_value_policy.hpp]
related: [lua-api/_overview.md, lua-api/globals.md, lua-api/files-config.md, lua-api/script-attachments.md, lua-api/game-object-core.md, lua-api/render-fx.md, lua-api/imgui.md, engine/xrCore.md, features/script-attachments.md]
updated: 2026-12-08
verified: code
---

# Lua API — math types (vector, matrix, quaternion, boxes, color)

Value classes wrapping xrCore math: `vector` (Fvector), `vector2`, `vector4`, `matrix` (Fmatrix),
`quaternion`, `fbox`, `Frect`, `Fobb`/`Fsphere`/`Fcylinder`, `fcolor`. Create with the no-arg constructor
and fill with `:set(...)` (`vector():set(x, y, z)`); constructor arguments are not supported and are
ignored. Engine calls return them (`obj:position()`, `device().cam_dir`, `attachment:bone_shape()`).
All angles are **radians**; heading/pitch/bank follow X-Ray's HPB convention (see `setHPB`).

Caveats that apply to every method here:

- **Most methods mutate `self` and return `self`** (chainable: `v:set(a):sub(b):normalize()`). To keep an
  operand, copy first: `vector():set(a):add(b)`. The ones that return a new value instead are flagged
  "returns number" / "returns vector" below.
- **Arity is only checked for overloaded methods.** The release luabind build skips argument matching when
  a method has a single overload, so a wrong argument count or type is undefined behavior: a missing
  userdata operand is a null dereference (SEH crash, not a Lua error). `vector:crossproduct(a, b)` takes
  **two** operands — calling it with one crashes the game. Overloaded methods (`add`, `set`, ...) reject a
  bad call with a Lua error "no matching overload".
- Methods marked **BOOL** return the number 0 or 1, not a Lua boolean; both are truthy, so test `== 1`.

## vector — fields and construction

- `x`, `y`, `z` (rw, number) — components.
- `vector()` — new vector; set components with `:set(x, y, z)`.
- `vector.generate_orthonormal_basis(dir, up, right)` — static; writes `up`/`right` perpendicular to `dir` (dir need not be unit).
- `vector.generate_orthonormal_basis_normalized(dir, up, right)` — static; normalizes `dir` in place, writes unit `up`/`right`.

## vector — arithmetic (mutate self, return self)

- `set(x, y, z)` / `set(v)` — assign.
- `add(s)` / `add(x, y, z)` / `add(v)` / `add(a, b)` / `add(a, s)` — self += operand, or self = a + b / a + s.
- `sub(...)` — same five overloads as `add`, subtraction.
- `mul(...)` — same five overloads, componentwise multiply.
- `div(...)` — same five overloads, componentwise divide.
- `mad(d, s)` / `mad(p, d, s)` / `mad(d, dv)` / `mad(p, d, dv)` — self += d*s, or self = p + d*s (s number or vector).
- `invert()` / `invert(a)` — negate self, or self = -a.
- `abs(v)` — self = |v| componentwise; one operand required (no zero-arg form).
- `min(v)` / `min(a, b)`, `max(v)` / `max(a, b)` — componentwise min/max into self.
- `clamp(min, max)` / `clamp(v)` — clamp to box, or to symmetric range [-|v|, |v|].
- `average(p)` / `average(p1, p2)` — midpoint of self and p, or of p1 and p2.
- `lerp(p1, p2, t)` — self = p1 + (p2 - p1) * t.
- `inertion(p, v)` — self = self*v + p*(1 - v) (exponential smoothing).
- `crossproduct(a, b)` — self = a × b; two operands required, wrong arity crashes.
- `set_length(l)` — scale to length `l` (zero vector gives NaN).
- `normalize()` / `normalize(v)` — unit length; bound to the safe variant, zero vector stays zero.
- `normalize_safe()` / `normalize_safe(v)` — same as `normalize`.
- `align()` — snap to the nearest horizontal axis (y = 0, x or z = ±1).
- `reflect(dir, norm)` — self = dir reflected about plane normal `norm`.
- `slide(dir, norm)` — self = dir minus its component along `norm`.
- `project(v, other)` / `project(other)` — self = projection of v (or self) onto `other`.
- `setHP(h, p)` — self = unit direction from heading and pitch (radians).

## vector — queries (return number)

- `magnitude() → number` — length.
- `dotproduct(v) → number` — dot product.
- `distance_to(v)` / `distance_to_sqr(v) → number` — 3D distance / squared distance.
- `distance_to_xz(v)` / `distance_to_xz_sqr(v) → number` — horizontal (XZ-plane) distance / squared.
- `getH() → number` — heading of the direction, radians.
- `getP() → number` — pitch of the direction, radians.
- `similar(v, eps) → BOOL` — all components within `eps`; pass `eps` (omitting it reads 0, never similar).

## vector — screen/HUD space (mutate self)

- `hud_to_world()` / `world_to_hud()` — convert a point between HUD-projection space and world space (current camera).
- `hud_to_world_dir()` / `world_to_hud_dir()` — same for a direction (no translation).

## vector2

- `x`, `y` (rw, number) — components.
- `vector2()` — new 2D vector; fill with `:set(x, y)`.
- `set(x, y)` / `set(v)` — assign.
- `add(s)` / `add(x, y)` / `add(v)` / `add(a, b)` / `add(a, s)` — add (mutates self).
- `sub(s)` / `sub(x, y)` / `sub(v)` / `sub(a, s)` / `sub(a, b)` — subtract (mutates self).
- `mul(s)` / `mul(v)`, `div(s)` / `div(v)` — scale / componentwise (mutates self).
- `mad(p, d, r)` — self = p + d*r.
- `abs(v)` — self = |v|; operand required.
- `min(x, y)` / `min(v)`, `max(x, y)` / `max(v)` — componentwise min/max into self.
- `normalize()` — unit length; not zero-safe (zero vector gives NaN).
- `rot90()` — rotate 90°: (x, y) → (y, -x).
- `averageA(p1, p2)` / `averageG(p1, p2)` — self = arithmetic / geometric mean of p1, p2.
- `crossproduct(p) → number` — 2D cross product (scalar); does not mutate.
- `dotproduct(p) → number`, `distance_to(p) → number`, `magnitude() → number` — scalar queries.
- `similar(p, eps) → bool` — both components within `eps`.
- `getH_Y() → number` — heading angle relative to +Y, radians.
- `getH_X() → number` — heading angle relative to +X (`atan2(-y, x)`), radians.

## vector4

- `x`, `y`, `z`, `w` (rw, number) — components.
- `vector4()` — new 4D vector; fill with `:set(x, y, z, w)`.
- `set(x, y, z, w)` / `set(v)` — assign.
- `add(x, y, z, w)` / `add(v)` / `add(s)` / `add(a, b)` / `add(a, s)` — add (mutates self).
- `sub(...)`, `mul(...)`, `div(...)` — same five overloads as `add`.
- `clamp(min, max)` / `clamp(v)` — clamp to range, or to symmetric [-|v|, |v|].
- `lerp(p1, p2, t)` — self = p1 + (p2 - p1) * t.
- `normalize()` — divide by 4D length (zero gives inf/NaN).
- `normalize_as_plane()` — divide all four by the xyz length (plane equation normalization).
- `magnitude() → number` — 4D length.
- `similar(v, eps) → BOOL` — all components within `eps`.

## matrix — fields and setup

Rows are basis vectors: `i` right, `j` up, `k` forward, `c` translation. All setters overwrite or mutate
self and return self.

- `i`, `j`, `k`, `c` (rw, vector) — basis rows / position.
- `_14_`, `_24_`, `_34_`, `_44_` (rw, number) — fourth column (projection terms; 0,0,0,1 for transforms).
- `matrix()` — new matrix; call `:identity()` before use.
- `set(m)` / `set(i, j, k, c)` — copy, or build from four row vectors.
- `identity()` — identity matrix.
- `setHPB(h, p, b)` / `setHPB(v)` — rotation from heading/pitch/bank (radians); vector form uses x=h, y=p, z=b.
- `setXYZ(x, y, z)` / `setXYZ(v)` — rotation from per-axis angles (= `setHPB(y, x, z)`).
- `setXYZi(x, y, z)` / `setXYZi(v)` — as `setXYZ` with all angles negated.
- `rotateX(a)` / `rotateY(a)` / `rotateZ(a)` — overwrite with a rotation about one axis.
- `translate(x, y, z)` / `translate(v)` — overwrite with a pure translation matrix.
- `translate_over(x, y, z)` / `translate_over(v)` — set only the translation row.
- `translate_add(x, y, z)` / `translate_add(v)` — add to the translation row.
- `scale(x, y, z)` / `scale(v)` — overwrite with a scale matrix.
- `mk_xform(q, pos)` — rotation from quaternion plus translation.
- `build_camera_dir(from, dir, up)` — view matrix from eye position, view direction and up.
- `build_projection(fov, aspect, near, far)` — perspective projection (fov radians).
- `getHPB() → vector` — returns heading/pitch/bank (x, y, z) in radians; does not mutate.

## matrix — math

- `mul(a, b)` — self = a * b, full 4x4; `self` must not be `a` or `b` (aliasing corrupts the result).
- `mul(a, s)` / `mul(s)` — self = a * s, or scale all 16 elements by s.
- `div(a, s)` / `div(s)` — element-wise division by s.
- `mul_43(a, b)` — self = a * b treating both as 4x3 affine (faster, no projection); no aliasing.
- `mulA_43(a)` / `mulA_44(a)` — self = a * self (apply `a` after), 4x3 / 4x4.
- `mulB_43(b)` / `mulB_44(b)` — self = self * b (apply `b` before), 4x3 / 4x4.
- `invert()` / `invert(a)` — 4x3 (affine) inverse of self or of `a`.
- `invert_b(a)` — 4x3 inverse of `a` into self; returns self, the C++ success bool is dropped.
- `transpose()` / `transpose(m)` — transpose self, or self = transpose of m.
- `transform(dst, src)` / `transform(v)` — full transform with perspective divide; writes `dst` or `v` in place.
- `transform_tiny(dst, src)` / `transform_tiny(v)` — affine point transform (rotation + translation) into `dst`/`v`.
- `transform_dir(dst, src)` / `transform_dir(v)` — rotate a direction (no translation) into `dst`/`v`.
- `mapXYZ()`, `mapXZY()`, `mapYXZ()`, `mapYZX()`, `mapZXY()`, `mapZYX()` — overwrite with an axis-permutation matrix.
- `mirrorY()`, `mirrorZ()` — overwrite with identity mirrored on that axis (diagonal element -1).
- `mirrorX_over()` / `mirrorY_over()` / `mirrorZ_over()` — set that axis's diagonal element to -1, rest untouched.
- `mirrorX_add()` / `mirrorY_add()` / `mirrorZ_add()` — negate that axis's diagonal element.
- `hud_to_world()` / `world_to_hud()` — convert a HUD-space transform to world space / back (uses the HUD projection).
- `cam_to_world()` — as `hud_to_world` but with the camera-attached projection.
- `custom_to_world(proj)` — as `hud_to_world` with a caller-supplied projection matrix.

## quaternion

- `w`, `x`, `y`, `z` (rw, number) — components.
- `quaternion()` — new quaternion; call `:identity()` or `:set(...)`.
- `set(w, x, y, z)` / `set(q)` — assign (not normalized).
- `set_from_mat(m)` — rotation part of a matrix (named separately because of a luabind overload bug).
- `identity()` — no rotation.
- `rotation(axis, angle)` — from unit axis (vector) and angle (radians).
- `rotation_yaw_pitch_roll(yaw, pitch, roll)` / `rotation_yaw_pitch_roll(v)` — from Euler angles (radians); vector uses x, y, z.
- `mul(q1, q2)` — self = q1 * q2; two operands required.
- `add(q)` / `add(q1, q2)`, `sub(q)` / `sub(q1, q2)` — component add/subtract.
- `normalize()` — unit length.
- `inverse()` / `inverse(q)` — conjugate (negate x, y, z).
- `inverse_with_w()` / `inverse_with_w(q)` — negate all four components.
- `slerp(q0, q1, t)` — spherical interpolation, t in 0..1, shortest path.
- `exp(q)` — quaternion exponential of q into self.
- `magnitude() → number` — returns the **squared** norm (w²+x²+y²+z²), not the length.
- `is_valid() → BOOL` — tests each squared component < 0, so it never reports invalid (not a NaN check).
- `is_unit() → BOOL` — norm is 1 within tolerance.
- `cmp(q, tol) → BOOL` — equal within `tol`; pass `tol` (omitting it reads 0).
- `get_axis_angle(axis, angle) → BOOL` — writes the rotation axis into `axis`; the angle out-param is not returned to Lua.

## fbox (axis-aligned bounding box)

- `min`, `max` (rw, vector) — corners.
- `x1`, `y1`, `z1`, `x2`, `y2`, `z2` (rw, number) — same corners as scalars (min = 1, max = 2).
- `fbox()` — new box.
- `set(min, max)` / `set(x1, y1, z1, x2, y2, z2)` / `set(b)` — assign.
- `setb(center, half)` — box from center and half-extents.
- `null()` — both corners at origin.
- `identity()` — unit box centered at origin (±0.5).
- `invalidate()` — inverted infinite box, ready to grow with `modify`.
- `is_valid() → bool` — max ≥ min on every axis.
- `modify(p)` / `modify(x, y, z)` — grow to include a point.
- `modify(b, m)` — grow to include box `b`'s eight corners transformed by matrix `m`.
- `merge(b)` / `merge(b1, b2)` — union with b, or self = union of b1, b2.
- `xform(b, m)` / `xform(m)` — self = AABB of (b or self) transformed by `m`.
- `grow(s)` / `grow(v)`, `shrink(s)` / `shrink(v)` — expand/contract each side by s (or per-axis v).
- `scale(s)` — grow by fraction of size (0.1 → 110%, -0.1 → 90%).
- `add(p)` / `add(b, p)`, `sub(p)`, `offset(p)` — translate by a vector.
- `contains(x, y, z)` / `contains(p)` / `contains(b) → bool` — point or whole box inside.
- `intersect(b) → bool` — boxes overlap.
- `similar(b) → bool` — corners equal within a small epsilon.
- `getsize(v)` — writes max - min into `v`.
- `getradius(v)` / `getradius() → number` — half-extents into `v`, or their length.
- `getvolume() → number` — volume.
- `getcenter(v)` — writes the center into `v`; returns self.
- `get_CD(center, half)` — writes center and half-extents; returns self.
- `getsphere(center, r)` — writes the center; the radius out-param is not returned to Lua (use `getradius()`).
- `getpoint(i, v)` — writes corner `i` (0..7) into `v`.
- `pick(start, dir) → bool` — ray hits the box.
- `pick2(origin, dir, hit) → number` — ray test, writes hit point; 0 miss, 1 origin inside, 2 hit from outside.

## Frect (2D rectangle)

- `lt`, `rb` (rw, vector2) — left-top and right-bottom corners.
- `x1`, `y1`, `x2`, `y2` (rw, number) — same corners as scalars.
- `Frect()` — new rectangle.
- `set(x1, y1, x2, y2)` — assign.

## Fobb, Fsphere, Fcylinder (collision shapes)

Read-only shapes, obtained from `script_attachment:bone_shape(id, local)` (table field `obj`); a
script-made one cannot be filled since all fields are read-only. Intersection tests are volume overlap.

- `Fobb()` / `Fsphere()` / `Fcylinder()` — empty shape.
- `translate`, `halfsize` (ro, vector) — Fobb center and half-extents (rotation is not exposed).
- `pos` (ro, vector), `radius` (ro, number) — Fsphere center and radius.
- `center`, `direction` (ro, vector), `height`, `radius` (ro, number) — Fcylinder axis, full height, radius.
- `intersect_box(obb) → bool` — overlap with an Fobb (all three shape classes).
- `intersect_sphere(sphere) → bool` — overlap with an Fsphere (all three shape classes).
- `intersect_cylinder(cyl) → bool` — overlap with an Fcylinder (all three shape classes).

## fcolor

Float RGBA color, components 0..1. Used by ImGui colors and `ini_file:w_fcolor`.

- `r`, `g`, `b`, `a` (rw, number) — channels, 0..1.
- `fcolor()` — new color; fill with `:set(...)`.
- `set(r, g, b, a)` / `set(c)` / `set(argb)` — from floats, another fcolor, or a packed 0xAARRGGBB number.

## Deeper

- `src/xrServerEntities/script_fvector_script.cpp:CScriptFvector::script_register` — vector, vector2, vector4, fbox, Frect, Fobb, Fsphere, Fcylinder (and the shape-intersection helpers).
- `src/xrServerEntities/script_fmatrix_script.cpp:CScriptFmatrix::script_register` — matrix, quaternion (`get_matrix_hpb`).
- `src/xrServerEntities/script_fcolor_script.cpp:CScriptFcolor::script_register` — fcolor.
- `src/xrCore/_vector3d.h`, `_vector2.h`, `_vector4.h`, `_matrix.h`, `_quaternion.h`, `_fbox.h`, `_color.h` — the C++ semantics.
- `src/xrEngine/device.h` (`CRenderDevice::hud_to_world`, `world_to_hud`, `cam_to_world`) — HUD/world conversions.
- `src/3rd party/luabind/luabind/src/function.cpp:function_dispatcher` and `class_rep.cpp` — the single-overload no-check path behind the arity crashes.

## Maintenance

- Re-scan `CScriptFvector::script_register`, `CScriptFmatrix::script_register` and `CScriptFcolor::script_register` for added `.def`s.
- If `LUA_DEBUG` builds become the norm, re-check the arity caveat (`LUABIND_NO_ERROR_CHECKING` in `src/3rd party/luabind/config.hpp`).
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff (see lua-api/_overview.md).
