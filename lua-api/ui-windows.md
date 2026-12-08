---
domain: lua-api/ui-windows
tags: [lua, luabind, lua-api, ui, xml, widgets]
sources: [src/xrGame/ui/UIWindow_script.cpp, src/xrGame/ui/UIScriptWnd_script.cpp, src/xrGame/ui/uiscriptwnd_script2.cpp, src/xrGame/ui/uiscriptwnd_script.h, src/xrGame/ui/UIScriptWnd.cpp, src/xrGame/ui/UIStatic_script.cpp, src/xrGame/ui/UIButton_script.cpp, src/xrGame/ui/UIComboBox_script.cpp, src/xrGame/ui/UIEditBox_script.cpp, src/xrGame/ui/UIListBox_script.cpp, src/xrGame/ui/UIMessageBox_script.cpp, src/xrGame/ui/UIProgressBar_script.cpp, src/xrGame/ui/UIPropertiesBox_script.cpp, src/xrGame/ui/UITabControl_script.cpp, src/xrGame/ui/UIActorMenu_script.cpp, src/xrGame/ScriptXMLInit.cpp, src/xrGame/ScriptXMLInit.h, src/xrGame/ui_export_script.cpp, src/xrGame/ui/UIWindow.h, src/xrGame/ui/UIStatic.h, src/xrGame/UI3dStatic.h, src/xrGame/ui/UIPropertiesBox.h, src/xrGame/ui/UITabControl.h, gamedata/scripts/lua_help_ex.script]
related: [lua-api/_overview.md, lua-api/ui-game-screens.md, lua-api/globals.md, lua-api/multiplayer-legacy.md, flows/hud-ui-load.md, flows/gameplay-ui-screens.md, flows/actor-menu-inventory-ui.md, flows/pda-tabs.md, flows/ui-scaling.md, flows/dxml-xml-interception.md, flows/options-runtime.md]
updated: 2026-12-08
verified: code
---

# Lua API — UI windows & widgets

The widget toolkit scripts build their own UI with: the `CUIWindow` base, the Lua-subclassable dialog
`CUIScriptWnd`, statics/text, buttons, spins, track bars, edit/combo/list boxes, scroll views, tab
controls, progress bars, context menus (`CUIPropertiesBox`), frames, hints, message boxes, and
`CScriptXmlInit`, which builds any of them from a `configs/ui/*.xml` node. A script dialog is a Lua class
deriving from `CUIScriptWnd` (`class "my_wnd" (CUIScriptWnd)`, then `CUIScriptWnd.__init(self)`); widgets
are created with `CScriptXmlInit` `Init*` calls (or plain constructors), and the dialog is opened with
`wnd:ShowDialog(true)`. Every class below inherits `CUIWindow`'s methods; a window returned as a plain
`CUIWindow` (e.g. `FindChild`) must be `cast_*`ed before calling subclass methods. Coordinates are UI
units (1024x768 virtual space, see `flows/ui-scaling.md`); colors are ARGB numbers (`GetARGB(a, r, g, b)`).
Engine-owned screens (HUD, actor menu, PDA, main menu) are in `lua-api/ui-game-screens.md`; the free
helpers `GetARGB`/`ClrGet*`/`ClrSet*`, `GetFont*`, `Get/SetCursorPosition`, `Get/SetCursorVisible` and
`FitInRect` are in `lua-api/globals.md`.

## CUIWindow — base: tree & lifetime

- `CUIWindow()` — creates an empty container window.
- `AttachChild(wnd)` — adds `wnd` as child; ownership passes to the engine (Lua must not keep it as owner). Duplicate attach is logged and ignored.
- `AttachChildKeepOwner(wnd)` — adds a child but Lua keeps ownership of the object.
- `DetachChild(wnd)` — removes a child (asserts if it is not one); deletes it if auto-delete.
- `FindChild(name) → CUIWindow` — depth-first search (self included) by window name; nil if not found.
- `SetAutoDelete(bool)` / `IsAutoDelete() → bool` — whether the parent deletes this child when detached/destroyed.
- `WindowName() → string` / `SetWindowName(name)` — window name used by `FindChild`, `Register` and `AddCallback`.
- `Update()` — runs one update of the window and its children (normally called by the engine).

## CUIWindow — geometry, visibility, input

- `SetWndRect(Frect)` / `SetWndPos(vector2)` / `SetWndSize(vector2)` — set position/size relative to the parent.
- `GetWndPos() → vector2` — position relative to the parent.
- `GetWidth() → number` / `GetHeight() → number` — window size.
- `GetAbsoluteRect(Frect)` — fills the passed `Frect` with the window's absolute screen-space rect.
- `Show(bool)` / `IsShown() → bool` — show/hide (also enables/disables); ignored while hide-locked.
- `Enable(bool)` / `IsEnabled() → bool` — enable/disable input without hiding.
- `SetHideLock(bool)` / `GetHideLock() → bool` — while locked the window is hidden and `Show(true)` is ignored.
- `IsCursorOverWindow() → bool` — cursor is over the window this frame.
- `FocusReceiveTime() → number` — `Device.dwTimeGlobal` (ms) when the window got cursor focus, 0 when it has none.
- `SetMouseCapture(bool)` / `IsMouseCapturer() → bool` — take/release the mouse: gets mouse actions from outside its rect and `OnMouseMoveRelative` deltas; releases restore the previous holder.
- `EnableClip(bool)` / `IsClipEnabled() → bool` — clip textured children to a rect (text and frame lines are not clipped).
- `SetClipRect(Frect)` / `ResetClipRect()` — absolute clip rect (empty rect refused with a log); without one the window rect is used.
- `SetPPMode()` / `ResetPPMode()` — register/unregister the window for main-menu post-process drawing (hides it).

## CUIWindow — casts

- `cast_3tButton`, `cast_ActorMenu`, `cast_Button`, `cast_CheckButton`, `cast_ComboBox`, `cast_CustomEdit`, `cast_CustomSpin`, `cast_DialogWnd`, `cast_EditBox`, `cast_FrameLineWnd`, `cast_FrameWindow`, `cast_Hint`, `cast_HudStatesWnd`, `cast_ListBox`, `cast_ListBoxItem`, `cast_ListBoxItemMsgChain`, `cast_MMShniaga`, `cast_MainIngameWnd`, `cast_MapInfo`, `cast_MapList`, `cast_MessageBox`, `cast_MessageBoxEx`, `cast_MessagesWindow`, `cast_MotionIcon`, `cast_PdaWnd`, `cast_ProgressBar`, `cast_PropertiesBox`, `cast_ScriptWnd` (→ `CUIScriptWnd`), `cast_ScrollView`, `cast_ServerList`, `cast_SleepStatic`, `cast_SpinFlt`, `cast_SpinNum`, `cast_SpinText`, `cast_Static`, `cast_TabButton`, `cast_TabControl`, `cast_TextWnd`, `cast_TrackBar`, `cast_BinocularsVision` ‡ — `wnd:cast_X()` returns the window as that class, nil if it is not one.

## Dialogs: CUIDialogWnd, CDialogHolder

- `ShowDialog(hide_indicators)` — opens the dialog on the current holder (main menu if active, else the game HUD); no-op if shown. The bool hides HUD indicators.
- `HideDialog()` — closes the dialog if shown.
- `GetHolder() → CDialogHolder` — holder the dialog was started on; nil before `ShowDialog`.
- `AllowMovement(bool)` — let the actor keep moving while the dialog is open (default false).
- `AllowCursor(bool)` / `AllowCenterCursor(bool)` — show the cursor / center it when opened.
- `AllowWorkInPause(bool)` — keep updating and taking input while the game is paused.
- `CDialogHolder:AddDialogToRender(wnd)` — draw and update `wnd` every frame without making it modal (shows it); duplicates ignored.
- `CDialogHolder:RemoveDialogToRender(wnd)` — stop drawing `wnd`; hides and disables it, drops input focus if it had it.

## CUIScriptWnd — Lua dialog base

Lua class base (`CUIDialogWndEx`, bases `CUIDialogWnd`); override the virtuals below in the Lua class and
call the base (`CUIScriptWnd.OnKeyboard(self, dik, action)`) for default handling.

- `CUIScriptWnd()` — constructor; call `CUIScriptWnd.__init(self)` from the Lua `__init`.
- `Register(wnd, name)` — names a child and routes its UI messages to this dialog (needed for `AddCallback`).
- `AddCallback(name, event, func, self)` — on `ui_events` `event` from registered child `name`, calls `func(self)`; re-adding the same pair replaces it. The 4th arg is required.
- `OnKeyboard(dik, action) → bool` — virtual: key event (`action` is `ui_events.WINDOW_KEY_PRESSED`/`_RELEASED`); return true if handled.
- `OnMouse(x, y, action) → bool` — virtual: mouse event at UI coords with a `ui_events.WINDOW_*` action; return true if handled.
- `OnMouseMoveRelative(dx, dy)` — virtual: cursor delta in UI units while the window holds mouse capture.
- `Update()` — virtual: per-frame update; call the base to update children.
- `Dispatch(cmd, param) → bool` — virtual: generic command hook (base returns true).
- `Load(xml_name) → bool` — no-op, always true (legacy).

## Statics & text

- `CUIStatic()` — textured window with a text line (`CUIButton` and others derive from it).
- `InitTexture(name)` / `InitTextureEx(name, shader)` — set the texture (or texture-atlas id) and optional shader (default `hud\default`).
- `SetTextureRect(Frect)` / `GetTextureRect() → Frect` — source rect inside the texture, in texture pixels.
- `SetTextureColor(color)` / `GetTextureColor() → number` — texture tint (ARGB).
- `SetStretchTexture(bool)` / `GetStretchTexture() → bool` — stretch the texture to the window size.
- `SetCoverTexture(bool)` / `GetCoverTexture() → bool` — scale to cover the window keeping aspect (crops).
- `TextControl() → CUILines` — the static's text object (use it to set text, font, color).
- `AdjustHeightToText()` / `AdjustWidthToText()` — resize the window to fit the current text.
- `EnableHeading(bool)` / `SetHeading(radians)` / `GetHeading() → number` — rotate the texture.
- `SetConstHeading(bool)` / `GetConstHeading() → bool` — on map-spot statics: keep the set heading instead of following the object's direction.
- `SetHeadingPivot(pivot, offset, fixedLT)` / `ResetHeadingPivot()` — rotation centre and quad offset (vector2, window units); `fixedLT` keeps top-left in place.
- `SetOnlyHeadingPivot(vector2)` / `GetOnlyHeadingPivot() → vector2` — set/get just the pivot.
- `SetOnlyHeadingOffset(vector2)` / `GetOnlyHeadingOffset() → vector2` — set/get just the offset.
- `SetLineTo(x1, y1, x2, y2, thickness) → number` — size, place and rotate the static as a segment between two parent-space points; returns its length.
- `SetColorAnimation(name, flags, delay)` — play a light-anim color; flags bits 1 cyclic, 2 alpha only, 4 text color, 8 texture color (4 or 8 required, else assert); `""` clears.
- `ResetColorAnimation()` / `RemoveColorAnimation()` — restart the animation / remove it.
- `CUILines:SetText(str)` / `SetTextST(string_id)` / `GetText() → string` — set raw / translated text, read it.
- `CUILines:SetFont(CGameFont)` / `SetTextColor(color)` / `SetElipsis(bool)` — font (`GetFontSmall()`, …), color, ellipsis on overflow.
- `CUITextWnd()` — text-only window (no texture).
- `CUITextWnd:SetText(str)` / `SetTextST(string_id)` / `GetText() → string` — set raw / translated text, read it.
- `CUITextWnd:SetFont(CGameFont)` / `GetFont() → CGameFont` — text font.
- `CUITextWnd:SetTextColor(color)` / `GetTextColor() → number` — text color.
- `CUITextWnd:SetTextAlignment(CGameFont.alLeft|alRight|alCenter)` / `SetVTextAlignment(0 top|1 center|2 bottom)` — horizontal / vertical alignment.
- `CUITextWnd:SetTextComplexMode(bool)` — multi-line word-wrapped parsing (needed for wrapping and height fitting).
- `CUITextWnd:SetEllipsis(bool)` / `SetTextOffset(x, y)` — ellipsis on overflow; text offset inside the window.
- `CUITextWnd:AdjustHeightToText()` / `AdjustWidthToText()` — resize the window to fit the text.
- `CUITextWnd:GetTextWidth(per_line) → number` ‡ / `GetTextHeight(per_line) → number` ‡ — text extent; `per_line` divides by the line count.
- `CUITextWnd:GetTextSize(per_line_w, per_line_h) → vector2` ‡ — both extents at once.
- `CGameFont.alLeft` (0), `alRight` (1), `alCenter` (2) — horizontal alignment constants.
- `CUI3dStatic()` — static that renders a 3D model as an icon.
- `CUI3dStatic:SetObject(game_object)` — show that object's visual (nil clears).
- `CUI3dStatic:SetVisual(model_path)` — show a model loaded by path instead of an object.
- `CUI3dStatic:SetRotation(h, p, b)` / `SetScale(scale)` — model orientation (radians) and fit multiplier (1 fills the icon).
- `CUISleepStatic()` — the sleep dialog's day/night clock static (no extra methods).

## Buttons, check boxes, spins, track bars

- `CUIButton()` / `CUI3tButton()` — push button / three-state textured button (no extra methods; text via `TextControl()`, click via `ui_events.BUTTON_CLICKED`).
- `CUITabButton()` — button used inside `CUITabControl`.
- `CUICheckButton()` — check box.
- `CUICheckButton:GetCheck() → bool` / `SetCheck(bool)` — checked state.
- `CUICheckButton:SetVisualState(state)` — force the drawn state: -1 automatic, 0 enabled, 1 disabled, 2 highlighted, 3 touched.
- `CUICheckButton:SetDependControl(wnd)` — `wnd` is enabled only while the box is checked.
- `CUISpinNum()` / `CUISpinFlt()` / `CUISpinText()` — integer / float / text-list spin boxes (values bound to options via XML).
- `CUICustomSpin:GetText() → string` — current displayed value of any spin.
- `CUITrackBar()` — slider.
- `CUITrackBar:GetIValue() → number` / `SetIValue(n)` / `GetFValue() → number` / `SetFValue(f)` — integer / float value.
- `CUITrackBar:SetOptIBounds(min, max)` / `SetOptFBounds(min, max)` — value range (integer / float slider).
- `CUITrackBar:SetStep(step)` — step size (floored for integer sliders).
- `CUITrackBar:GetInvert() → bool` / `SetInvert(bool)` — reversed direction.
- `CUITrackBar:GetCheck() → bool` / `SetCheck(bool)` — integer slider used as a toggle (value at max / min).
- `CUITrackBar:SetCurrentValue()` — reload the value from the console variable it is bound to.

## Edit boxes

- `CUIEditBox()` — single-line text input.
- `CUIEditBox:InitTexture(texture)` — background texture.
- `CUICustomEdit:SetText(str)` / `GetText() → string` — content.
- `CUICustomEdit:CaptureFocus(bool)` — give/take keyboard focus (needs a parent window).
- `CUICustomEdit:SetNextFocusCapturer(edit)` — edit box that receives focus on Tab.
- Commit (Enter) raises `ui_events.EDIT_TEXT_COMMIT`.

## Combo boxes

- `CUIComboBox()` — drop-down list; usually built with `InitComboBox` (items must be added after init).
- `AddItem(text, id) → CUIListBoxItem` — appends an entry carrying integer `id`.
- `ClearList()` — removes all entries.
- `GetText() → string` / `SetText(str)` — text shown in the closed box.
- `GetTextOf(index) → string` — text of the entry at 0-based index, `""` if out of range.
- `CurrentID() → number` — `id` of the selected entry.
- `GetCurrentIdx() → number` / `SetCurrentIdx(index)` — selected 0-based index.
- `disable_id(id)` / `enable_id(id)` — hide/show an entry id when the list is (re)built from its option token.
- `SetListLength(rows)` — drop-down height in rows; can be set once only (asserts).
- `SetVertScroll(bool)` — always show the list's scroll bar.
- `SetCurrentOptValue()` — rebuild entries and selection from the bound console variable's token list.

## List boxes & scroll views

- `CUIScrollView()` — vertically scrolling container.
- `CUIScrollView:AddWindow(wnd, auto_delete)` / `RemoveWindow(wnd)` / `Clear()` — add, remove, remove all (Clear scrolls to top).
- `CUIScrollView:ScrollToBegin()` / `ScrollToEnd()` — jump to top / bottom.
- `CUIScrollView:GetMinScrollPos()` / `GetMaxScrollPos()` / `GetCurrentScrollPos() → number` / `SetScrollPos(n)` — scroll range and position.
- `CUIScrollView:SetFixedScrollBar(bool)` — always draw the scroll bar (otherwise only on overflow).
- `CUIListBox()` — scroll view of selectable `CUIListBoxItem` rows.
- `CUIListBox:AddTextItem(text) → CUIListBoxItem` — appends a text row.
- `CUIListBox:AddExistingItem(item)` — appends a pre-built item (e.g. a Lua subclass); the list takes ownership.
- `CUIListBox:GetSize() → number` — number of rows.
- `CUIListBox:GetItem(index) → CUIWindow` / `GetItemByIndex(index) → CUIListBoxItem` — row at 0-based index, nil if out of range.
- `CUIListBox:GetSelectedItem() → CUIListBoxItem` / `GetSelectedIndex() → number` / `SetSelectedIndex(n)` — selection.
- `CUIListBox:RemoveItem(wnd)` / `RemoveAll()` — remove one row / all rows.
- `CUIListBox:SetItemHeight(h)` / `GetItemHeight() → number` — default row height.
- `CUIListBox:ShowSelectedItem(bool)` — actually `CUIWindow:Show` on the list (misnamed binding).
- `CUIListBoxItem(height)` — row; subclassable from Lua (`class "x" (CUIListBoxItem)`).
- `CUIListBoxItem:GetTextItem() → CUITextWnd` — the row's main text.
- `CUIListBoxItem:AddTextField(text, width) → CUITextWnd` / `AddIconField(width) → CUIStatic` — append a column.
- `CUIListBoxItem:SetTextColor(color)` — row text color.
- `CUIListBoxItem:GetTAG() → number` / `SetTAG(n)` — per-row u32 id (set by `CUIPropertiesBox:AddItem(str, id)`).
- `CUIListBoxItemMsgChain(height)` — row variant used for message chains; subclassable.
- Selection raises `ui_events.LIST_ITEM_SELECT` / `LIST_ITEM_CLICKED`.

## Tab controls

- `CUITabControl()` — tab strip; usually built with `InitTab`.
- `AddItem(tab_button)` / `AddItem(name, texture, pos, size) → bool` — add a button (control takes ownership) / legacy add without an id.
- `AddTab(id, caption, after_id) → bool` — insert an id-aware tab after `after_id` (`""`/unknown appends), copying the strip's art; false on an empty strip. PDA dynamic tabs use it via `pda_dynamic_tabs.script`.
- `SetTabIcon(id, art) → bool` — draw an icon over tab `id` (`art_e/_d/_h/_t` states); false if tab or art unknown; re-apply after `AddTab`.
- `RecalcScroll()` — recompute strip geometry; overflow scrolling engages when tabs do not fit.
- `RemoveAll()` — remove all tabs.
- `GetActiveId() → string` / `SetActiveTab(id)` — active tab id; changing it raises `ui_events.TAB_CHANGED`.
- `GetTabsCount() → number` — number of tabs.
- `GetButtonById(id) → CUITabButton` — tab button, nil if unknown.
- `GetEnabled() → bool` / `SetEnabled(bool)` — keyboard accelerators on/off (not the window enable flag).

## Progress bars

- `CUIProgressBar()` — bar; usually built with `InitProgressBar`.
- `SetRange(min, max)` / `GetRange_min() → number` / `GetRange_max() → number` — value range.
- `SetProgressPos(v)` / `GetProgressPos() → number` — target value (clamped); the drawn bar eases toward it.
- `SetProgressPosInstant(v)` — set target and drawn value at once.
- `SetSnapNoDelay(bool)` / `GetSnapNoDelay() → bool` — always draw the target value with no easing.
- `SnapProgressPos()` — snap the drawn value to the target once.
- `GetProgressStatic() → CUIStatic` — the fill static (texture, color).
- `ShowBackground(bool)` — draw the background.
- `SetColor(color)` — fill tint.
- `UseColor(bool)` / `SetMinColor(color)` — interpolate the fill color by value / color at the minimum.
- `SetMiddleColor(color)` / `SetMaxColor(color)` — broken bindings: both set the minimum color (bound to `SetMinColor`).

## Context menus: CUIPropertiesBox

- `CUIPropertiesBox()` / `InitPropertiesBox(pos, size)` — create and size (vector2) the menu frame.
- `AddItem(text) → bool` / `AddItem(text, id) → bool` — add a selectable row, optionally carrying a u32 id (read via `GetSelectedItem():GetTAG()`).
- `AddHeader(text)` — non-selectable colored title row.
- `AddSubmenu(label) → CUIPropertiesBox` — `"label  >"` row with a hover submenu to populate; the box must already be attached (asserts).
- `RemoveItem(id)` / `RemoveAll()` — remove rows with that tag / all rows.
- `AutoUpdateSize()` — fit the box to its rows; call before showing (submenus too).
- `ShowAt(parent_rect, point)` — open at `point`, kept inside `parent_rect` (both in the box's parent space).
- `Show(x, y)` — broken binding (C-style cast to `ShowAt`'s signature); do not call, use `ShowAt`.
- `Hide()` — close the menu and its submenus.
- `GetSelectedItem() → CUIListBoxItem` — clicked row (in the open submenu if any). Clicks raise `ui_events.PROPERTY_CLICKED`.

## Frames, hints, message boxes

- `CUIFrameWindow()` / `CUIFrameLineWnd()` — 9-slice frame / 3-slice horizontal or vertical frame line.
- `SetWidth(w)` / `SetHeight(h)` — resize (both frame classes and `UIHint`).
- `SetColor(color)` — frame texture tint (both frame classes).
- `UIHint()` — tooltip window.
- `UIHint:SetHintText(str)` / `GetHintText() → string` — tooltip text.
- `CUIMessageBox()` — message box static; `CUIMessageBoxEx()` — the same wrapped in a dialog.
- `InitMessageBox(template)` — build from a `message_box.xml` template (both classes).
- `SetText(str)` — message text (both classes).
- `GetHost() → string` / `GetPassword() → string` — contents of the host/password fields of the MP direct-connect templates (both classes).
- Buttons raise `ui_events.MESSAGE_BOX_OK_CLICKED`, `_YES_`, `_NO_`, `_CANCEL_`, `_COPY_`, `_QUIT_GAME_`, `_QUIT_WIN_CLICKED`.

## CScriptXmlInit — build widgets from XML

Create with `CScriptXmlInit()`, `ParseFile`, then call `Init*(path, parent)`: each creates the widget from
the node at `path` (`"root:child:sub"`), marks it auto-delete and attaches it to `parent` (added through
`AddWindow` when the parent is a scroll view; not attached when `parent` is nil). Loaded XML passes through
the DXML hook `COnXmlRead` (`flows/dxml-xml-interception.md`).

- `ParseFile(file)` — load `configs/ui/<file>`.
- `ParseDirFile(dir, file)` — load `<file>` from another `configs`-relative directory.
- `NodeExist(path, index) → bool` — node exists.
- `GetNodesNum(path, index, tag) → number` — count of `tag` children under the node.
- `NavigateToNode(path, index) → bool` — make that node the local root for later paths.
- `NavigateToNode_ByAttribute(tag, attr, value) → bool` — local root = first `tag` whose `attr` equals `value`.
- `NavigateToNode_ByPath(path, index, tag, attr, pattern) → bool` — local root = `tag` under `path` whose `attr` matches `pattern`.
- `NavigateToRoot()` — reset the local root to the document root.
- `ReadValue(path, index) → string` / `ReadAttribute(path, index, attr) → string` — node text / attribute, `""` if missing.
- `InitWindow(path, index, wnd)` — apply position/size/etc. from the node to an existing window (no creation).
- `InitStatic(path, parent) → CUIStatic` — static.
- `InitTextWnd(path, parent) → CUITextWnd` — text window.
- `Init3dStatic(path, parent) → CUI3dStatic` — 3D model static.
- `InitAnimStatic(path, parent) → CUIStatic` — frame-animated static.
- `InitSleepStatic(path, parent) → CUIStatic` — sleep clock static.
- `InitFrame(path, parent) → CUIFrameWindow` / `InitFrameLine(path, parent) → CUIFrameLineWnd` — frames.
- `InitHint(path, parent) → UIHint` — tooltip; NOT attached to `parent` (attach it yourself).
- `Init3tButton(path, parent) → CUI3tButton` — button.
- `InitCheck(path, parent) → CUICheckButton` — check box.
- `InitSpinNum` / `InitSpinFlt` / `InitSpinText(path, parent)` — spin boxes.
- `InitTrackBar(path, parent) → CUITrackBar` — slider.
- `InitEditBox(path, parent) → CUIEditBox` — edit box.
- `InitComboBox(path, parent) → CUIComboBox` — combo box.
- `InitListBox(path, parent) → CUIListBox` — list box.
- `InitScrollView(path, parent) → CUIScrollView` — scroll view.
- `InitTab(path, parent) → CUITabControl` — tab control with its XML buttons.
- `InitProgressBar(path, parent) → CUIProgressBar` — progress bar.
- `InitKeyBinding(path, parent) → CUIWindow` — the options key-binding table.
- `InitMMShniaga(path, parent) → CUIMMShniaga` — main-menu button column (`lua-api/ui-game-screens.md`).
- `InitBinocularsVision(path, parent) → CUIBinocularsVision` ‡ — binocular target overlay from a node with `:corners` (`lt/rt/lb/rb` textures, `width`/`height`).
- `InitServerList`, `InitMapList`, `InitMapInfo`, `InitCDkey`, `InitMPPlayerName(path, parent)` — multiplayer widgets (`lua-api/multiplayer-legacy.md`).

## ui_events (message ids)

Numeric ids passed to `AddCallback` and to `OnKeyboard`/`OnMouse` as the action.

- Mouse/keyboard: `WINDOW_LBUTTON_DOWN`, `WINDOW_RBUTTON_DOWN`, `WINDOW_LBUTTON_UP`, `WINDOW_RBUTTON_UP`, `WINDOW_MOUSE_MOVE`, `WINDOW_MOUSE_WHEEL_UP`, `WINDOW_MOUSE_WHEEL_DOWN`, `WINDOW_LBUTTON_DB_CLICK`, `WINDOW_KEY_PRESSED`, `WINDOW_KEY_RELEASED`, `WINDOW_KEYBOARD_CAPTURE_LOST`.
- Buttons/tabs/checks: `BUTTON_CLICKED`, `BUTTON_DOWN`, `TAB_CHANGED`, `CHECK_BUTTON_SET`, `CHECK_BUTTON_RESET`, `RADIOBUTTON_SET`.
- Scrolling: `SCROLLBOX_MOVE`, `SCROLLBAR_VSCROLL`, `SCROLLBAR_HSCROLL`.
- Lists/menus: `LIST_ITEM_CLICKED`, `LIST_ITEM_SELECT`, `PROPERTY_CLICKED`.
- Message boxes: `MESSAGE_BOX_OK_CLICKED`, `MESSAGE_BOX_YES_CLICKED`, `MESSAGE_BOX_NO_CLICKED`, `MESSAGE_BOX_CANCEL_CLICKED`, `MESSAGE_BOX_COPY_CLICKED`, `MESSAGE_BOX_QUIT_GAME_CLICKED`, `MESSAGE_BOX_QUIT_WIN_CLICKED`.
- Other: `EDIT_TEXT_COMMIT` (edit box Enter), `MAIN_MENU_RELOADED`.

## Deeper

- `src/xrGame/ui/UIWindow_script.cpp:CUIWindow::script_register` — `CUIWindow`, casts, dialogs, frames, hint, shniaga, scroll view, `ui_events`, plus the color/font/cursor globals.
- `src/xrGame/ui/UIScriptWnd_script.cpp` + `uiscriptwnd_script2.cpp` + `uiscriptwnd_script.h:CWrapperBase` — `CUIScriptWnd` and its Lua-overridable virtuals; `src/xrGame/ui/UIScriptWnd.cpp` (`CUIDialogWndEx::AddCallback`, `SendMessage`).
- `src/xrGame/ui/UIStatic_script.cpp`, `UIButton_script.cpp`, `UIComboBox_script.cpp`, `UIEditBox_script.cpp`, `UIListBox_script.cpp`, `UITabControl_script.cpp`, `UIProgressBar_script.cpp`, `UIPropertiesBox_script.cpp`, `UIMessageBox_script.cpp` — per-widget registrations.
- `src/xrGame/ScriptXMLInit.cpp` (`_attach_child`, `XMLLuaCallback`) — XML-driven construction.
- `src/xrGame/ui/UIDialogWnd.cpp` (`CUIDialogWnd::ShowDialog`), `src/xrGame/UIDialogHolder.cpp` (`CDialogHolder::AddDialogToRender`), `src/xrGame/HUDManager.cpp:CurrentDialogHolder`.
- `src/xrGame/ui/UILanimController.h` — `LA_*` color-animation flags.
- `gamedata/scripts/lua_help_ex.script` — upstream notes on the modded-exes UI additions.

## Maintenance

- Re-scan the registration files listed in Deeper, plus `src/xrGame/ui_export_script.cpp:UIRegistrator::script_register` (the list of UI `script_register` calls) for new classes.
- `CUIScriptWnd`'s methods are registered through `export_class` helper functions across two files; check both when it changes. The extractor misses the constructor/`AddCallback`/`Register`/`Load` chain and flags the virtuals as upstream-only — re-verify by hand.
- Re-check the two known broken bindings (`CUIPropertiesBox:Show`, `CUIProgressBar:SetMiddleColor/SetMaxColor`) after upstream merges.
- Regenerate the inventory with `claudedocs/kb/lua-api/_tools/extract_lua_api.py` and diff (see `lua-api/_overview.md`); drop `‡` once the local branch contains upstream past `6082a1450`.
