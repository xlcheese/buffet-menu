<p align="center"><img width="128" height="128" alt="buffet-menu" src="https://github.com/user-attachments/assets/2b63f4c3-7397-4b7f-8fb4-f76ecd49f327" /></p>
<h1 align="center">Buffet Menu</h1>

**We can have our cake and eat it too.**  See all the menus of an app at once.  One button in the title bar lays out File, Edit, View and all the others side by side like a buffet. No more hunting through different menus to find that one menu item.  We also save a little screen real estate by removing the menu bar and makes these apps match more closely in style to other apps who have hamburger menus. 

![Files, with all of its menus open at once in the Buffet menu](screenshots/NemoBuffetMenuOpen.png)

Buffet Menu gives the GTK 3 applications you already use, such as Linux Mint's Nemo File Manager, Xed Text Editor, Update Manager a modern header bar with a Buffet button in place of their menu bar. Nothing about the applications changes.  You can remove one from the list in the app, and it's back as it was with its original menubar.  

<table>
  <tr>
    <td><img src="screenshots/ImageviewerMenubar.png" alt="Image Viewer with its menu bar"></td>
    <td><img src="screenshots/ImageviewerBuffetMenu.png" alt="Image Viewer with the Buffet button instead"></td>
  </tr>
  <tr>
    <td align="center">Before: Image Viewer with its menu bar</td>
    <td align="center">After: the Buffet button, and one row less</td>
  </tr>
</table>

## Why you might like it

- **Find things at a glance.** Is it in Edit or Tools? You don't have to remember: every menu is open at
  once, and any command is two clicks away just as it was with a menubar..
- **More room for your work.** The menu bar's row goes away; the window's title, its buttons and the
  Buffet button share one header bar.
- **A tidier, more uniform desktop.** Applications with a menu bar get the same clean header bar as the newer ones, with their menu where you expect it: at the top left, where File always was. (Or on the right, if you choose.)
- **Nothing to relearn.** It works like a menu bar: keyboard shortcuts next to the items, ticks and
  choices that follow the application, greyed-out items, Alt access keys, the arrow keys, and
  **Ctrl+Alt+N** to open it from the keyboard.
- **Fits each application.** The menus are packed into rows to fit the window and keep the menu short,
  and each application can have its own layout.
- **Set it up and forget it.** Linux Mint's applications with a menu bar get it right away. It starts
  at login and works quietly in the background.
- **In your language:** English, Spanish, French, German and Brazilian Portuguese.

![The Buffet Menu app: applications on the left, those with the Buffet menu on the right](screenshots/app.png)

## Install

On Linux Mint 22 or 27 (or Ubuntu 24.04 or 26.04), from the xl-apps PPA, so new versions come
through Update Manager like any other app:

```bash
sudo add-apt-repository ppa:xl-cheese/xl-apps
```

```bash
sudo apt update && sudo apt install buffet-menu
```

Or download the `.deb` from the [latest release](https://github.com/xlcheese/buffet-menu/releases/latest)
and install it (updates are then by hand):

```bash
sudo apt install ./buffet-menu_0.1.3_amd64.deb
```

Either way, apt installs what it needs with it (`appmenu-gtk3-module`, `gir1.2-keybinder-3.0`). Then:

1. Open **Buffet Menu** from the applications menu (it's in Preferences). Linux Mint's applications
   with a menu bar get the Buffet menu right away; to add another, choose it on the left and click **+**.
2. Close the application and open it again from the menu: its menu bar is gone, and the Buffet button
   in its header bar shows all of its menus.

Buffet Menu starts at login from then on, and does its work quietly in the background: set it up, and
forget about it.

## Using it

- **Linux Mint's applications with a menu bar get the Buffet menu the first time Buffet Menu runs:** Files,
  Update Manager, Text Editor, Bluetooth Manager, Character Map, Document Viewer, Drawing, Image Viewer,
  Printers and Transmission (those installed). Remove any with −, add others with +.
- **Each application has its own settings:** click the gear next to it. The first time its Buffet menu
  opens, it picks two menus to a row for an application with up to 4 menus, and for more, one row,
  then as many to each row as fit. Menus start "Stacked up, packed": each menu after the first row goes
  under the shortest column, when that makes the Buffet menu shorter.

  ![An application's own settings: the layout of its Buffet menu](screenshots/BuffetMenuPreferences.png)

  ![Image Viewer's five menus, packed to fit its window](screenshots/ImageviewerBuffetMenuOpen.png)
- **The Buffet button** goes at the far left of the header bar by default, where a menu bar's File menu would be, or
  on the right, next to the window buttons, if you choose within Buffet Menu's window. **Keyboard shortcut and Start at login** are there too. Start at login is on from
  the start; without it, the applications' menu bars come back until Buffet Menu is started again.
- **The menu works like a menu bar's:** keyboard shortcuts next to the items, ticks and choices that
  follow the application, greyed-out items it has disabled, access keys with Alt, and the arrow keys.
- **To stop it:** `buffet-menu --quit` (the menu bars come back). **To remove it:** remove each
  application with **−** first, so that they're as they were, then `sudo apt remove buffet-menu`.

## What it works with

GTK 3 applications that have a menu bar, on Cinnamon, MATE and Xfce on Linux Mint. On a Wayland desktop,
they run through XWayland, so the Buffet menu opens right under its button. Tried with Xed,
Nemo, LibreOffice, Inkscape 1.x, Pluma, Mousepad, gedit, Code::Blocks, Update Manager and xl-Calculator.

- The list only offers GTK 3 applications. One that turns out to have a header bar of its own (and no
  menu bar behind it), or no menu bar, is taken off the list when it first opens. Tick **Show all
  applications** to see the others, and why they're left out.
- Not with GTK 2 applications (GIMP 2.10), GTK 4, Qt, Flatpak or Snap applications.
- The LibreOffice applications share one program: whichever opens first decides whether they all have
  the Buffet menu.
- Update Manager starts at login on its own: it has the Buffet menu once it's been reopened from the menu.
- Xed 3.6 (Linux Mint 22) doesn't tell GTK when it's maximized, so its maximize button stays as it is;
  Xed's next version fixes it.

## How it works

`+` puts a copy of the application's menu entry in `~/.local/share/applications`, which starts it with
`appmenu-gtk-module`, the module that global menu panels use to read an application's menu bar over
D-Bus, and with Buffet Menu's own module (`buffet-headerbar.c`). That one gives the main window its
header bar and Buffet button, and hides the menu bar while Buffet Menu runs; other applications keep
theirs. `−` deletes the copy, and the application is as it was.

## Run it from the source

```bash
sudo apt install appmenu-gtk3-module gir1.2-keybinder-3.0 build-essential libgtk-3-dev gettext git
git clone https://github.com/xlcheese/buffet-menu.git
cd buffet-menu
./build.sh                  # the header bar module and the translations
python3 buffet_menu.py      # its window; python3 buffet_menu.py --quit stops it
```

`git pull` and `./build.sh` bring it up to date. The files:

| File | What it is |
|---|---|
| `buffet_menu.py` | The app: its window, and the service that shows the Buffet menus |
| `buffet.py` | The Buffet menu itself, and its settings |
| `buffet_remote.py` | Reads another application's menus over D-Bus |
| `buffet-headerbar.c` | The GTK module that gives the applications their header bar |
| `i18n.py`, `po/` | The translations |
| `debian/`, `Makefile` | The package: `dpkg-buildpackage -b`, or on GitHub, a version tag (see `.github/workflows/deb.yml`) |
| `buffet_challenge.py`, `buffet_menu_test.py` | The challenge and the test window, which stand on their own |

## Try it without installing

Two small scripts show the Buffet menu with the menus of Xed, Linux Mint's text editor, without
installing anything.

### The Buffet Menu Challenge

Which is quicker: a normal menu bar, or the Buffet menu? The challenge times you finding 12 commands in
the menus of Xed, Linux Mint's text editor: one round with the menu bar, one with the Buffet menu, in a
random order. It takes about 2 minutes, with the mouse only.

![The Buffet Menu Challenge](screenshots/challenge.png)

1. Download `buffet_challenge.py` and `buffet_menu_test.py` into the same folder (or the whole project:
   **Code → Download ZIP**).
2. In a terminal, in that folder:
   ```bash
   python3 buffet_challenge.py
   ```
3. **Before you start, size the window the way you normally use Xed**: maximised, or the size you
   usually keep it. The second round opens at the same size.
   You'll also be asked how often you use Xed: if you use it a lot, you know where its menu bar keeps
   things, and the results show that.
4. At the end, click **Copy results** and paste them where you were asked to share them.

The menus don't do anything: they're only for finding. Nothing is saved, nothing is installed, and
nothing is sent anywhere. It doesn't need administrator rights. You can read the code first.

**Requirements:** Linux, with Python 3, GTK 3 and PyGObject. These come with Linux Mint, Ubuntu and most
GTK desktops (on Fedora: `python3-gobject`). On a Wayland session (Ubuntu's or Fedora's GNOME, for
example), start it with `GDK_BACKEND=x11 python3 buffet_challenge.py`, so that the Buffet menu can place
its pop-up.

### The test window

`buffet_menu_test.py` is a window with Xed's menus as a Buffet menu, to try it out freely:

```bash
python3 buffet_menu_test.py            # the Buffet menu, as set in Edit → Preferences
python3 buffet_menu_test.py --classic  # the same menus as a normal menu bar
```

Open the menu with the button at the top left, or with F10. Alt+F, Alt+E… open it at a menu, and the
arrow keys move across the columns. The status line shows how long it took to choose an item.

**Edit → Preferences** sets how the menu looks:

- **Menu layout:** one row, then equal rows (7 menus become 4 + 3); one row, then fill each row; two
  rows; or a fixed number of menus per row. A shorter last row lines up on the right.
- **Row width:** as wide as the application's window, or the screen.
- **When there's no room below the title bar:** move the menu up (above the title bar, or over it), or
  change the rows to fit.
- **Rows:** lined up; stacked up (each menu right under the one above it: a shorter menu); or stacked
  up, packed (each menu under the shortest column: shorter still).
- **Keyboard shortcuts:** next to each item, in a tooltip, or hidden.

![The preferences](screenshots/preferences.png)

When the menus are too tall for the screen, the menu scrolls.

## Translate

Buffet Menu uses gettext. Spanish, French, German, and Brazilian Portuguese are included as drafts
that still need a review by native speakers: corrections are very welcome. `./build.sh` compiles them
(it needs `gettext`: `sudo apt install gettext`), and `make pot` updates `po/buffet-menu.pot` after any
text in the program changes.

To start a new language, for example Italian:

```
msginit -i po/buffet-menu.pot -l it -o po/it.po
```

then translate the `msgstr` lines in `po/it.po` (with Poedit, or any text editor), add `it` to
`po/LINGUAS`, and run `./build.sh`. To try it: `LANGUAGE=it python3 buffet_menu.py`. Text in braces, such
as `{application}`, stays as it is, and an underscore marks the letter of an access key (`_Hide`).

## License

GPL-3.0. See [LICENSE](LICENSE).
