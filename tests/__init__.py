"""Buffet Menu's tests: python3 -m unittest discover -s tests (from the project's folder).

They run in temporary folders of their own (settings, applications, menu entries), set up here before GLib, which
reads them once, is first imported: they never touch the real ones."""
import os
import sys
import tempfile

ROOT = tempfile.mkdtemp(prefix="buffet-menu-tests-")
SYSTEM_APPLICATIONS = os.path.join(ROOT, "system", "applications")
os.makedirs(SYSTEM_APPLICATIONS)
os.environ["XDG_CONFIG_HOME"] = os.path.join(ROOT, "config")
os.environ["XDG_DATA_HOME"] = os.path.join(ROOT, "data")
os.environ["XDG_CACHE_HOME"] = os.path.join(ROOT, "cache")
# The pretend installed applications come first, then the real folders, for GTK's own files
os.environ["XDG_DATA_DIRS"] = os.pathsep.join([os.path.join(ROOT, "system"), "/usr/local/share", "/usr/share"])
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
