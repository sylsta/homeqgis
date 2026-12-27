"""The online manual: the addresses the plugin opens are those of the site."""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def constant(name):
    source = (ROOT / "homeQGIS/toolbelt/manual.py").read_text(encoding="utf-8")
    return next(ast.literal_eval(node.value) for node in ast.parse(source).body
                if isinstance(node, ast.Assign) and node.targets[0].id == name)


def test_the_plugin_opens_the_published_manual():
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    assert f"'{constant('ONLINE')}'" in re.search(r"site_url: (.*)", config).group(1)
    assert set(re.findall(r"- locale: (\w+)", config)) == {"en", *constant("MANUAL_LANGUAGES")}
