#!/usr/bin/env python3
"""Keeps the version of every library in this repository in step with the VERSION file.

    python3 scripts/version.py                    # print the version in VERSION
    python3 scripts/version.py set 2.0.3          # write a new version to VERSION and every manifest
    python3 scripts/version.py set                # re-apply VERSION to every manifest
    python3 scripts/version.py check              # fail if any manifest or lockfile disagrees with VERSION
    python3 scripts/version.py check --tag v2.0.3 # ... or if the release tag doesn't match VERSION
    python3 scripts/version.py check-bump         # fail if the schema changed but VERSION is only a patch bump

VERSION holds one version, X.Y.Z or X.Y.Z-{alpha,beta,rc}.N, which is used as-is by Maven, Cargo and npm.
Python gets the PEP 440 spelling of the same version (2.1.0-rc.1 -> 2.1.0rc1).

`set` edits the manifests directly, then refreshes the lockfiles with uv, cargo and npm (each is skipped with
a warning if the tool isn't installed; `check` then reports the stale lockfile). Needs Python 3.11+.

`check-bump` compares the schema in proto/ with the one in the last release tag (or --against TAG), without
comments: `buf build --exclude-source-info`. A patch release must leave it identical, so only comments,
documentation and the libraries' packaging can change; anything else needs at least a minor release. When
VERSION hasn't been bumped since that release yet, it only reports what the next release has to be. Needs git
and the Buf CLI (on PATH, or run with uvx from the buf-bin package).
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_FILE = ROOT / "VERSION"
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-(alpha|beta|rc)\.(\d+))?$")
PEP440_PRE = {"alpha": "a", "beta": "b", "rc": "rc"}
# Release tags: v2.1.0 from now on. Earlier releases were tagged without the v (2.0.0).
RELEASE_TAG_RE = re.compile(r"^v?(\d+\.\d+\.\d+)$")
PROTO = "proto"
BUF_BIN = "buf-bin==1.76.0"  # the Buf CLI the Python build uses (python/pyproject.toml)

POM = ROOT / "java" / "pom.xml"
PYPROJECT = ROOT / "python" / "pyproject.toml"
UV_LOCK = ROOT / "python" / "uv.lock"
CARGO_TOML = ROOT / "rust" / "Cargo.toml"
CARGO_LOCK = ROOT / "rust" / "Cargo.lock"
PACKAGE_JSON = ROOT / "js" / "package.json"
PACKAGE_LOCK = ROOT / "js" / "package-lock.json"


def parse(version: str) -> re.Match[str]:
    match = VERSION_RE.match(version)
    if match is None:
        sys.exit(f"Invalid version {version!r}: expected X.Y.Z or X.Y.Z-alpha.N / -beta.N / -rc.N")
    return match


def python_version(version: str) -> str:
    major, minor, patch, pre, pre_n = parse(version).groups()
    return f"{major}.{minor}.{patch}" + (f"{PEP440_PRE[pre]}{pre_n}" if pre else "")


def read_version() -> str:
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    parse(version)
    return version


# --- reading the versions ---------------------------------------------------------------------------------


def manifest_versions() -> dict[str, tuple[str, str]]:
    """{location: (found, expected-spelling-key)}; the key is 'semver' or 'python'."""
    pom = ET.parse(POM).getroot()
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    package_lock = json.loads(PACKAGE_LOCK.read_text(encoding="utf-8"))

    def lock_entry(path: Path, name: str) -> str:
        for package in tomllib.loads(path.read_text(encoding="utf-8")).get("package", []):
            if package["name"] == name:
                return package["version"]
        return "<missing>"

    return {
        "java/pom.xml": (pom.findtext("m:version", namespaces=ns), "semver"),
        "python/pyproject.toml": (tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["version"], "python"),
        "python/uv.lock": (lock_entry(UV_LOCK, "phenopackets"), "python"),
        "rust/Cargo.toml": (tomllib.loads(CARGO_TOML.read_text(encoding="utf-8"))["package"]["version"], "semver"),
        "rust/Cargo.lock": (lock_entry(CARGO_LOCK, "phenopacket-schema"), "semver"),
        "js/package.json": (json.loads(PACKAGE_JSON.read_text(encoding="utf-8"))["version"], "semver"),
        "js/package-lock.json": (package_lock["version"], "semver"),
        'js/package-lock.json packages[""]': (package_lock["packages"][""]["version"], "semver"),
    }


# --- writing the versions ---------------------------------------------------------------------------------


def replace_once(path: Path, pattern: str, replacement: str) -> None:
    text = path.read_text(encoding="utf-8")
    new_text, count = re.subn(pattern, replacement, text, count=1, flags=re.MULTILINE)
    if count != 1:
        sys.exit(f"{path.relative_to(ROOT)}: couldn't find the version to replace ({pattern})")
    path.write_text(new_text, encoding="utf-8")


def run(tool: str, args: list[str], cwd: Path) -> None:
    if shutil.which(tool) is None:
        print(f"warning: {tool} not found, so {cwd.relative_to(ROOT)}'s lockfile wasn't updated", file=sys.stderr)
        return
    subprocess.run([tool, *args], cwd=cwd, check=True)


def set_version(version: str) -> None:
    parse(version)
    VERSION_FILE.write_text(version + "\n", encoding="utf-8")

    # The project's own <version>, which directly follows its <artifactId> (not a dependency's or plugin's).
    replace_once(POM, r"(<artifactId>phenopacket-schema</artifactId>\s*<version>)[^<]+(</version>)", rf"\g<1>{version}\g<2>")
    # The first top-level `version = "..."` line is [project]'s / [package]'s (dependency versions are inline).
    replace_once(PYPROJECT, r'^version = "[^"]*"', f'version = "{python_version(version)}"')
    replace_once(CARGO_TOML, r'^version = "[^"]*"', f'version = "{version}"')
    replace_once(PACKAGE_JSON, r'^(  "version": )"[^"]*"', rf'\g<1>"{version}"')

    run("uv", ["lock", "--quiet"], ROOT / "python")
    run("cargo", ["update", "--quiet", "--offline", "--package", "phenopacket-schema"], ROOT / "rust")
    run("npm", ["install", "--package-lock-only", "--ignore-scripts", "--no-audit", "--no-fund", "--silent"], ROOT / "js")
    print(f"Set version {version} (Python: {python_version(version)})")


# --- checking the versions --------------------------------------------------------------------------------


def check(tag: str | None) -> None:
    version = read_version()
    expected = {"semver": version, "python": python_version(version)}
    problems = [
        f"{location}: {found} (expected {expected[spelling]})"
        for location, (found, spelling) in manifest_versions().items()
        if found != expected[spelling]
    ]
    if tag is not None and tag != f"v{version}":
        problems.append(f"tag {tag} doesn't match VERSION (expected v{version})")
    if problems:
        print(f"VERSION is {version}, but:", *problems, sep="\n  ", file=sys.stderr)
        print("Run `python3 scripts/version.py set` to bring everything in line with VERSION.", file=sys.stderr)
        sys.exit(1)
    print(f"All libraries are at version {version}" + (f", matching tag {tag}" if tag else ""))


# --- checking the version bump against the schema --------------------------------------------------------


def version_key(version: str) -> tuple[int, ...]:
    """Sorts versions by semver precedence: 2.1.0-alpha.1 < 2.1.0-rc.1 < 2.1.0."""
    major, minor, patch, pre, pre_n = parse(version).groups()
    pre_key = (list(PEP440_PRE).index(pre), int(pre_n)) if pre else (len(PEP440_PRE), 0)
    return int(major), int(minor), int(patch), *pre_key


def bump(previous: str, version: str) -> str | None:
    """'major', 'minor' or 'patch' for a release of `version` after `previous`; None if it's the same version."""
    if version == previous:
        return None
    if version_key(version) < version_key(previous):
        sys.exit(f"VERSION {version} is lower than the previous release, {previous}")
    old, new = parse(previous).groups()[:2], parse(version).groups()[:2]
    if new[0] != old[0]:
        return "major"
    return "minor" if new[1] != old[1] else "patch"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def previous_release(version: str) -> str | None:
    """The highest final release tag at or below VERSION. A tag for VERSION itself only counts once the
    release is behind us: on the release commit (the tag points at HEAD) it's the release being checked."""
    head = git("rev-parse", "HEAD")
    candidates = []
    for tag in git("tag", "--list").splitlines():
        match = RELEASE_TAG_RE.match(tag)
        if match is None or version_key(match[1]) > version_key(version):
            continue
        if match[1] == version and git("rev-list", "-n", "1", tag) == head:
            continue
        candidates.append((version_key(match[1]), tag))
    return max(candidates)[1] if candidates else None


def buf_command() -> list[str]:
    if shutil.which("buf"):
        return ["buf"]
    if shutil.which("uvx"):
        return ["uvx", "--quiet", "--from", BUF_BIN, "buf"]
    sys.exit("check-bump needs the Buf CLI: install it (https://buf.build/docs/installation) or uv")


def schema(proto_dir: Path) -> dict[str, dict]:
    """{file name: FileDescriptorProto as JSON} for the schema, without comments or imported files."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "schema.json"
        subprocess.run(
            [*buf_command(), "build", str(proto_dir), "--exclude-source-info", "--exclude-imports",
             "--as-file-descriptor-set", "-o", str(out)],
            check=True,
        )
        return {file["name"]: file for file in json.loads(out.read_text(encoding="utf-8")).get("file", [])}


def schema_at(tag: str) -> dict[str, dict] | None:
    """The schema in proto/ at a tag, or None if the tag predates proto/ (releases up to 2.0.2)."""
    if not git("ls-tree", "-d", "--name-only", tag, PROTO):
        return None
    archive = subprocess.run(["git", "archive", tag, PROTO], cwd=ROOT, check=True, capture_output=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(tmp, filter="data")
        return schema(Path(tmp) / PROTO)


def schema_changes(old: dict[str, dict], new: dict[str, dict]) -> list[str]:
    """What differs, e.g. 'phenopackets/schema/v2/core/medical_action.proto: Dose, Treatment'."""
    changes = []
    for name in sorted(old.keys() | new.keys()):
        if name not in new:
            changes.append(f"{name}: removed")
        elif name not in old:
            changes.append(f"{name}: added")
        elif old[name] != new[name]:
            changed = []
            for kind in ("messageType", "enumType", "service", "extension"):
                before = {d["name"]: d for d in old[name].get(kind, [])}
                after = {d["name"]: d for d in new[name].get(kind, [])}
                changed += [d for d in sorted(before.keys() | after.keys()) if before.get(d) != after.get(d)]
            rest = [k for k in old[name].keys() | new[name].keys()
                    if k not in ("messageType", "enumType", "service", "extension") and old[name].get(k) != new[name].get(k)]
            changed += sorted(rest)  # e.g. options, dependency (imports)
            changes.append(f"{name}: {', '.join(changed)}")
    return changes


def annotate(level: str, message: str) -> None:
    """Prints a message, as a GitHub Actions annotation when running there."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::{level}::{message.splitlines()[0]}", flush=True)
    print(message, file=sys.stderr if level == "error" else sys.stdout, flush=True)


def check_bump(against: str | None) -> None:
    version = read_version()
    tag = against or previous_release(version)
    if tag is None:
        print(f"No release tag before {version}, so there's no schema to compare with")
        return
    previous = RELEASE_TAG_RE.match(tag)
    if previous is None:
        sys.exit(f"{tag} isn't a release tag (vX.Y.Z)")
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}"], cwd=ROOT,
                      capture_output=True).returncode != 0:
        sys.exit(f"There's no tag {tag} (fetch the tags with `git fetch --tags`)")
    old = schema_at(tag)
    if old is None:
        print(f"{tag} predates the proto/ directory, so there's no schema to compare with")
        return
    changes = schema_changes(old, schema(ROOT / PROTO))
    kind = bump(previous[1], version)
    major, minor, _ = (int(n) for n in previous[1].split("."))
    needed = f"{major}.{minor + 1}.0"
    listed = "".join(f"\n  {change}" for change in changes)

    if not changes:
        print(f"The schema is unchanged since {tag} (comments aside), so any release can follow it")
    elif kind is None:
        annotate("notice", f"The schema has changed since {tag}, so the next release must be at least {needed}:{listed}")
    elif kind == "patch":
        annotate("error", f"VERSION {version} is a patch release after {tag}, but the schema has changed, so it must be "
                          f"at least {needed} (run `python3 scripts/version.py set {needed}`):{listed}")
        sys.exit(1)
    else:
        print(f"VERSION {version} is a {kind} release after {tag}, which allows the schema changes:{listed}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command")
    set_parser = commands.add_parser("set", help="write a version to VERSION and every manifest")
    set_parser.add_argument("version", nargs="?", help="the new version (default: the one in VERSION)")
    check_parser = commands.add_parser("check", help="check every manifest and lockfile matches VERSION")
    check_parser.add_argument("--tag", help="also check this git tag (e.g. $GITHUB_REF_NAME) is v<VERSION>")
    bump_parser = commands.add_parser("check-bump", help="check VERSION is a big enough bump for the schema changes")
    bump_parser.add_argument("--against", metavar="TAG", help="the release to compare with (default: the last one)")
    args = parser.parse_args()

    if args.command == "set":
        set_version(args.version or read_version())
    elif args.command == "check":
        check(args.tag)
    elif args.command == "check-bump":
        check_bump(args.against)
    else:
        print(read_version())


if __name__ == "__main__":
    main()
