# BALRUM PS Vita - revised controls

V1.0 alternate control layout (full and standalone editions).
The original V1.0 packages remain available. The game's title ID and save
location are unchanged. Use the default keyboard bindings for this layout.

## Movement and interface

| Action | Original PC key | Vita |
|---|---|---|
| Move North | W | Right stick up |
| Move South | S | Right stick down |
| Move East | D | Right stick right |
| Move West | A | Right stick left |
| Move Northwest | Numpad 7 | Right stick up-left |
| Move Northeast | Numpad 9 | Right stick up-right |
| Move Southwest | Numpad 1 | Right stick down-left |
| Move Southeast | Numpad 3 | Right stick down-right |
| Cursor | Mouse | Left stick |
| Left click | Left mouse | Cross |
| Right click | Right mouse | Circle |
| Middle click | Middle mouse | Square |
| Escape / pause | Escape | Triangle |
| Confirm | Enter | Start |
| Zoom in | Page Up | D-pad up (tap) |
| Zoom out | Page Down | D-pad down (tap) |
| Scroll up | Mouse wheel up | Hold D-pad up |
| Scroll down | Mouse wheel down | Hold D-pad down |
| Next inventory tab | Tab | L (tap) |
| Next action bar | Q | R (tap) |
| Drag / drop | Hold left mouse and move | Cross + left stick |
| Direct interaction | Mouse | Front touchscreen |
| Text entry | Keyboard | L + R when a text field is active |

## L shortcuts

Hold L first, then press the secondary input.

| Action | Original PC key | Vita |
|---|---|---|
| Inventory | I | L + D-pad down |
| Journal | J | L + D-pad right |
| Spellbook | P | L + D-pad left |
| Character | C | L + D-pad up |
| Building | B | L + right stick down |
| Map | M | L + right stick up |
| Known recipes | R | L + right stick right |
| Combine | O | L + right stick left |
| Quicksave | F5 | L + Start |
| Load quicksave | F9 | L + Select |
| Take all | E | L + Cross |

## Behavior
- D-pad up/down taps zoom on release. A 350 ms hold begins wheel scrolling;
  repeat pulses are 120 ms apart while held. A hold does not emit zoom.
- L and R solo taps activate on release so chords do not leak Tab or Q.
- A modifier chord remains latched until its secondary input releases.
- Right stick supports eight movement directions with entry deadzone 48 and
  release deadzone 32 on the original 0-255 axis scale (center 128).
  Diagonals use the original dedicated numpad movement keys.
- L + right stick selects one cardinal shortcut per stick excursion. Return
  the stick to center before switching between walking and shortcut mode.
- L+R invokes the Vita IME only in an active supported text field.
- Wait a Turn (Space) is no longer assigned to a direct shortcut; other
  actions without bindings remain accessible via the original UI where offered.
- Options > Controls translates supported keyboard bindings to abbreviated
  Vita labels (RS=right stick, D=D-pad). Unmapped keyboard bindings show
  No Vita key. Logical keyboard/scancode bindings are not changed.
- The existing Controls list contains keyboard-configurable actions;
  mouse, touch, held-scroll and IME gestures are not separate original rows.
- This is a fixed native mapping, not an arbitrary controller remapping UI.
  Changing the original keyboard bindings can change which action is triggered.

