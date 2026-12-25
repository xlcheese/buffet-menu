"""Giving applications the Buffet menu and taking it away, and keeping the copies of their menu entries up to
date with the installed ones."""
import os
import shutil
import time
import unittest

from tests import ROOT, SYSTEM_APPLICATIONS  # noqa: F401  (sets up the temporary folders first)
from gi.repository import GLib
import buffet_menu


def installed(name, command, extra=""):
    path = os.path.join(SYSTEM_APPLICATIONS, name)
    with open(path, "w", encoding="utf-8") as target:
        target.write(f"[Desktop Entry]\nType=Application\nName={name}\nExec={command}\n{extra}")
    return path


def copy_of(app):
    return os.path.join(buffet_menu.APPLICATIONS_DIR, app)


def read(path):
    with open(path, encoding="utf-8") as source:
        return source.read()


def wait_until_known(app):
    """GLib notices new menu entries through its main loop: given a moment to."""
    for _ in range(100):
        try:
            if buffet_menu.DesktopAppInfo.new(app) is not None:
                return
        except TypeError:
            pass
        GLib.MainContext.default().iteration(False)
        time.sleep(0.02)
    raise AssertionError(f"{app} isn't known to GLib")


class Entries(unittest.TestCase):

    def setUp(self):
        # Emptied rather than removed: GLib keeps watching the folders it's found
        for folder in (SYSTEM_APPLICATIONS, buffet_menu.APPLICATIONS_DIR, buffet_menu.BACKUP_DIR):
            os.makedirs(folder, exist_ok=True)
            for name in os.listdir(folder):
                path = os.path.join(folder, name)
                shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)

    def enable(self, app):
        wait_until_known(app)
        buffet_menu.enable(app)

    def test_enable_starts_through_the_launcher(self):
        installed("a.desktop", "true %U", "Actions=new;\n\n[Desktop Action new]\nName=New\nExec=true --new\n")
        self.enable("a.desktop")
        text = read(copy_of("a.desktop"))
        self.assertIn(f"Exec={buffet_menu.LAUNCHER} a.desktop true %U", text)
        self.assertIn(f"Exec={buffet_menu.LAUNCHER} a.desktop true --new", text)
        self.assertEqual(buffet_menu.buffet_apps(), ["a.desktop"])

    def test_dbus_activation_turned_off(self):
        installed("d.desktop", "true", "DBusActivatable=true\n")
        self.enable("d.desktop")
        self.assertIn("DBusActivatable=false", read(copy_of("d.desktop")))

    def test_disable_removes_the_copy(self):
        installed("a.desktop", "true")
        self.enable("a.desktop")
        buffet_menu.disable("a.desktop")
        self.assertFalse(os.path.exists(copy_of("a.desktop")))
        self.assertEqual(buffet_menu.buffet_apps(), [])

    def test_users_own_entry_comes_back_as_it_was(self):
        own = copy_of("own.desktop")
        original = "[Desktop Entry]\nType=Application\nName=Mine\n# my comment\nExec=true --mine\n"
        with open(own, "w", encoding="utf-8") as target:
            target.write(original)
        self.enable("own.desktop")
        self.assertNotEqual(read(own), original)
        buffet_menu.disable("own.desktop")
        self.assertEqual(read(own), original)

    def test_refresh_follows_an_update(self):
        source = installed("u.desktop", "true")
        self.enable("u.desktop")
        self.assertEqual(buffet_menu.refresh_entries(), [])
        installed("u.desktop", "true --updated")
        self.assertEqual(buffet_menu.refresh_entries(), ["u.desktop"])
        text = read(copy_of("u.desktop"))
        self.assertIn("true --updated", text)
        self.assertIn(f"{buffet_menu.SOURCE_MARK}={source}", text)
        self.assertEqual(buffet_menu.refresh_entries(), [])

    def test_refresh_removes_an_uninstalled_app(self):
        source = installed("g.desktop", "true")
        self.enable("g.desktop")
        os.remove(source)
        self.assertEqual(buffet_menu.refresh_entries(), ["g.desktop"])
        self.assertFalse(os.path.exists(copy_of("g.desktop")))

    def test_refresh_leaves_the_users_own_entry(self):
        own = copy_of("own.desktop")
        with open(own, "w", encoding="utf-8") as target:
            target.write("[Desktop Entry]\nType=Application\nName=Mine\nExec=true\n")
        self.enable("own.desktop")
        before = read(own)
        self.assertEqual(buffet_menu.refresh_entries(), [])
        self.assertEqual(read(own), before)

    def test_refresh_keeps_an_old_copy_it_cant_place(self):
        # A copy from 0.1.3, without the mark saying where it came from, whose application isn't found
        source = installed("old.desktop", "true")
        self.enable("old.desktop")
        path = copy_of("old.desktop")
        text = "".join(line for line in read(path).splitlines(True) if not line.startswith(buffet_menu.SOURCE_MARK))
        with open(path, "w", encoding="utf-8") as target:
            target.write(text)
        os.remove(source)
        self.assertEqual(buffet_menu.refresh_entries(), [])
        self.assertTrue(os.path.exists(path))

    def test_refresh_marks_an_old_copy_it_finds(self):
        source = installed("old.desktop", "true")
        self.enable("old.desktop")
        path = copy_of("old.desktop")
        text = "".join(line for line in read(path).splitlines(True) if not line.startswith(buffet_menu.SOURCE_MARK))
        with open(path, "w", encoding="utf-8") as target:
            target.write(text)
        self.assertEqual(buffet_menu.refresh_entries(), ["old.desktop"])
        self.assertIn(f"{buffet_menu.SOURCE_MARK}={source}", read(path))

    def test_entry_in_a_subfolder(self):
        os.makedirs(os.path.join(SYSTEM_APPLICATIONS, "kde4"))
        path = os.path.join(SYSTEM_APPLICATIONS, "kde4", "app.desktop")
        with open(path, "w", encoding="utf-8") as target:
            target.write("[Desktop Entry]\nType=Application\nName=K\nExec=true\n")
        self.assertEqual(buffet_menu.system_entry("kde4-app.desktop"), path)
        self.assertIsNone(buffet_menu.system_entry("missing.desktop"))


if __name__ == "__main__":
    unittest.main()
