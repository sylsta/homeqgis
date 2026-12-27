#!/usr/bin/env python3
"""Take the screenshots of the manual in QGIS (make screenshots).

QGIS is started once per language of the plugin (English and every translation found in
resources/i18n) on a throw-away profile, with this working tree and an invented home: a
robot, Home Assistant, Kodi and other servers that do not exist (screenshots_home.py).
Your profiles, servers, tokens and maps are neither read nor shown, and nothing on your
network is asked anything. The pictures are taken by screenshots_qgis.py, which runs inside
QGIS; this file prepares the profile, plays the servers, waits, and says what was taken.

    python3 scripts/screenshots.py                       # every language
    python3 scripts/screenshots.py --lang fr --only clean map
    python3 scripts/screenshots.py --hidden              # in a virtual screen (Linux)
    python3 scripts/screenshots.py --theme "Night Mapping" --scale 2
    python3 scripts/screenshots.py --qgis /usr/bin/qgis4
    python3 scripts/screenshots.py --docs                # those taken: into docs/images

On Windows, give the full path of QGIS (--qgis "C:\\...\\bin\\qgis-bin.exe" or the .bat).
Only the standard library is used: any Python from 3.9 on.
"""

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import screenshots_home  # noqa: E402 (next to this file)

ROOT = HERE.parent
PACKAGE = ROOT / "homeQGIS"
DOCS = ROOT / "docs"
IMAGES = DOCS / "images"

PROFILE = "screenshots"
SOURCE_LANGUAGE = "en"                          # of the source texts: no translation file
LOCALES = {"en": "en_GB", "fr": "fr_FR"}        # when the language alone is not enough
SIZE = "1280x860"                               # of the pictures of QGIS as a whole
WHOLE = ("overview", "map")                     # these pictures; the others are cut out
VARIABLE = "HOMEQGIS_SCREENSHOTS"               # what the scripts tell each other (JSON)
REPORT = "report.json"


def languages():
    """English and each homeqgis_<language>.ts: a new translation needs no change here."""
    files = (PACKAGE / "resources" / "i18n").glob("*.ts")
    return sorted({SOURCE_LANGUAGE, *(file.stem.rsplit("_", 1)[1] for file in files)})


def not_compiled(asked):
    """The languages asked without their .qm file: their pictures would be in English."""
    return [lang for lang in asked if lang != SOURCE_LANGUAGE
            and not (PACKAGE / "resources" / "i18n" / f"homeqgis_{lang}.qm").is_file()]


def pictures_of_the_docs(docs=DOCS):
    """The names (without .png) of the screenshots the English pages show. Icons and the
    logo are drawings, not taken here; images/SCREENSHOTS.md is a guide, not a page."""
    link = re.compile(r"!\[[^\]]*\]\((?:\.\./)*images/([\w-]+)\.png\)")
    pages = [page for page in docs.rglob("*.md")
             if page.parent.name != "images" and not re.search(r"\.[a-z]{2}\.md$", page.name)]
    names = {name for page in pages for name in link.findall(page.read_text("utf-8"))}
    return sorted(name for name in names if not name.startswith("icon-"))


def docs_name(name, lang):
    """clean.png in English, clean.fr.png in French: as mkdocs-static-i18n expects."""
    return f"{name}.png" if lang == SOURCE_LANGUAGE else f"{name}.{lang}.png"


def png_size(file):
    return struct.unpack(">II", file.read_bytes()[16:24])


def to_docs(taken, images=IMAGES, docs=DOCS):
    """Copy to docs/images the pictures its pages show, in every language: all or none, so
    that the pages do not mix two versions of the plugin. With pngquant installed they
    weigh about three times less (each set stays in the history of the repository, and in
    the plugin's manual)."""
    names, wrong = pictures_of_the_docs(docs), []
    size = tuple(int(value) for value in SIZE.split("x"))
    for lang in languages():
        for name in names:
            file = taken / lang / f"{name}.png"
            if not file.is_file():
                wrong.append(f"{lang}/{name}.png: not taken")
            elif name in WHOLE and png_size(file) != size:
                wrong.append(f"{lang}/{name}.png: not {SIZE}")
    if wrong:
        print(f"Nothing copied from {taken}:", *wrong, sep="\n  ")
        print('Run "make screenshots" first.')
        return False
    copied = []
    for lang in languages():
        for name in names:
            copied.append(images / docs_name(name, lang))
            shutil.copyfile(taken / lang / f"{name}.png", copied[-1])
    lighter = shutil.which("pngquant")
    if lighter:   # (another code than 0 only says that a file was left as it was)
        subprocess.run([lighter, "--force", "--ext", ".png", "--skip-if-larger", "--strip",
                        "--", *map(str, copied)], check=False)
    else:
        print("pngquant is not installed: the pictures are copied as they are (heavier).")
    weight = sum(file.stat().st_size for file in copied) / 1e6
    print(f"{len(copied)} picture(s), {weight:.1f} MB, in {images}")
    print("Look at them, then commit them.")
    return True


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Take the screenshots of the manual in QGIS, on a throw-away profile "
                    "with an invented home.")
    known = languages()
    parser.add_argument("--lang", nargs="+", choices=known, default=known,
                        help="languages (all those of the plugin by default)")
    parser.add_argument("--out", type=Path, default=ROOT / "screenshots",
                        help="folder of the pictures, one sub-folder per language")
    parser.add_argument("--docs", action="store_true",
                        help="take nothing: copy the pictures already taken to docs/images")
    parser.add_argument("--only", nargs="+", default=[], metavar="WORD",
                        help="only the pictures whose name contains one of these words")
    parser.add_argument("--qgis", default="qgis", help="QGIS program to start")
    parser.add_argument("--theme", default="", help='QGIS theme, e.g. "Night Mapping"')
    parser.add_argument("--size", default=SIZE, help=f"size of QGIS, in pixels ({SIZE})")
    parser.add_argument("--scale", type=float, default=1,
                        help="2 for pictures twice as fine")
    parser.add_argument("--hidden", action="store_true",
                        help="in a virtual screen (Linux, needs xvfb-run)")
    parser.add_argument("--timeout", type=int, default=600,
                        help="seconds given to each language")
    args = parser.parse_args(argv)
    try:
        args.size = [int(value) for value in args.size.lower().split("x")]
        if len(args.size) != 2:
            raise ValueError
    except ValueError:
        parser.error("--size is like 1280x860")
    return args


def make_profile(base, locale, port):
    """Write the throw-away profile under base and return it. The plugin is copied, not
    linked: nothing is written in the working tree."""
    profile = base / "profiles" / PROFILE
    shutil.copytree(PACKAGE, profile / "python" / "plugins" / PACKAGE.name,
                    ignore=shutil.ignore_patterns("__pycache__", "help"))
    settings = f"""[PythonPlugins]
{PACKAGE.name}=true

[locale]
overrideFlag=true
userLocale={locale}
globalLocale={locale}

[proxy]
proxyEnabled=true
proxyType=HttpProxy
proxyHost=127.0.0.1
proxyPort={port}

[qgis]
showTips=false
checkVersion=false
"""
    for major in (3, 4):   # QGIS 3 and QGIS 4 each read their own
        file = profile / "QGIS" / f"QGIS{major}.ini"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(settings, encoding="utf-8")
    return profile


def command(args, base):
    line = [args.qgis, "--nologo", "--noversioncheck", "--profiles-path", str(base),
            "--profile", PROFILE, "--code", str(HERE / "screenshots_qgis.py")]
    if args.hidden:
        width, height = (round(value * args.scale) + 100 for value in args.size)
        line = ["xvfb-run", "-a", "-s", f"-screen 0 {width}x{height}x24", *line]
    return line


def environment(args, order):
    """The variables of QGIS: ours, without those that would lead to another
    authentication database, configuration or proxy than the throw-away ones."""
    left_out = {"QGIS_AUTH_DB_DIR_PATH", "QGIS_CUSTOM_CONFIG_PATH",
                "QGIS_GLOBAL_SETTINGS_FILE", "QGIS_PLUGINPATH", "HTTP_PROXY", "NO_PROXY"}
    env = {key: value for key, value in os.environ.items() if key.upper() not in left_out}
    env[VARIABLE] = json.dumps(order)
    if args.scale != 1:
        env["QT_SCALE_FACTOR"] = str(args.scale)
    return env


def take(args, lang):
    """Take the pictures in one language; False if one is missing."""
    out = args.out.expanduser().resolve() / lang
    out.mkdir(parents=True, exist_ok=True)
    report, log = out / REPORT, out / "qgis.log"
    if report.exists():
        report.unlink()
    base = Path(tempfile.mkdtemp(prefix="homeqgis-screenshots-"))
    server, port = screenshots_home.serve(lang)
    try:
        profile = make_profile(base, LOCALES.get(lang, lang), port)
        order = {"profile": str(profile), "project": str(base / "HomeQGIS" / "robot.qgz"),
                 "scripts": str(HERE), "out": str(out), "report": str(report), "lang": lang,
                 "only": args.only, "theme": args.theme, "size": args.size,
                 "scale": args.scale, "port": port}
        print(f"[{lang}] QGIS is starting, leave its window alone…", flush=True)
        with log.open("wb") as stream:
            try:
                subprocess.run(command(args, base), env=environment(args, order), cwd=base,
                               stdout=stream, stderr=subprocess.STDOUT, timeout=args.timeout,
                               check=False)
            except FileNotFoundError as exc:
                sys.exit(f"Program not found: {exc.filename} (see --qgis, --hidden)")
            except subprocess.TimeoutExpired:
                print(f"[{lang}] stopped after {args.timeout} s (--timeout)")
    finally:
        server.shutdown()
        shutil.rmtree(base, ignore_errors=True)
    return tell(lang, out, report, log)


def tell(lang, out, report, log):
    """Say what was taken, and why the rest was not."""
    if not report.is_file():
        print(f"[{lang}] no picture taken: QGIS did not answer, see {log}")
        return False
    done = json.loads(report.read_text(encoding="utf-8"))
    for name in done["taken"]:
        print(f"  ok   {name}")
    for name, reason in done["failed"]:
        print(f"  FAIL {name}: {reason}")
    complete = done["finished"] and not done["failed"]
    if complete:
        report.unlink()
        log.unlink()
    elif not done["finished"]:
        print(f"[{lang}] QGIS stopped before the end, see {log}")
    print(f"[{lang}] {len(done['taken'])} picture(s) in {out}")
    return complete


def main(argv=None):
    args = parse_args(argv)
    if args.docs:
        return 0 if to_docs(args.out.expanduser().resolve()) else 1
    missing = not_compiled(args.lang)
    if missing:
        sys.exit(f'Not compiled: {", ".join(missing)}. Run "make translations" first.')
    return 0 if all([take(args, lang) for lang in args.lang]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
