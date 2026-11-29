# Buffet menu on Wayland

Notes for running the Buffet menu natively on Wayland. Buffet Menu itself runs through XWayland on a Wayland
desktop (0.1.2), since Wayland doesn't let one program put pop-ups over another's window.

- `native-wayland-popups.md`: what xl-Calculator learned making its in-app Buffet menu native on Wayland
  (Linux Mint 27 beta, Muffin), fix by fix: measuring the screen, `move_to_rect()`, grabs, closing.
- `buffet-wayland-native.patch`: the full diff of xl-Calculator's `buffet.py` against Buffet Menu 0.1.1 that
  does it (xlcheese/xlcalculator#29). The base for an in-app or Cinnamon version of the Buffet menu.
