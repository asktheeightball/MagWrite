"""Checks on the files themselves: line endings, syntax, no stray imports."""

import ast
import os
import shutil
import subprocess
import sys
import unittest

PACKAGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(PACKAGE)


def package_files():
    for directory, subdirs, names in os.walk(PACKAGE):
        subdirs[:] = [d for d in subdirs if d != "__pycache__"]
        for name in names:
            yield os.path.join(directory, name)


class PackageTests(unittest.TestCase):
    def test_every_file_has_lf_line_endings(self):
        for path in package_files():
            with open(path, "rb") as handle:
                self.assertNotIn(b"\r", handle.read(), path)

    def test_only_tui_and_tests_mention_curses_and_only_stdlib_is_imported(self):
        stdlib = sys.stdlib_module_names
        for path in package_files():
            if not path.endswith(".py"):
                continue
            with open(path, "r", encoding="utf-8") as handle:
                tree = ast.parse(handle.read(), path)
            for node in ast.walk(tree):
                modules = []
                if isinstance(node, ast.Import):
                    modules = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    modules = [node.module]
                for module in modules:
                    top = module.split(".")[0]
                    self.assertTrue(top in stdlib or top == "writerdeck", (path, module))
                    if top == "curses":
                        self.assertEqual(os.path.basename(path), "tui.py", path)

    def test_logic_modules_import_without_curses(self):
        code = (
            "import sys; sys.modules['curses'] = None; sys.modules['_curses'] = None; "
            "import writerdeck.app, writerdeck.tui, writerdeck.__main__, writerdeck.export"
        )
        done = subprocess.run([sys.executable, "-c", code], cwd=REPO,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))

    def test_install_script_parses(self):
        path = os.path.join(PACKAGE, "install.sh")
        with open(path, "rb") as handle:
            self.assertTrue(handle.read().startswith(b"#!/bin/bash\n"))
        bash = shutil.which("bash")
        if not bash:
            self.skipTest("no bash on this host to syntax-check with")
        done = subprocess.run([bash, "-n", path], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
