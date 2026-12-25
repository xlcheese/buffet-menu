"""Settings: loaded whatever the file holds, and saved whole."""
import json
import os
import unittest

from tests import ROOT  # noqa: F401  (sets up the temporary folders first)
import buffet
import buffet_menu


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as target:
        target.write(text)


class AppSettings(unittest.TestCase):

    def setUp(self):
        if os.path.exists(buffet_menu.SETTINGS_FILE):
            os.remove(buffet_menu.SETTINGS_FILE)

    def test_no_file(self):
        settings = buffet_menu.load_settings()
        self.assertEqual(settings["shortcut"], buffet_menu.DEFAULT_SHORTCUT)
        self.assertEqual(settings["apps"], {})

    def test_not_json(self):
        write(buffet_menu.SETTINGS_FILE, "{ half a file")
        self.assertEqual(buffet_menu.load_settings()["apps"], {})

    def test_json_of_the_wrong_kind(self):
        for text in ("[1, 2, 3]", "\"text\"", "42", "null"):
            write(buffet_menu.SETTINGS_FILE, text)
            settings = buffet_menu.load_settings()
            self.assertEqual(settings["apps"], {}, text)
            self.assertEqual(settings["shortcut"], buffet_menu.DEFAULT_SHORTCUT, text)

    def test_values_of_the_wrong_kind(self):
        write(buffet_menu.SETTINGS_FILE, json.dumps({
            "shortcut": 5, "starting-apps-done": "yes",
            "apps": {"good.desktop": {"rows": "stacked"}, "bad.desktop": "not settings"}}))
        settings = buffet_menu.load_settings()
        self.assertEqual(settings["shortcut"], buffet_menu.DEFAULT_SHORTCUT)
        self.assertNotIn("starting-apps-done", settings)
        self.assertEqual(list(settings["apps"]), ["good.desktop"])

    def test_apps_not_a_dictionary(self):
        write(buffet_menu.SETTINGS_FILE, json.dumps({"apps": ["nemo.desktop"]}))
        self.assertEqual(buffet_menu.load_settings()["apps"], {})

    def test_app_settings_fixed(self):
        settings = {"apps": {"x.desktop": {"layout": "sideways", "per-row": -3, "rows": "stacked", "menus": "many",
                                           "no-menu-bar": "no", "width": "screen"}}}
        entry = buffet_menu.app_settings(settings, "x.desktop")
        self.assertIsNone(entry["layout"])
        self.assertEqual(entry["per-row"], buffet.DEFAULT_SETTINGS["per-row"])
        self.assertEqual(entry["rows"], buffet.ROWS_STACKED)   # a good choice is kept
        self.assertEqual(entry["width"], buffet.WIDTH_SCREEN)
        self.assertIsNone(entry["menus"])
        self.assertFalse(entry["no-menu-bar"])

    def test_new_app_gets_the_defaults(self):
        entry = buffet_menu.app_settings({"apps": {}}, "new.desktop")
        for key, value in buffet.DEFAULT_SETTINGS.items():
            self.assertEqual(entry[key], value, key)
        self.assertEqual(entry["rows"], buffet.ROWS_PACKED)

    def test_saved_and_loaded(self):
        settings = buffet_menu.load_settings()
        settings["shortcut"] = "<Super>m"
        buffet_menu.app_settings(settings, "nemo.desktop")["rows"] = buffet.ROWS_LINED
        buffet_menu.save_settings(settings)
        self.assertFalse(os.path.exists(buffet_menu.SETTINGS_FILE + ".new"))
        again = buffet_menu.load_settings()
        self.assertEqual(again["shortcut"], "<Super>m")
        self.assertEqual(again["apps"]["nemo.desktop"]["rows"], buffet.ROWS_LINED)


class TestWindowSettings(unittest.TestCase):

    def setUp(self):
        if os.path.exists(buffet.SETTINGS_FILE):
            os.remove(buffet.SETTINGS_FILE)

    def test_defaults(self):
        self.assertEqual(buffet.load_settings(), buffet.DEFAULT_SETTINGS)

    def test_earlier_version_choice(self):
        write(buffet.SETTINGS_FILE, json.dumps({"layout": "row", "too-big": 1}))
        settings = buffet.load_settings()
        self.assertEqual((settings["layout"], settings["width"]), (buffet.LAYOUT_EQUAL, buffet.WIDTH_SCREEN))
        self.assertNotIn("too-big", settings)

    def test_wrong_kind(self):
        write(buffet.SETTINGS_FILE, "[]")
        self.assertEqual(buffet.load_settings(), buffet.DEFAULT_SETTINGS)
        write(buffet.SETTINGS_FILE, json.dumps({"per-row": True, "shortcuts": 3}))
        settings = buffet.load_settings()
        self.assertEqual(settings["per-row"], buffet.DEFAULT_SETTINGS["per-row"])
        self.assertEqual(settings["shortcuts"], buffet.SHORTCUTS_SHOW)


if __name__ == "__main__":
    unittest.main()
