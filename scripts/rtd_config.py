#!/usr/bin/env python3
"""The manual of one language, as Read the Docs publishes it.

Read the Docs serves a language as a project of its own: the English manual is the
project "homeqgis" (https://homeqgis.readthedocs.io/en/latest/), the French one a
project in French added to it as a translation (…/fr/latest/). Each project builds
the same repository; .readthedocs.yaml runs this script first, with the project's
language and version (READTHEDOCS_LANGUAGE, READTHEDOCS_VERSION), and builds what
it writes:

- rtd_docs/: the pages of that language only, as plain page.md files: for French,
  page.fr.md becomes page.md (the English page where there is no translation yet), and
  the screenshot clean.fr.png becomes clean.png (scripts/screenshots.py);
  an admonition without a title gets the translated one (!!! tip -> "Astuce");
- mkdocs.rtd.yml: mkdocs.yml without the mkdocs-static-i18n plugin (one language
  per build), the navigation titles, site name, theme and search language of that
  language, its address on Read the Docs, and Material's language switcher
  pointing to the other projects (same version).

mkdocs.yml itself is unchanged: the build of the manual put into the plugin keeps
both languages in one site (English at the root, French under fr/).

Usage: python3 scripts/rtd_config.py [language] [version]   (defaults: en, latest)
"""

import os
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT_DOCS = ROOT / "rtd_docs"
OUT_CONFIG = ROOT / "mkdocs.rtd.yml"
HOST = "https://homeqgis.readthedocs.io"
ADMONITION = re.compile(r'^(\s*(?:!!!|\?\?\?\+?)\s+)([a-z]+)\s*$')


def i18n_options(config):
    """The mkdocs-static-i18n options of mkdocs.yml, and the plugin list without it."""
    plugins, options = [], {}
    for plugin in config.get("plugins", []):
        if isinstance(plugin, dict) and "i18n" in plugin:
            options = plugin["i18n"] or {}
        else:
            plugins.append(plugin)
    return options, plugins


def translate_nav(nav, titles):
    """The navigation with its titles translated (titles: English -> translation)."""
    result = []
    for entry in nav:
        if isinstance(entry, dict):
            result.append({titles.get(k, k): translate_nav(v, titles) if isinstance(v, list)
                           else v for k, v in entry.items()})
        else:
            result.append(entry)
    return result


def localise_page(text, admonitions):
    """A page: admonitions without a title get the translated one."""
    lines = []
    for line in text.splitlines(keepends=True):
        match = ADMONITION.match(line.rstrip("\n"))
        if match and match.group(2) in admonitions:
            line = f'{match.group(1)}{match.group(2)} "{admonitions[match.group(2)]}"\n'
        lines.append(line)
    return "".join(lines)


def copy_docs(language, default_language, admonitions):
    """rtd_docs/: the pages of one language (see the module's docstring)."""
    if OUT_DOCS.exists():
        shutil.rmtree(OUT_DOCS)
    for source in DOCS.rglob("*"):
        if source.is_dir():
            continue
        relative = source.relative_to(DOCS)
        suffix = f".{language}{source.suffix}"
        if re.search(r"\.[a-z]{2}\.(md|png)$", source.name):   # a translation
            if language == default_language or not source.name.endswith(suffix):
                continue
            relative = relative.with_name(source.name[:-len(suffix)] + source.suffix)
        elif source.suffix in (".md", ".png") and language != default_language \
                and source.with_name(source.stem + suffix).exists():
            continue   # translated: its translation is copied instead
        target = OUT_DOCS / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix == ".md":
            target.write_text(localise_page(source.read_text(encoding="utf-8"), admonitions),
                              encoding="utf-8")
        else:
            shutil.copy2(source, target)


def main(language="en", version="latest"):
    config = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
    options, plugins = i18n_options(config)
    languages = options.get("languages", [])
    default = next((l["locale"] for l in languages if l.get("default")), "en")
    settings = next((l for l in languages if l["locale"] == language), None)
    if settings is None:
        sys.exit(f"{language}: not a language of mkdocs.yml")

    copy_docs(language, default, settings.get("admonition_translations") or {})
    config["docs_dir"] = OUT_DOCS.name
    config["plugins"] = [{"search": {"lang": language}} if p == "search" else p
                         for p in plugins]
    config.setdefault("theme", {})["language"] = language
    for key in ("site_name", "site_description"):
        if settings.get(key):
            config[key] = settings[key]
    if settings.get("nav_translations"):
        config["nav"] = translate_nav(config["nav"], settings["nav_translations"])
    if language != default:
        config["edit_uri"] = ""   # its pages are page.<language>.md: no "edit" link
    config["site_url"] = (os.environ.get("READTHEDOCS_CANONICAL_URL")
                          or f"{HOST}/{language}/{version}/")
    # Material's language switcher: the same version in the other projects
    config.setdefault("extra", {})["alternate"] = [
        {"name": l.get("name", l["locale"]), "lang": l["locale"],
         "link": f"/{l['locale']}/{version}/"} for l in languages]
    OUT_CONFIG.write_text("# Written by scripts/rtd_config.py: do not edit\n"
                          + yaml.safe_dump(config, allow_unicode=True, sort_keys=False),
                          encoding="utf-8")
    print(f"{OUT_CONFIG.name}: {language}, {version}, {config['site_url']}")


if __name__ == "__main__":
    main(*[arg for arg in sys.argv[1:3] if arg])
