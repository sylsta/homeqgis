"""No emoji in what the plugin shows: without a font that has them (many Linux desktops),
they are empty squares. Use an icon (resources/images, toolbelt/icons.py) or a word."""

import ast
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / "homeQGIS"
CLOCKS_AND_MEDIA = {chr(code) for code in range(0x23E9, 0x23FF)}   # ⏰ ⏸ ⏹ ⏻…


def emoji(text):
    return {c for c in text if ord(c) >= 0x1F000 or c in CLOCKS_AND_MEDIA}


def shown_strings(source):
    """The strings of a module, without its docstrings (and comments)."""
    tree = ast.parse(source)
    docs = {id(node.body[0].value) for node in ast.walk(tree)
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)) and node.body
            and isinstance(node.body[0], ast.Expr)}
    return [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)
            and isinstance(node.value, str) and id(node) not in docs]


def test_no_emoji_is_shown():
    found = {path.name: found for path in PLUGIN.rglob("*.py")
             if (found := emoji("".join(shown_strings(path.read_text(encoding="utf-8")))))}
    found |= {path.name: found for suffix in ("*.ui", "*.ts") for path in PLUGIN.rglob(suffix)
              if (found := emoji(path.read_text(encoding="utf-8")))}
    assert not found


def test_no_emoji_in_the_manual():
    """(The same squares, in the browser.)"""
    docs = PLUGIN.parent / "docs"
    found = {str(path.relative_to(docs)): found for path in docs.rglob("*.md")
             if (found := emoji(path.read_text(encoding="utf-8")))}
    assert not found


def test_every_device_icon_is_there():
    source = (PLUGIN / "home" / "ha_home.py").read_text(encoding="utf-8")
    icons = next(ast.literal_eval(node.value) for node in ast.parse(source).body
                 if isinstance(node, ast.Assign) and node.targets[0].id == "ICONS")
    for name in set(icons.values()) | {"other"}:
        assert (PLUGIN / "resources" / "images" / f"device_{name}.svg").is_file(), name
