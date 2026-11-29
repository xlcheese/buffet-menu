# Buffet menu as native Wayland pop-ups: what xl-Calculator learned

Handoff from the xl-Calculator conversation, 29 Nov 2026. Merged in xlcheese/xlcalculator#29
(commits c868ce6, 87587aa, eb39750). Tested on Linux Mint 27 beta (Muffin, Wayland) by Wes, and here
on Mutter 46 (nested), Weston and X11.

The changes are all in `buffet.py`, the file both projects share. `buffet-wayland-native.patch` (sent
with this file) is the full diff of xl-Calculator's copy against Buffet Menu 0.1.1. Buffet Menu 0.1.2 has
moved on a little, so apply it by hand where it doesn't apply cleanly.

## Where it applies

- **An app that draws its own Buffet menu** (in-process, like xl-Calculator, or an app using `buffet.py`
  as a library): everything below works. Wayland lets an app open pop-ups attached to its *own* window.
- **Buffet Menu the separate program**, putting a menu over *another* application's window: still not
  possible natively. Wayland doesn't let one program attach pop-ups to another's window, so it stays on
  XWayland (0.1.2's `GDK_BACKEND` change). This work is the base for a future in-app version (a header
  bar module, in C), not a replacement for XWayland in the standalone program.

## The switch

`BuffetMenu.native = on_wayland(header)`: true only when GTK runs on Wayland itself
(`type(display).__name__ == "GdkWaylandDisplay"`). On X11 and XWayland nothing changes: every Wayland
path is behind `if self.native`.

xl-Calculator makes it a setting (Preferences → Menu → *Wayland pop-ups (experimental)*, off by default),
read in `xl_calculator.py` **before GTK starts**, because that's when X11 or Wayland is chosen: with it
on, `GDK_BACKEND=x11` isn't set. The setting is greyed out when there's no Wayland socket (X11 session,
or a Flatpak with only `--socket=x11`).

## The fixes, one by one

### 1. Measure the screen first (`ScreenMeasure`)

On Wayland an app doesn't know where its window is (`get_origin()` gives 0,0), and the monitor's
"work area" is the whole monitor (panels aren't subtracted). The layout code needs the room above
and below the header bar.

**Fix:** before opening, map two invisible 1×1 pop-ups (transparent, `set_app_paintable`, RGBA visual),
one after the other, each anchored to the window with `move_to_rect(..., Gdk.AnchorHints.SLIDE, ±30000,
±30000)`. The window manager slides each back to a corner of the usable area and reports where in
`moved-to-rect`, relative to the window. Top-left plus bottom-right give the usable area **in window
coordinates**. Then `workarea()`, `header_rect()` and `button_rect()` all answer in window coordinates,
and the existing `menus_per_row()`, `lay_out()` and `place()` run unchanged.

- Ask with **SLIDE**, not RESIZE: Mutter 46 slides but doesn't resize. Muffin did both in the probe.
- Only **one** pop-up at a time: GTK refuses a second sibling ("Tried to map a popup with a non-top most
  parent").
- If the answer equals the request (not slid: Weston), or nothing comes within 400 ms, fall back to the
  monitor's size as if the window were in its top-left corner, and give the real menu FLIP | SLIDE so the
  window manager can still fix it.
- Opening becomes asynchronous: `open()` starts the measurement; `open_native()` does the rest. A counter
  (`self.opening`) ignores an answer that arrives after the menu was closed again. Keep the triggering
  event from `Gtk.get_current_event()` for the grab.

### 2. Place with `move_to_rect`, anchored *inside* the parent (`place_popup`)

`popup.move(x, y)` does nothing for a Wayland pop-up. Instead: `set_transient_for(parent)`, `realize()`,
then `move_to_rect(rect, NORTH_WEST, NORTH_WEST, hints, dx, dy)`, where `rect` is a 1×1 rectangle at the
anchor widget's corner **inside** its parent (the header bar inside the window, or the item inside its
menu), and `dx, dy` reach the computed position. Wayland requires the anchor rectangle within the
parent.

- A pop-up's parent is the window for the menu, the menu for a first submenu, and so on.
- Keep each pop-up's position in window coordinates (`self.origins`, keyed by its `Gdk.Window`), updated
  from `moved-to-rect`. `rect_of(widget)` and `event_point(event)` replace `screen_rect()` and
  `event.x_root/y_root`.
- **An open pop-up can't be moved** (GTK 3 changes its size but not its position on Wayland). So decide
  everything, including the cover bar for "over the header bar", before showing it. The measurement in
  fix 1 is what makes that possible.

### 3. Show each pop-up from inside its grab (`grab_popup`)

Shown first and grabbed afterwards, Wayland makes it a non-grabbing pop-up, and a grabbing submenu on top
of it is a protocol error (`xdg_popup was not created on the topmost popup`), which disconnects the app.

```python
popup.node.show_all()            # the contents, not the window yet
seat.grab(popup.get_window(), Gdk.SeatCapabilities.ALL, True, None, event,
          lambda _seat, _window, *_data: popup.show(), None)
```

The same for every submenu: each one takes the grab, and the keyboard, from its parent.

### 4. Don't close when a submenu takes the grab

The parent pop-up gets `grab-broken-event` when its submenu grabs. That's expected, not a reason to
close. (`buffet.py` doesn't close on grab-broken, so nothing to do; the probe did, and closed everything.)

### 5. Release everything when the window manager closes the menu (the frozen window)

A click in *another* program makes the window manager close the pop-ups itself (`xdg_popup.popup_done`).
GTK only reports this as a `window-state-event` with **WITHDRAWN**: no `unmap` and no grab-broken. If
nothing reacts, the seat grab and `grab_add()` stay on the hidden menu, every click goes to it, and the
**window can't be dragged** (what Wes saw first on Mint 27).

```python
def on_window_state(self, popup, event):
    withdrawn = event.changed_mask & event.new_window_state & Gdk.WindowState.WITHDRAWN
    if withdrawn and self.is_open and (popup is self.popup or any(l.popup is popup for l in self.levels)):
        self.close()
```

Connect it on the menu and every submenu pop-up. Pop-ups the menu hides itself are already out of
`self.levels`, or `is_open` is already false, so they don't trigger it.

### 6. A click in the app's own window closes the menu, found from the surface under the pointer

The window manager only closes the menu for clicks in *other* programs; clicks in the app's own window
(including the Buffet button) come to the app. During the grab, **GTK hands every one of them to the
menu as if it were on the menu**: `event.window` is the menu's window, with the coordinates unchanged.
Ask the device instead:

```python
under = event.get_device().get_window_at_position()[0]
window = under.get_toplevel() if under is not None else None
if window not in [p.get_window() for p in popups]:
    self.close()
```

`on_release_elsewhere()` (X11's way of giving clicks to submenu items) is skipped on Wayland: each
submenu has the grab, so its items get their own clicks.

### 7. Ignore the first, synthetic "enter" (stray highlight at opening)

As the grab starts, GTK sends the menu an `enter-notify` with the pointer worked out from where it thinks
the window is on the screen (it doesn't know), so an item the pointer isn't on gets highlighted (it was
*Copy*). The event looks normal (mode NORMAL), so it can't be filtered by its mode. Instead,
`self.pointer_moved` starts false at opening; `on_item_enter` ignores enters until it's true; the first
real `motion-notify-event` on a pop-up sets it and selects the item under the pointer itself.

### 8. Keyboard in submenus

On Wayland the innermost grabbing pop-up has the keyboard focus. Connect `key-press-event` and
`key-release-event` on the submenu pop-ups to the same handlers as the menu's.

### 9. The button keeps its hover look (stuck highlight)

During the grab, the Buffet button never gets `leave-notify`, so after closing by a click outside or on
an item it stayed highlighted until pointed at again (seen on Mint 27). On close, unless the pointer is
really over the button:

```python
self.button.unset_state_flags(Gtk.StateFlags.PRELIGHT)
```

Check "really over" with `pointer.get_window_at_position()` (its toplevel must be the app's window), then
`toplevel.get_device_position(pointer)` against the button's rectangle. Do this before the grab is
released.

### 10. The focus ring on the Buffet button (both X11 and Wayland)

Clicking the button gave it the keyboard focus, and xl-Calculator's keys don't take focus, so its focus
ring stayed until Tab moved it. Create it with `focus_on_click=False`, like the title bar's other
buttons. (This one is in xl-Calculator's `menus.py`; for Buffet Menu, wherever the button is made.)

## Smaller details

- `close()` uses `self.popup.get_display()`, not `self.popup.get_window().get_display()`: the menu can
  close before it was ever realized (during the measurement).
- `moved-to-rect` gives the rectangles as **bare pointers** in PyGObject: read them with
  `(ctypes.c_int * 4).from_address(pointer)` (class `RectPointer`).
- The grab's prepare function is the place to `show()`; `show_all()` on the contents goes first.

## How it was tested

- **Mutter 46**, nested on Xvfb (`MUTTER_DEBUG_DUMMY_MODE_SPECS=1280x900 mutter --nested --wayland
  --no-x11`). Mutter slides pop-ups the way Muffin did in the probe, so it's a good stand-in. Checked:
  - placement below, above, and over the header bar (cover bar and its button)
  - closing by the button, a click in the window, a click in another program, Escape, and an item
  - F10, Alt+letter, arrows, Enter
  - submenus two deep by mouse and keyboard, flipped left at the right edge
  - the window drags after every close
- **Weston**: doesn't slide; the fallback opens menus and submenus correctly.
- **X11**: unchanged.
- **Linux Mint 27 beta, Muffin, Wayland**: all of the above, by Wes. The probe (`wayland-popup-probe.py`)
  showed Muffin flips, slides up and sideways, and shrinks a pop-up taller than the screen.
