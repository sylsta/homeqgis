# HomeQGIS: checks, translations, manual and the plugin's zip.
#
#   make              this help
#   make check        the same checks as the CI (syntax, names, translations, forms,
#                     changelog, unit tests)
#   make translations compile resources/i18n/*.ts into the .qm files (to commit)
#   make changelog    copy CHANGELOG.md into metadata.txt (before a release)
#   make zip          dist/homeQGIS-<version>.zip, ready for QGIS
#                     (Plugins › Manage and Install Plugins › Install from ZIP)
#   make release      tag v<version> on a clean, pushed main (see PUBLISHING.md)
#   make install      the plugin into a QGIS profile (PROFILE=default), for testing
#   make screenshots  the manual's screenshots, taken in QGIS with an invented home, into
#                     screenshots/ (OPTIONS="--hidden --lang fr --only map"; see
#                     docs/images/SCREENSHOTS.md)
#   make screenshots-docs  those pictures into docs/images, for the manual (to commit)
#   make clean        remove what the build makes
#
# Needs: python3, zip, mkdocs with mkdocs-material (requirements/documentation.txt),
# pytest (requirements/testing.txt); Qt's lrelease only to compile the translations
# (qttools5-dev-tools or qt6-l10n-tools); PyQt5 for the forms check (python3-pyqt5),
# skipped without it.

PLUGIN  := homeQGIS
PYTHON  ?= python3
VERSION := $(shell sed -n 's/^version=//p' $(PLUGIN)/metadata.txt)
DIST    := dist
ZIP     := $(DIST)/$(PLUGIN)-$(VERSION).zip
PROFILE ?= default
# Where QGIS keeps a profile's plugins (Linux; set QGIS_PLUGINS elsewhere)
QGIS_PLUGINS ?= $(HOME)/.local/share/QGIS/QGIS3/profiles/$(PROFILE)/python/plugins

.DEFAULT_GOAL := help
.PHONY: help check translations changelog doc zip release install clean \
	screenshots screenshots-docs

help:
	@sed -n 's/^#   //p' Makefile
	@echo
	@echo "Version: $(VERSION) (from $(PLUGIN)/metadata.txt)"

check:
	$(PYTHON) -m compileall -q $(PLUGIN) scripts pi
	$(PYTHON) scripts/check_names.py
	$(PYTHON) scripts/check_translations.py
	$(PYTHON) scripts/changelog_to_metadata.py --check
	$(PYTHON) scripts/check_security.py
	@if $(PYTHON) -c "import pytest" 2>/dev/null; then \
		$(PYTHON) -m pytest -q tests/unit; \
	else \
		echo "pytest not found: unit tests not run (requirements/testing.txt)."; \
	fi
	@if $(PYTHON) -c "import PyQt5" 2>/dev/null; then \
		$(PYTHON) scripts/check_ui.py; \
	else \
		echo "PyQt5 not found: Qt Designer forms not checked (python3-pyqt5)."; \
	fi

translations:
	scripts/compile_translations.sh

changelog:
	$(PYTHON) scripts/changelog_to_metadata.py

screenshots:
	$(PYTHON) scripts/screenshots.py $(OPTIONS)

screenshots-docs:
	$(PYTHON) scripts/screenshots.py --docs

# The manual, also copied into the plugin (its "User manual" entry opens it)
# mkdocs: on the PATH, else as a Python module (pip install --user puts it in
# ~/.local/bin, not always on the PATH); MKDOCS=... to use another one (a venv's).
MKDOCS ?= $(shell command -v mkdocs 2>/dev/null || { $(PYTHON) -c "import mkdocs" 2>/dev/null && echo "$(PYTHON) -m mkdocs"; })

doc:
	@test -n "$(MKDOCS)" || { \
		echo "mkdocs not found: the manual (and so the zip) cannot be built. Install it with"; \
		echo "  pipx install mkdocs && pipx inject mkdocs mkdocs-material mkdocs-static-i18n"; \
		echo "or in a virtual environment:"; \
		echo "  python3 -m venv ~/.venvs/mkdocs"; \
		echo "  ~/.venvs/mkdocs/bin/pip install 'mkdocs>=1.6,<2' 'mkdocs-material>=9.5,<10' 'mkdocs-static-i18n>=1.2,<2'"; \
		echo "  make release MKDOCS=~/.venvs/mkdocs/bin/mkdocs"; \
		exit 1; }
	$(MKDOCS) build --strict -q -d site
	rm -rf $(PLUGIN)/resources/help
	cp -r site $(PLUGIN)/resources/help

zip: check doc
	@test -n "$(VERSION)" || { echo "No version in $(PLUGIN)/metadata.txt"; exit 1; }
	@for ts in $(PLUGIN)/resources/i18n/*.ts; do test -f "$${ts%.ts}.qm" \
		|| { echo "$${ts%.ts}.qm missing: make translations, then commit it."; exit 1; }; done
	mkdir -p $(DIST)
	rm -f $(ZIP)
	@# The licence goes inside the package too: plugins.qgis.org requires <package>/LICENSE
	cp LICENSE $(PLUGIN)/LICENSE
	zip -qr $(ZIP) $(PLUGIN) \
		-x '*__pycache__*' '*.py[cod]' '$(PLUGIN)/resources/i18n/*.ts' '*.swp' '*.autosave' \
		'*/.DS_Store' '*/.gitignore'; status=$$?; rm -f $(PLUGIN)/LICENSE; exit $$status
	$(PYTHON) scripts/check_package.py $(ZIP)
	@echo "$(ZIP): $$(du -h $(ZIP) | cut -f1), $$(unzip -l $(ZIP) | tail -1 | awk '{print $$2}') files"

# A release: the tag of a committed, pushed main whose version is X.Y.Z. Pushing the
# tag makes the CI build the zip, the GitHub release and the upload to
# plugins.qgis.org (PUBLISHING.md).
release:
	@test "$$(git rev-parse --abbrev-ref HEAD)" = main || { echo "Not on main."; exit 1; }
	@echo "$(VERSION)" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$$' \
		|| { echo "Version $(VERSION) is not X.Y.Z."; exit 1; }
	@test -z "$$(git status --porcelain)" || { echo "Uncommitted changes: commit first."; exit 1; }
	@git fetch -q origin main
	@test "$$(git rev-parse HEAD)" = "$$(git rev-parse origin/main)" \
		|| { echo "main is not the same as origin/main: push or pull first."; exit 1; }
	@! git rev-parse -q --verify "refs/tags/v$(VERSION)" >/dev/null \
		|| { echo "Tag v$(VERSION) exists: raise the version in $(PLUGIN)/metadata.txt."; exit 1; }
	$(MAKE) zip
	git tag -a "v$(VERSION)" -m "HomeQGIS $(VERSION)"
	@echo
	@echo "Tagged v$(VERSION). To publish it: git push origin v$(VERSION)"
	@echo "(the CI then builds the zip, the GitHub release and the plugins.qgis.org upload)."

install:
	mkdir -p "$(QGIS_PLUGINS)"
	rm -rf "$(QGIS_PLUGINS)/$(PLUGIN)"
	cp -r $(PLUGIN) "$(QGIS_PLUGINS)/"
	find "$(QGIS_PLUGINS)/$(PLUGIN)" -name __pycache__ -prune -exec rm -rf {} +
	@echo "Installed in $(QGIS_PLUGINS)/$(PLUGIN): restart QGIS, or reload the plugin."

clean:
	rm -rf $(DIST) site $(PLUGIN)/resources/help
	find . -name __pycache__ -prune -exec rm -rf {} +
