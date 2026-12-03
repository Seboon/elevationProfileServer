#!/usr/bin/env python3
# Elevation Profile Server - Copyright (C) 2026 Sébastien Poudroux / Kheper 3D - GPL v2 or later
"""
Build the package for the official QGIS plugin repository (plugins.qgis.org):
dist/elevationProfile_<version>.zip, containing only the files the plugin needs.

    python make_release.py
"""
import configparser
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
# Folder name inside the zip = plugin id on plugins.qgis.org
PACKAGE = "elevationProfileServer"
# Files shipped in the zip (everything else stays in the code repository only)
FILES = ["__init__.py", "server.py", "service.py", "filter.py", "elevation.py",
         "copernicus.py", "logger.py", "metadata.txt", "icon.png", "LICENSE", "README.md"]


def metadata():
    parser = configparser.ConfigParser(interpolation=None)
    parser.read(os.path.join(ROOT, "metadata.txt"), encoding="utf-8")
    return parser["general"]


def check(meta):
    errors = []
    for key in ("homepage", "tracker", "repository"):
        value = meta.get(key, "")
        if not value.startswith("https://") or "<" in value:
            errors.append("metadata.txt: '%s' must be a real public https link (now: %s)" % (key, value))
    for name in FILES:
        if not os.path.exists(os.path.join(ROOT, name)):
            errors.append("missing file: " + name)
    return errors


def git(*args):
    """Output of a git command, or '' outside a git checkout."""
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def packaged_metadata(meta):
    """metadata.txt of the package, with the commit it is built from (as qgis-plugin-ci does).

    The Lizmap administration (Server information) links the version of the plugin to
    <repository>/releases/tag/<version> when commitNumber is 1 (package built from the tag of
    the version), else to <repository>/commit/<commitSha1>.
    """
    with open(os.path.join(ROOT, "metadata.txt"), encoding="utf-8") as f:
        text = f.read().rstrip("\n") + "\n"
    sha = git("rev-parse", "HEAD")
    if not sha:
        return text
    on_tag = meta["version"] in git("tag", "--points-at", "HEAD").split()
    return text + "commitNumber=%d\ncommitSha1=%s\n" % (1 if on_tag else 0, sha)


def main():
    meta = metadata()
    errors = check(meta)
    if errors:
        print("Release NOT built:\n  - " + "\n  - ".join(errors))
        return 1
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    target = os.path.join(ROOT, "dist", "%s_%s.zip" % (PACKAGE, meta["version"]))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in FILES:
            if name == "metadata.txt":
                zf.writestr(os.path.join(PACKAGE, name), packaged_metadata(meta))
            else:
                zf.write(os.path.join(ROOT, name), os.path.join(PACKAGE, name))
    size = os.path.getsize(target) / 1e6
    print("Built %s (%.2f MB)" % (target, size))
    if size > 25:
        print("WARNING: the official repository refuses packages over 25 MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
