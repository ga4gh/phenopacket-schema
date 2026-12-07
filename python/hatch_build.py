"""Hatch build hook: generates the ``phenopackets`` modules from ``../proto`` with Buf.

It runs on every build from a git checkout (``uv build``, ``uv sync``, ``uv run``, ``pip install .``):

1. Copy ``../proto`` into a temporary directory, moving ``ga4gh/**`` to ``phenopackets/**`` and
   rewriting the matching ``import "ga4gh/..."`` lines (see ``RELOCATE``).
2. Run ``buf generate`` on that copy with ``buf.gen.yaml`` (protoc's ``python`` and ``pyi`` plugins).
3. Replace every ``*_pb2.py`` / ``*_pb2.pyi`` under ``src/phenopackets`` with the new output.

The generated files are gitignored and listed as hatch ``artifacts``, so the sdist contains them.
A wheel built from the sdist (by pip, uv, conda-forge, ...) therefore needs neither Buf nor
``../proto``, and the hook does nothing.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sysconfig
import tempfile
from pathlib import Path
from typing import Any

from hatchling.builders.hooks.plugin.interface import BuildHookInterface

PACKAGE = "phenopackets"
GENERATED_GLOBS = ("*_pb2.py", "*_pb2.pyi")

# Proto path prefixes to move into the phenopackets package. The VRS and VRSATILE protos are vendored
# under ga4gh/ in ../proto, but a top-level Python package called `ga4gh` would clash with other GA4GH
# libraries (e.g. `ga4gh.vrs` from vrs-python). Since 2.0.2.post2 the PyPI package has shipped them as
# `phenopackets.vrs.v1` and `phenopackets.vrsatile.v1`, so keep that layout. Only the .proto *file
# paths* change: the protobuf packages (org.ga4gh.vrs.v1, ...), wire format and JSON are untouched.
RELOCATE = {"ga4gh/": f"{PACKAGE}/"}

_IMPORT = re.compile(r'^(\s*import\s+(?:public\s+|weak\s+)?")([^"]+)(";)', re.MULTILINE)


def relocate(proto_path: str) -> str:
    for old, new in RELOCATE.items():
        if proto_path.startswith(old):
            return new + proto_path[len(old) :]
    return proto_path


def find_buf() -> str:
    # The `buf-bin` hook dependency puts `buf` in the build environment's scripts directory, which
    # isn't necessarily on PATH. Fall back to a buf on PATH (e.g. installed with Homebrew).
    scripts = Path(sysconfig.get_path("scripts"))
    for name in ("buf", "buf.exe"):
        if (scripts / name).is_file():
            return str(scripts / name)
    buf = shutil.which("buf")
    if buf is None:
        msg = "`buf` not found. Install it (https://buf.build/docs/cli/installation/) or `pip install buf-bin`."
        raise RuntimeError(msg)
    return buf


def generate(project_root: Path, proto_root: Path) -> None:
    package_dir = project_root / "src" / PACKAGE
    with tempfile.TemporaryDirectory(prefix="phenopackets-gen-") as tmp:
        staged, out = Path(tmp, "proto"), Path(tmp, "out")
        for src in sorted(proto_root.rglob("*.proto")):
            dst = staged / relocate(src.relative_to(proto_root).as_posix())
            dst.parent.mkdir(parents=True, exist_ok=True)
            text = src.read_text(encoding="utf-8")
            dst.write_text(_IMPORT.sub(lambda m: m[1] + relocate(m[2]) + m[3], text), encoding="utf-8")

        subprocess.run(
            [find_buf(), "generate", str(staged), "--template", str(project_root / "buf.gen.yaml"), "--output", str(out)],
            check=True,
        )

        generated = [p for glob in GENERATED_GLOBS for p in out.rglob(glob)]
        stray = sorted(p.relative_to(out).as_posix() for p in generated if not p.is_relative_to(out / PACKAGE))
        if stray:
            msg = f"Generated modules outside the {PACKAGE} package (add a RELOCATE entry in hatch_build.py): {stray}"
            raise RuntimeError(msg)
        if not generated:
            msg = f"buf generate produced no Python modules from {proto_root}"
            raise RuntimeError(msg)

        # Remove the previous output first, so modules for deleted or renamed protos don't linger.
        for glob in GENERATED_GLOBS:
            for old in package_dir.rglob(glob):
                old.unlink()
        for new in generated:
            dst = package_dir / new.relative_to(out / PACKAGE)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(new, dst)


class CustomBuildHook(BuildHookInterface):
    PLUGIN_NAME = "custom"

    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        project_root = Path(self.root)
        repo_root = project_root.parent
        proto_root = repo_root / "proto"
        if (repo_root / "buf.yaml").is_file() and (proto_root / PACKAGE).is_dir():
            self.app.display_info(f"Generating {PACKAGE} modules from {proto_root} with buf")
            generate(project_root, proto_root)
        elif not any((project_root / "src" / PACKAGE).rglob("*_pb2.py")):
            msg = (
                f"No generated modules in src/{PACKAGE} and no ../proto to generate them from. "
                "Build from a phenopacket-schema git checkout or from the sdist."
            )
            raise RuntimeError(msg)
        # else: building from an sdist, which already contains the generated modules.
