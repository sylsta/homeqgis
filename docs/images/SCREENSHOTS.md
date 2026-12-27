# The manual's screenshots

They are taken by a script, in QGIS, in every language of the plugin:

```sh
make screenshots         # takes them, into screenshots/<language>/ (about a minute each)
make screenshots-docs    # those the pages show: into this folder, to look at and commit
```

QGIS opens on a throw-away profile, with this working tree and an invented home: a robot,
Home Assistant, Kodi and other servers that do not exist. Your profiles, servers, tokens and
map are neither read nor shown, and nothing on your network is contacted. Leave the window
alone while it works; QGIS can stay open beside it.

Options, with `make screenshots OPTIONS="…"`:

| Option | Effect |
|---|---|
| `--lang fr` | one language |
| `--only map home` | the pictures whose name contains one of these words |
| `--hidden` | in a virtual screen (Linux, needs `xvfb-run`) |
| `--qgis /usr/bin/qgis4` | another QGIS |
| `--theme "Night Mapping"`, `--scale 2` | a QGIS theme; pictures twice as fine |

`make screenshots-docs` copies all of them or none, `clean.png` for English and
`clean.fr.png` for French: the pages of both link to `clean.png`. Install `pngquant` to make
them about three times lighter.

## Adding one

1. In `scripts/screenshots_qgis.py`, write a method of `Studio` with `@shot("name")`: it
   brings the panel to the wanted state and returns the widget to photograph.
2. Show it in a page: `![What it shows](images/name.png)`.

What the servers of the invented home answer is in `scripts/screenshots_home.py`. A capability
of the robot that the plugin newly uses goes there too. The icons (`icon-*.png`) and the logo
are not screenshots.
