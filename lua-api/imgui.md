---
domain: lua-api/imgui
tags: [lua, luabind, lua-api, imgui, ui, debug, dev-tools]
sources: [src/xrGame/script_imgui_script.cpp, src/xrGame/script_imgui_inline.h, src/xrGame/script_imgui.h, src/xrEngine/imgui_base.cpp, src/xrEngine/imgui_base_input.cpp, src/xrGame/GamePersistent.cpp, src/xrGame/Level_input.cpp, src/xrEngine/xr_ioc_cmd.cpp, src/3rd party/imgui/imgui.h, src/3rd party/luabind/out_value_policy.hpp, src/3rd party/luabind/luabind/src/function.cpp, gamedata/scripts/_imgui_groups.script, gamedata/scripts/imgui_helper.script, gamedata/scripts/callbacks_gameobject.script, gamedata/scripts/imgui_shader_bus.script, gamedata/scripts/imgui_lua_debug.script, gamedata/scripts/lua_help_imgui.script]
related: [lua-api/_overview.md, lua-api/math-types.md, lua-api/globals.md, lua-api/input-console.md, flows/ui-debug-tools.md, features/shader-bus.md, flows/lua-callback-lifecycle.md, modlayer/scripting.md]
updated: 2026-12-08
verified: code
---

# Lua API — ImGui

The `ImGui` namespace is a hand-written luabind binding of Dear ImGui 1.91.8 (`ImGui.GetVersion()`), plus
one class of constants per ImGui enum (`ImGuiWindowFlags.NoTitleBar`, ...). Functions keep their C++
names and meaning, so the Dear ImGui docs apply; this file lists what is bound and where the Lua shape
differs. Positions and sizes are `vector2`, colors are `fcolor` (0..1 floats), 3D/4D float widgets take
`vector`/`vector4` (lua-api/math-types.md). ImGui calls are only valid inside the per-frame draw hooks
below.

## Drawing: where scripts submit ImGui calls

- Overlay toggle: the `editor` key binding (`kEDITOR`) opens the overlay, a second press gives it input,
  a third closes it; console `rs_editor` opens it. Esc closes it (unless a text field has focus).
- While the overlay is shown **and a level is loaded**, the engine's main menu bar code calls
  `callbacks_gameobject.on_imgui_render(name)` three times per frame, which sends the script callback
  `imgui_on_render(name)` with name `"MenuFile"` (inside the File menu), `"MenuBar"` (inside the main
  menu bar) and `"Main"` (after the bar, for windows). Not called in the main menu.
- `imgui_on_show` / `imgui_on_hide` script callbacks fire when the overlay opens/closes (level loaded).
- Preferred API is the Lua group manager in `_imgui_groups.script`: `ImGui.Groups.Widget(group, fn)`
  registers `fn` to run when `group` renders; `ImGui.Groups.Add(name)` creates a group. Built-in groups:
  `Main` (overlay windows), `MenuBar` (menu bar items), `Debug` and `Mods` (submenus of the bar), and
  `Unique`, which renders every frame through `AddUniqueCall` even with the overlay hidden (for HUD-like
  windows, e.g. the shader bus HUD).
- Lua-side helpers in `imgui_helper.script`: `ImGui.HelpMarker(text, sameline, offset_x, spacing)`,
  `ImGuiMod` (`Ctrl` 4096, `Shift` 8192, `Alt` 16384, `Super` 32768, add to an `ImGuiKey` for chords),
  and `ImGui_Icon` (Font Awesome glyph strings by name, e.g. `ImGui_Icon.ARROW_UP`).
- Fonts: every `.ttf`/`.otf` in `gamedata/textures/fonts/` is loaded at startup (optional same-name `.ltx`
  with a `[font]` section tunes it); select with `ImGui.PushFont(name)`.

## Binding conventions (how Lua differs from C++)

- **Out-params (`bool*`, `float*`, `float[N]`) are returned, not written back.** The current value is
  passed in the same argument position, and the updated value comes back as an extra return value after
  the function's own result: `local changed, v = ImGui.DragFloat("x", v, 0.1, 0, 10, "%.2f", 0)`;
  `local visible, open = ImGui.Begin("Win", open, 0)`. The vector/fcolor you pass is not modified.
- `bool* p_open` is never NULL from Lua, so `Begin`, `BeginPopupModal`, `BeginTabItem` and the
  `CollapsingHeader(label, visible)` form always show a close button; stop calling them when `open` is false.
- **C++ default arguments do not exist in Lua.** Functions bound once (not overloaded) are called without
  arity checks: an omitted trailing number reads 0, a bool false, a string nil — not the C++ default
  (e.g. `DragFloat` speed becomes 0, `BeginPopupContextItem` flags become 0 = left button). An omitted
  `vector2`/`fcolor` argument is unsafe. Pass every argument, as the shipped scripts do. Overloaded
  functions (listed with `/`) check arity and raise "no matching overload".
- Text functions do no formatting: `Text`/`TextUnformatted` print the string as is, but `TextDisabled`,
  `TextWrapped`, `TextColored`, `LabelText`, `BulletText`, `SetTooltip`, `SetItemTooltip` pass the string
  as a printf format — escape `%` as `%%`. Use `string.format` in Lua for formatting.
- Begin/End pairs follow Dear ImGui rules: call `End()` after every `Begin()`; call `EndCombo`,
  `EndMenu`, `EndPopup`, `EndTable`, `EndTabBar`, `EndTabItem`, `EndListBox`, `EndTooltip` (for
  `BeginItemTooltip`) only when the matching `Begin*` returned true; `TreePop` only after an open `TreeNode`.
- Flags are plain numbers: combine with `bit.bor(...)` or `+` of distinct bits; 0 for none.

## Windows

- `ImGui.Begin(name, open, flags) → bool, bool` — start a window; returns visible, open.
- `ImGui.End()` — end the current window (always, even if `Begin` returned false).
- `ImGui.IsWindowAppearing() → bool`, `ImGui.IsWindowCollapsed() → bool` — current window state.
- `ImGui.IsWindowFocused(flags) → bool`, `ImGui.IsWindowHovered(flags) → bool` — focus/hover tests (`ImGuiFocusedFlags`/`ImGuiHoveredFlags`).
- `ImGui.GetWindowPos() → vector2`, `ImGui.GetWindowSize() → vector2` — current window rect.
- `ImGui.GetWindowWidth() → number`, `ImGui.GetWindowHeight() → number`, `ImGui.GetWindowDpiScale() → number`.
- `ImGui.SetNextWindowPos(pos)` / `(pos, cond)` / `(pos, cond, pivot)` — position the next window (pivot 0..1 per axis).
- `ImGui.SetNextWindowSize(size, cond)` — size the next window (0 = auto on that axis).
- `ImGui.SetNextWindowSizeConstraints(min, max)` — size limits for the next window.
- `ImGui.SetNextWindowContentSize(size)` — content size for the next window's scrolling.
- `ImGui.SetNextWindowCollapsed(collapsed, cond)`, `ImGui.SetNextWindowFocus()` — next window state.
- `ImGui.SetNextWindowScroll(scroll)` — next window scroll (vector2; -1 to leave an axis).
- `ImGui.SetNextWindowBgAlpha(alpha)` — next window background alpha 0..1.
- `ImGui.SetWindowPos(pos, cond)`, `ImGui.SetWindowSize(size, cond)` — move/resize the current window.
- `ImGui.SetWindowCollapsed(collapsed)` / `(collapsed, cond)` / `(name, collapsed, cond)` — collapse current or named window.
- `ImGui.SetWindowFocus()` / `ImGui.SetWindowFocus(name)` — focus current or named window.

## Scrolling

- `ImGui.GetScrollX()`, `ImGui.GetScrollY() → number` — current scroll.
- `ImGui.SetScrollX(x)`, `ImGui.SetScrollY(y)` — set scroll.
- `ImGui.GetScrollMaxX()`, `ImGui.GetScrollMaxY() → number` — maximum scroll.
- `ImGui.SetScrollHereX(ratio)`, `ImGui.SetScrollHereY(ratio)` — scroll so the cursor is at ratio (0 top/left, 0.5 center, 1 bottom/right).
- `ImGui.SetScrollFromPosX(x)` / `(x, ratio)`, `ImGui.SetScrollFromPosY(y)` / `(y, ratio)` — scroll to a local position (ratio default 0.5 in the 1-arg form).

## Style

- `ImGui.PushStyleColor(idx, color)` — push a color for `ImGuiCol` idx; `color` is a packed 0xAABBGGRR number or an `fcolor`.
- `ImGui.PopStyleColor()` / `ImGui.PopStyleColor(count)` — pop one or `count` colors.
- `ImGui.PushStyleVar(idx, value)` — push an `ImGuiStyleVar`; `value` is a number or a vector2 depending on the var.
- `ImGui.PushStyleVarX(idx, x)`, `ImGui.PushStyleVarY(idx, y)` — push one axis of a vector2 style var.
- `ImGui.PopStyleVar()` / `ImGui.PopStyleVar(count)` — pop one or `count` vars.
- `ImGui.GetStyleColor(idx) → fcolor` — current style color.
- `ImGui.PushFont(name)` / `ImGui.PopFont()` — font by lower-case file name (no extension) from `textures/fonts`; unknown name uses the default font.
- `ImGui.GetFontSize() → number` — current font size in pixels.

## Item width, flags, wrapping

- `ImGui.PushItemWidth(w)` / `ImGui.PopItemWidth()` — width of following items (>0 px, <0 right-aligned).
- `ImGui.SetNextItemWidth(w)` — width of the next item only.
- `ImGui.CalcItemWidth() → number` — width the next item would get.
- `ImGui.PushItemFlag(flag, enabled)` / `ImGui.PopItemFlag()` — `ImGuiItemFlags` for following items.
- `ImGui.PushTextWrapPos(x)` / `ImGui.PopTextWrapPos()` — wrap text at local x (0 = window edge).

## Layout and cursor

- `ImGui.Separator()`, `ImGui.NewLine()`, `ImGui.Spacing()` — separators and vertical space.
- `ImGui.SameLine()` / `(offset_x)` / `(offset_x, spacing)` — keep the next item on the same line.
- `ImGui.Dummy(size)` — invisible item of `size`.
- `ImGui.Indent(w)`, `ImGui.Unindent(w)` — indent (0 = style default).
- `ImGui.BeginGroup()` / `ImGui.EndGroup()` — lock horizontal start, treat contents as one item.
- `ImGui.AlignTextToFramePadding()` — align following text baseline with framed widgets.
- `ImGui.GetTextLineHeight()`, `ImGui.GetTextLineHeightWithSpacing()`, `ImGui.GetFrameHeight()`, `ImGui.GetFrameHeightWithSpacing() → number` — line metrics.
- `ImGui.GetCursorPos() → vector2`, `ImGui.SetCursorPos(pos)` — cursor in window-local coordinates.
- `ImGui.GetCursorPosX()`, `ImGui.GetCursorPosY() → number`, `ImGui.SetCursorPosX(x)`, `ImGui.SetCursorPosY(y)` — one axis.
- `ImGui.GetCursorScreenPos() → vector2`, `ImGui.SetCursorScreenPos(pos)` — cursor in screen coordinates.
- `ImGui.GetCursorStartPos() → vector2` — initial cursor position in the window.
- `ImGui.GetContentRegionAvail() → vector2` — space left from the cursor.
- `ImGui.CalcTextSize(text, hide_after_double_hash, wrap_width) → vector2` — size of text (wrap_width -1 = none).
- `ImGui.PushClipRect(min, max, intersect)` / `ImGui.PopClipRect()` — screen-space clip rectangle.

## ID stack

- `ImGui.PushID(str)` / `ImGui.PushID(int)`, `ImGui.PopID()` — scope widget IDs (needed for repeated labels; or use `"label##id"`).
- `ImGui.GetID(str)` / `ImGui.GetID(int) → number` — hash an ID in the current scope.

## Text

- `ImGui.Text(text)` / `ImGui.TextUnformatted(text)` — plain text, no formatting.
- `ImGui.TextColored(color, text)` — text in an `fcolor`.
- `ImGui.TextDisabled(text)`, `ImGui.TextWrapped(text)` — disabled-color / wrapped text.
- `ImGui.LabelText(label, text)` — value + label laid out like a widget.
- `ImGui.BulletText(text)`, `ImGui.Bullet()` — bullet with text / bullet alone.
- `ImGui.SeparatorText(label)` — separator with a caption.
- `ImGui.TextLink(label) → bool` — hyperlink-styled text; true when clicked.
- `ImGui.TextLinkOpenURL(label, url)` — link that opens `url` (or `label` if nil) in the OS browser.

## Buttons and simple widgets

- `ImGui.Button(label)` / `ImGui.Button(label, size) → bool` — clicked; the 1-arg form is a fixed 80x22 button (not auto-size), pass `vector2():set(0, 0)` for auto.
- `ImGui.SmallButton(label) → bool` — button without frame padding.
- `ImGui.InvisibleButton(id)` / `(id, size)` / `(id, size, flags) → bool` — clickable area (1-arg form 80x22); `ImGuiButtonFlags`.
- `ImGui.ArrowButton(id, dir) → bool` — arrow button, `ImGuiDir`.
- `ImGui.Checkbox(label, v) → bool, bool` — pressed, new value.
- `ImGui.RadioButton(label, active) → bool` — clicked (int-pointer form not bound).
- `ImGui.ProgressBar(fraction, size, overlay)` — bar 0..1; `size` vector2 (x < 0 = fill width), `overlay` text or nil.

## Combos, list boxes, selectables

- `ImGui.BeginCombo(label, preview, flags) → bool` / `ImGui.EndCombo()` — dropdown; fill with `Selectable`s, `EndCombo` only if open.
- `ImGui.BeginListBox(label, size) → bool` / `ImGui.EndListBox()` — framed scrolling list.
- `ImGui.Selectable(label, selected, flags, size) → bool` — clicked; selection state is the caller's (`ImGuiSelectableFlags`).

## Drag and slider widgets

- `ImGui.DragFloat(label, v, speed, min, max, format, flags) → bool, number` — changed, value (min = max = 0 means unbounded).
- `ImGui.DragFloat2/3/4(label, vec, speed, min, max, format, flags) → bool, vec` — on vector2 / vector / vector4.
- `ImGui.DragFloatRange2(label, vmin, vmax, speed, min, max, format, format_max, flags) → bool, number, number` — range pair.
- `ImGui.SliderFloat(label, v, min, max, format, flags) → bool, number` — slider; `ImGuiSliderFlags`.
- `ImGui.SliderFloat2/3/4(label, vec, min, max, format, flags) → bool, vec` — on vector2 / vector / vector4.
- `ImGui.SliderAngle(label, rad, deg_min, deg_max, format, flags) → bool, number` — value in radians, shown in degrees.

## Text and number input

- `ImGui.InputText(label, text, capacity, flags, false) → string, bool` — **returns the text first**, then changed; `capacity` = max bytes.
- `ImGui.InputTextMultiline(label, text, capacity, size, flags, false) → string, bool` — multi-line box of `size`.
- `ImGui.InputTextWithHint(label, hint, text, capacity, flags, false) → string, bool` — grey hint when empty.
- `ImGui.InputFloat(label, v, step, step_fast, format, flags) → bool, number` — numeric field (step 0 = no +/- buttons).
- `ImGui.InputFloat2/3/4(label, vec, format, flags) → bool, vec` — on vector2 / vector / vector4.

## Color widgets

- `ImGui.ColorEdit3(label, color, flags)` / `ImGui.ColorEdit4(...) → bool, fcolor` — inline editor; `ImGuiColorEditFlags`.
- `ImGui.ColorPicker3(label, color, flags)` / `ImGui.ColorPicker4(...) → bool, fcolor` — full picker.
- `ImGui.ColorButton(id, color, flags, size) → bool, fcolor` — color swatch button; clicked, unchanged color.

## Trees and collapsing headers

- `ImGui.TreeNode(label) → bool` — expandable node; call `TreePop()` when true.
- `ImGui.TreeNodeEx(label, flags) → bool` — with `ImGuiTreeNodeFlags`.
- `ImGui.TreePush(id)` / `ImGui.TreePop()` — indent + ID scope manually / close a node.
- `ImGui.GetTreeNodeToLabelSpacing() → number` — arrow-to-label width.
- `ImGui.CollapsingHeader(label)` / `(label, flags) → bool` — header, true when open (no TreePop).
- `ImGui.CollapsingHeader(label, visible)` / `(label, visible, flags) → bool, bool` — with close button; open, visible.
- `ImGui.SetNextItemOpen(is_open, cond)` — force next node/header open state.

## Menus

- `ImGui.BeginMenuBar() → bool` / `ImGui.EndMenuBar()` — menu bar of a window created with `ImGuiWindowFlags.MenuBar`.
- `ImGui.BeginMenu(label)` / `ImGui.BeginMenu(label, enabled) → bool` / `ImGui.EndMenu()` — submenu.
- `ImGui.MenuItem(label, shortcut, selected, enabled) → bool, bool` — clicked, new selected; `shortcut` is display text or nil.

## Tooltips

- `ImGui.BeginTooltip() → bool` / `ImGui.EndTooltip()` — free-form tooltip window.
- `ImGui.BeginItemTooltip() → bool` — tooltip when the last item is hovered; `EndTooltip()` if true.
- `ImGui.SetTooltip(text)` — text tooltip now (printf format).
- `ImGui.SetItemTooltip(text)` — text tooltip if the last item is hovered (printf format).

## Popups and modals

- `ImGui.OpenPopup(id)` / `(id, flags)` — mark popup open; `id` is a string or a `GetID` number.
- `ImGui.BeginPopup(id, flags) → bool` / `ImGui.EndPopup()` — popup window, `EndPopup` only if true.
- `ImGui.BeginPopupModal(name, open, flags) → bool, bool` — modal; visible, open (close button always shown).
- `ImGui.CloseCurrentPopup()` — close the popup being drawn.
- `ImGui.OpenPopupOnItemClick(id, flags)` — open on click of the last item; pass `ImGuiPopupFlags.MouseButtonRight` for right-click.
- `ImGui.BeginPopupContextItem(id, flags)`, `ImGui.BeginPopupContextWindow(id, flags)`, `ImGui.BeginPopupContextVoid(id, flags) → bool` — context menus; flags 0 = left button, pass `MouseButtonRight`.
- `ImGui.IsPopupOpen(id)` / `(id, flags) → bool` — popup state.

## Tables

- `ImGui.BeginTable(id, columns, flags, outer_size, inner_width) → bool` / `ImGui.EndTable()` — table; `EndTable` only if true.
- `ImGui.TableSetupColumn(label, flags, width_or_weight, user_id)` — declare a column (`ImGuiTableColumnFlags`).
- `ImGui.TableSetupScrollFreeze(cols, rows)` — freeze leading columns/rows.
- `ImGui.TableHeadersRow()`, `ImGui.TableHeader(label)` — header row from setup / one header cell.
- `ImGui.TableAngledHeadersRow()` — angled header row for `AngledHeader` columns.
- `ImGui.TableNextRow(flags, min_height)` — start a row (`ImGuiTableRowFlags`).
- `ImGui.TableNextColumn() → bool`, `ImGui.TableSetColumnIndex(n) → bool` — move to next / given column; true if visible.
- `ImGui.TableGetColumnCount()`, `ImGui.TableGetColumnIndex()`, `ImGui.TableGetRowIndex() → number` — position queries.
- `ImGui.TableGetColumnName(n) → string`, `ImGui.TableGetColumnFlags(n) → number` — column info (-1 = current column).
- `ImGui.TableGetHoveredColumn() → number` — hovered column, -1 if none.
- `ImGui.TableSetBgColor(target, color, column)` — row/cell background (`ImGuiTableBgTarget`, column -1 = current); the fcolor is packed ARGB but ImGui reads ABGR, so red and blue come out swapped.
- `ImGui.TableSetColumnEnabled(...)` — **broken**: bound to `TableAngledHeadersRow`; it draws an angled header row and ignores arguments.

## Tab bars

- `ImGui.BeginTabBar(id, flags) → bool` / `ImGui.EndTabBar()` — tab bar (see the `ImGuiTabBarFlags` naming bug below).
- `ImGui.BeginTabItem(label, open, flags) → bool, bool` / `ImGui.EndTabItem()` — tab; selected, open (close button always shown).
- `ImGui.TabItemButton(label, flags) → bool` — button-like tab; clicked.
- `ImGui.SetTabItemClosed(label)` — notify a tab was closed programmatically.

## Disabled state and focus

- `ImGui.BeginDisabled()` / `ImGui.BeginDisabled(disabled)`, `ImGui.EndDisabled()` — grey out and block input for enclosed items.
- `ImGui.SetItemDefaultFocus()` — make the last item the default focus of a new window/popup.
- `ImGui.SetKeyboardFocusHere(offset)` — focus the next (offset 0) widget.
- `ImGui.SetNavCursorVisible(b)` — show/hide the keyboard navigation cursor.
- `ImGui.SetNextItemAllowOverlap()` — allow the next item to be overlapped by later ones.

## Item queries

- `ImGui.IsItemHovered(flags) → bool`, `ImGui.IsItemClicked(button) → bool` — last item hovered / clicked (`ImGuiMouseButton`).
- `ImGui.IsItemActive()`, `ImGui.IsItemFocused()`, `ImGui.IsItemVisible() → bool` — last item state.
- `ImGui.IsItemEdited()`, `ImGui.IsItemActivated()`, `ImGui.IsItemDeactivated()`, `ImGui.IsItemDeactivatedAfterEdit()`, `ImGui.IsItemToggledOpen() → bool` — last item transitions.
- `ImGui.IsAnyItemHovered()`, `ImGui.IsAnyItemActive()`, `ImGui.IsAnyItemFocused() → bool` — any item.
- `ImGui.GetItemID() → number` — last item's ID.
- `ImGui.GetItemRectMin()`, `ImGui.GetItemRectMax()`, `ImGui.GetItemRectSize() → vector2` — last item rect (screen space).

## Keyboard and shortcuts

Keys are `ImGuiKey.*` values (ImGui's own key codes, not DIK codes); chords are a key plus `ImGuiMod` bits.

- `ImGui.IsKeyDown(key)`, `ImGui.IsKeyReleased(key) → bool` — key state this frame.
- `ImGui.IsKeyPressed(key)` / `ImGui.IsKeyPressed(key, repeat) → bool` — pressed (1-arg form repeats).
- `ImGui.IsKeyChordPressed(chord) → bool` — key + modifiers pressed.
- `ImGui.GetKeyPressedAmount(key, repeat_delay, rate) → number` — repeat count this frame.
- `ImGui.GetKeyName(key) → string` — display name.
- `ImGui.Shortcut(chord)` / `ImGui.Shortcut(chord, flags) → bool` — routed shortcut test (`ImGuiInputFlags`).
- `ImGui.SetNextItemShortcut(chord, flags)` — bind a shortcut that activates the next item.
- `ImGui.SetItemKeyOwner(key)` / `(key, flags)` — claim a key for the last item.
- `ImGui.SetNextFrameWantCaptureKeyboard(b)` — request/release keyboard capture next frame.

## Mouse

Buttons are `ImGuiMouseButton.Left/Right/Middle` (0/1/2).

- `ImGui.IsMouseDown(btn)`, `ImGui.IsMouseReleased(btn)`, `ImGui.IsMouseDoubleClicked(btn) → bool` — button state.
- `ImGui.IsMouseClicked(btn, repeat) → bool` — clicked this frame.
- `ImGui.IsMouseReleasedWithDelay(btn, delay) → bool` — released, delayed to tell single from double click.
- `ImGui.GetMouseClickedCount(btn) → number` — consecutive click count.
- `ImGui.IsAnyMouseDown() → bool` — any button held.
- `ImGui.GetMousePos() → vector2`, `ImGui.GetMousePosOnOpeningCurrentPopup() → vector2` — screen positions.
- `ImGui.IsMousePosValid(pos) → bool` — `pos` is a valid mouse position (pass a vector2).
- `ImGui.IsMouseHoveringRect(min, max)` / `(min, max, clip) → bool` — mouse inside a screen rect.
- `ImGui.IsMouseDragging(btn, threshold) → bool` — dragging (threshold -1 = default).
- `ImGui.GetMouseDragDelta(btn, threshold) → vector2` — drag offset; `ImGui.ResetMouseDragDelta(btn)` resets it.
- `ImGui.SetNextFrameWantCaptureMouse(b)` — request/release mouse capture next frame.

## Clipboard and version

- `ImGui.GetClipboardText() → string`, `ImGui.SetClipboardText(text)` — OS clipboard.
- `ImGui.GetVersion() → string` — Dear ImGui version string.

## Enum classes

Each class holds plain number constants named like the C++ enum minus its prefix:
`ImGuiWindowFlags_NoTitleBar` → `ImGuiWindowFlags.NoTitleBar`. Only a subset of each C++ enum is bound.

- `ImGuiCond` — `Always`, `Once`, `FirstUseEver`, `Appearing` (for `SetNextWindow*`, `SetNextItemOpen`).
- `ImGuiDir` — `Left`, `Right`, `Up`, `Down`.
- `ImGuiMouseButton` — `Left`, `Right`, `Middle`.
- `ImGuiSortDirection` — `Ascending`, `Descending`.
- `ImGuiTableBgTarget` — `RowBg0`, `RowBg1`, `CellBg`.
- `ImGuiTableRowFlags` — `Headers`.
- `ImGuiButtonFlags` — `MouseButtonLeft`, `MouseButtonRight`, `MouseButtonMiddle`, `EnableNav`.
- `ImGuiWindowFlags` — 23 values, e.g. `NoTitleBar`, `NoResize`, `NoMove`, `AlwaysAutoResize`, `NoBackground`, `MenuBar`, `NoDecoration`, `NoInputs`, `NoDocking`.
- `ImGuiItemFlags` — `NoTabStop`, `NoNav`, `NoNavDefaultFocus`, `ButtonRepeat`, `AutoClosePopups`, `AllowDuplicateId`.
- `ImGuiSelectableFlags` — `NoAutoClosePopups`, `SpanAllColumns`, `AllowDoubleClick`, `Disabled`, `AllowOverlap`, `Highlight`.
- `ImGuiInputTextFlags` — 24 values, e.g. `CharsDecimal`, `EnterReturnsTrue`, `ReadOnly`, `Password`, `AutoSelectAll`; `Callback*` values exist but callbacks are not bound.
- `ImGuiTreeNodeFlags` — 18 values, e.g. `DefaultOpen`, `Framed`, `Leaf`, `OpenOnArrow`, `SpanAvailWidth`.
- `ImGuiPopupFlags` — `MouseButtonLeft` (0), `MouseButtonRight`, `MouseButtonMiddle`, `NoReopen`, `NoOpenOverExistingPopup`, `NoOpenOverItems`, `AnyPopupId`, `AnyPopupLevel`, `AnyPopup`.
- `ImGuiTableFlags` — 35 values, e.g. `Resizable`, `RowBg`, `Borders`, `ScrollY`, `SizingFixedFit`, `Sortable`.
- `ImGuiTableColumnFlags` — 23 values, e.g. `WidthFixed`, `WidthStretch`, `NoSort`, `DefaultHide`; note the typo `PreferSortDescendin`.
- `ImGuiTabItemFlags` — `UnsavedDocument`, `SetSelected`, `NoCloseWithMiddleMouseButton`, `NoPushId`, `NoTooltip`, `NoReorder`, `Leading`, `Trailing`, `NoAssumedClosure`.
- `ImGuiTabBarFlags` — **mislabelled** (names copied from the table-column enum): `Disabled` = Reorderable, `DefaultHide` = AutoSelectNewTabs, `DefaultSort` = TabListPopupButton, `WidthStretch` = NoCloseWithMiddleMouseButton, `WidthFixed` = NoTabListScrollingButtons, `NoResize` = NoTooltip, `NoReorder` = DrawSelectedOverline, `NoHide` = FittingPolicyResizeDown, `NoClip` = FittingPolicyScroll.
- `ImGuiHoveredFlags` — 20 values, e.g. `AllowWhenBlockedByPopup`, `ForTooltip`, `DelayShort`; registered twice, once spelling `_DelayNone`, once `DelayNone`.
- `ImGuiFocusedFlags` — `ChildWindows`, `RootWindow`, `AnyWindow`, `NoPopupHierarchy`, `DockHierarchy`, `RootAndChildWindows`.
- `ImGuiComboFlags` — `PopupAlignLeft`, `HeightSmall`, `HeightRegular`, `HeightLarge`, `HeightLargest`, `NoArrowButton`, `NoPreview`, `WidthFitPreview` (registered twice, identical).
- `ImGuiColorEditFlags` — 24 values, e.g. `NoAlpha`, `NoInputs`, `AlphaBar`, `DisplayHex`, `PickerHueWheel`, `Float`.
- `ImGuiSliderFlags` — `Logarithmic`, `NoRoundToFormat`, `NoInput`, `WrapAround`, `ClampOnInput`, `ClampZeroRange`, `NoSpeedTweaks`, `AlwaysClamp`.
- `ImGuiInputFlags` — repeat/lock/condition flags only: `RepeatRateDefault`, `RepeatUntilRelease`, `LockThisFrame`, `CondHovered`, `CondActive`, ... (no route flags).
- `ImGuiCol` — 58 style color slots, e.g. `Text`, `WindowBg`, `Button`, `ButtonHovered`, `Header`, `FrameBg`, `TableRowBg`.
- `ImGuiStyleVar` — 34 style vars, e.g. `Alpha`, `WindowPadding` (vector2), `WindowRounding`, `FramePadding` (vector2), `ItemSpacing` (vector2).
- `ImGuiKey` — 104 keys: letters `A`..`Z`, digits `_0`..`_9` (leading underscore), `F1`..`F12`, `Enter`, `Escape`, `Tab`, `Space`, arrows (`LeftArrow`, ...), `Keypad0`..`Keypad9`, `LeftCtrl`, `RightShift`, ...; no mouse or gamepad keys, modifiers come from the Lua `ImGuiMod` table.

## Deeper

- `src/xrGame/script_imgui_script.cpp:ScriptImGui::script_register` — the bound function list and enum classes.
- `src/xrGame/script_imgui_inline.h` — `ImGui_*` wrappers (vector2/fcolor adapters, fixed button size, InputText buffer, printf-style text calls).
- `src/xrEngine/imgui_base.cpp` (`xr_imgui::ide::OnFrame`, `ShowMain`, `Show`, font loading) and `imgui_base_input.cpp` — frame loop, render hook names, overlay toggle.
- `src/xrGame/GamePersistent.cpp` (`CGamePersistent::ImGui_OnRender`, `ImGui_OnShow`) — the bridge into `callbacks_gameobject.script`.
- `gamedata/scripts/_imgui_groups.script` — group manager; `imgui_shader_bus.script` and `imgui_lua_debug.script` are working examples.
- `gamedata/scripts/lua_help_imgui.script` — upstream signature listing of the whole binding (Lua return shapes); its `InputText*` argument order is outdated (the code takes `text, capacity, flags, changed`).
- flows/ui-debug-tools.md — the debug tools built on this overlay.

## Maintenance

- Re-scan `ScriptImGui::script_register` and `script_imgui_inline.h` for new functions, changed wrapper defaults (button size, capacity) and enum fixes (`ImGuiTabBarFlags` names, `TableSetColumnEnabled` binding, duplicate `ImGuiComboFlags`/`ImGuiHoveredFlags`).
- If Dear ImGui is upgraded (`IMGUI_VERSION` in `src/3rd party/imgui/imgui.h`), re-check signatures of directly bound `ImGui::` functions.
- Re-check the hook names in `xr_imgui::ide::ShowMain` and the built-in groups in `_imgui_groups.script`.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff (see lua-api/_overview.md).
