"""Which toolkit a program uses, so that only GTK 3 applications are offered the Buffet menu."""
import os
import re
import shutil
import tempfile
import unittest

from tests import ROOT  # noqa: F401  (sets up the temporary folders first)
import buffet_menu


class Toolkit(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.mkdtemp(dir=ROOT)
        buffet_menu.toolkits.clear()

    def tearDown(self):
        shutil.rmtree(self.folder)

    def program(self, name, text):
        path = os.path.join(self.folder, name)
        with open(path, "w", encoding="utf-8") as target:
            target.write(text)
        os.chmod(path, 0o755)
        return path

    def test_python_gtk3(self):
        path = self.program("app.py", "#!/usr/bin/python3\nimport gi\ngi.require_version('Gtk', '3.0')\n")
        self.assertEqual(buffet_menu.program_toolkit(path), "gtk3")

    def test_python_gtk4(self):
        path = self.program("app4.py", "#!/usr/bin/python3\nimport gi\ngi.require_version(\"Gtk\", \"4.0\")\n")
        self.assertEqual(buffet_menu.program_toolkit(path), "gtk4")

    def test_admin_script(self):
        path = self.program("admin", "#!/bin/sh\npkexec /usr/sbin/synaptic\n")
        self.assertEqual(buffet_menu.program_toolkit(path), "admin")

    def test_shell_script_with_a_variable(self):
        # As Printers' launcher: prefix=/usr, then ${prefix}/share/.../system-config-printer.py. Here the temporary
        # folder stands in for /usr, and the script finder, which looks under /usr and /opt, looks there for a moment
        real = self.program("real.py", "#!/usr/bin/python3\nimport gi\ngi.require_version('Gtk', '3.0')\n")
        folder = os.path.dirname(real)
        path = self.program("launch", f"#!/bin/sh\nprefix={folder}\nexec ${{prefix}}/real.py \"$@\"\n")
        script_path = buffet_menu.SCRIPT_PATH
        buffet_menu.SCRIPT_PATH = re.compile(r"(" + re.escape(ROOT) + r"[\w.+/-]+)")
        try:
            self.assertEqual(buffet_menu.program_toolkit(path), "gtk3")
        finally:
            buffet_menu.SCRIPT_PATH = script_path

    def test_shell_variables_filled_in(self):
        text = "#!/bin/sh\nprefix=/usr\nexec_prefix='/usr/lib'\nexec ${prefix}/share/x/x.py\n"
        self.assertEqual(buffet_menu.SHELL_VARIABLE.findall(text), [("prefix", "/usr"), ("exec_prefix", "/usr/lib")])


if __name__ == "__main__":
    unittest.main()
