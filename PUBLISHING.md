# Publishing HomeQGIS

## Branches and versions

- **`main`**: the version published or about to be: fixes only. Its metadata.txt
  version is a release, `X.Y.Z`.
- **`dev`**: the next version, with the new features. Its version is `X.Y.dev`
  (e.g. `0.4.dev`).
- After each fix on `main`, merge `main` into `dev`. Merge `dev` into `main` only once
  the version of `main` is published.
- Versions are `X.Y.Z`: a new feature raises `Y` (0.4.0), a fix raises `Z` (0.3.2).

## The CI

- On every push (`main`, `dev`) and pull request: checks, unit tests, translations
  (committed `.qm` up to date) and the manual (built strictly). No zip.
- On a tag `vX.Y.Z` only: the zip (`make zip`), a GitHub release with it (notes from
  CHANGELOG.md), and the upload to plugins.qgis.org.

The upload uses the site's REST API with a plugin token: create one on the plugin's
page on plugins.qgis.org (*Tokens* tab; it is shown once) and store it as the
repository secret `QGIS_PLUGIN_TOKEN` (*Settings › Secrets and variables ›
Actions*). Without it the release is made and the upload skipped (a warning says
so): set it, then *Re-run all jobs* of the tag's run (the release is kept, its zip
replaced, and the upload made). A token rejected by the site (HTTP 403, e.g. after
a secret rotation on its side) has to be created again.

Not XML-RPC (`plugin.upload`, with an OSGeo ID and password): the site skips every
skippable security rule for such an upload, and lists them all on the version's
Security tab as "skipped by developer". With the REST API no rule is skipped
(`scripts/upload_to_plugins_qgis.py` sends no `skip_security_rules`); only the
checks in `homeQGIS/.bandit` are suppressed, each with its reason.

## Releasing a new version (from `dev`)

1. On `dev`: in CHANGELOG.md, rename `[Unreleased]` to `[X.Y.0] - YYYY-MM-DD` and add
   an empty `[Unreleased]` above it.
2. Merge `dev` into `main` (the version of `main` being published).
3. On `main`: `version=X.Y.0` in `homeQGIS/metadata.txt`, then `make changelog`
   (CHANGELOG.md into metadata.txt), commit, push.
4. `make release`: checks that `main` is clean and pushed, builds the zip, tags
   `vX.Y.0`. Then `git push origin vX.Y.0`: the CI publishes it.
5. On `dev`: merge `main`, set `version=X.(Y+1).dev`, commit, push.

## Releasing a fix (from `main`)

1. On `main`: the fix, its line in CHANGELOG.md under `[X.Y.Z] - YYYY-MM-DD` (the new
   version), `version=X.Y.Z` in metadata.txt, `make changelog`, commit, push.
2. `make release`, then `git push origin vX.Y.Z`.
3. Merge `main` into `dev`.

## Before submitting to plugins.qgis.org

- metadata.txt has no comment, only keys and values; its changelog is CHANGELOG.md's
  (`make changelog`, checked by `make check`).
- `homepage` is the manual (Read the Docs), `repository` and `tracker` GitHub.
- The licence (LICENSE, `license=`) is GPL 3 or later, and `homeQGIS/LICENSE` is in
  the zip (`make zip` copies it there, and `scripts/check_package.py` checks the zip as
  the site's validator does).
- The site scans each version with Bandit and detect-secrets and blocks it as soon
  as Bandit reports anything above "info": a name such as `*_TOKEN`, `*_PASSWORD`,
  `*_SECRET` or `*_PASS` given a string (even a settings key or a capability name),
  a file made executable by everyone, but also a program run without its full path
  or a `/tmp` path. Checks reviewed as false alarms are skipped in
  `homeQGIS/.bandit`, with the reason; the site reads it from the top of the zip.
  `scripts/check_security.py` (in `make check` and the CI) runs Bandit with it and
  detect-secrets, and fails on any finding. Flake8 and the "suspicious files" check
  (the robot's `.sh` script) are informational only.
- A version already on plugins.qgis.org cannot be uploaded again: raise it.

## The manual

Read the Docs builds it from `main` and `dev`, following `.readthedocs.yaml`, as one
project for every language, **homeqgis**:

| | English | French |
|---|---|---|
| `main`, the published version | https://homeqgis.readthedocs.io/latest/ | https://homeqgis.readthedocs.io/latest/fr/ |
| the last tag | `/stable/` | `/stable/fr/` |
| `dev`, the next version | `/dev/` | `/dev/fr/` |

The plugin's *User manual* opens `latest`, in the language of QGIS, when the manual is
not built inside the plugin. The project's settings on readthedocs.org:

- *URL versioning scheme*: **Multiple versions without translations**;
- *Default branch*: `main` (what `latest` shows); *Default version*: `latest`;
- *Versions*: `latest`, `stable` and `dev` active;
- *Redirects*, of type *Exact*, for the addresses used until 0.6.0 (a project per
  language), which that version of the plugin still opens:

| From | To |
|---|---|
| `/en/latest/*` | `/latest/:splat` |
| `/fr/latest/*` | `/latest/fr/:splat` |
| `/en/dev/*` | `/dev/:splat` |
| `/fr/dev/*` | `/dev/fr/:splat` |

The manual used to be on GitHub Pages (https://sylsta.github.io/homeqgis/). From
0.3.1's `main` (`.github/workflows/build.yml`), Pages only holds one redirection per
page to the same page on Read the Docs, for the links already out there. That
workflow is gone once `dev` is merged into `main`, but the last deployment stays
online; turn GitHub Pages off (*Settings › Pages*) when those links no longer
matter.
