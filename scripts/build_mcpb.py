# -*- coding: utf-8 -*-
"""
Build & Validate Claude Desktop `.mcpb` Bundle (MCPB v0.4, `server.type: "uv"`).

Packages `manifest.json`, `pyproject.toml`, `LICENSE`, `README.md`, `SKILL.md`,
`.mcpbignore`, and `src/jurisatlas_mcp/*.py` into `dist/jurisatlas-mcp.mcpb`
and runs strict structural & manifest schema validation on the generated archive.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tomllib
import zipfile
from typing import Any, Dict, List, Optional

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "dist" / "jurisatlas-mcp.mcpb"

REQUIRED_ROOT_FILES = (
    "manifest.json",
    "pyproject.toml",
    "LICENSE",
    "README.md",
    "SKILL.md",
)

OPTIONAL_ROOT_FILES = (".mcpbignore",)

EXPECTED_TOOL_NAMES = {
    "list_jurisdictions",
    "search_legislation",
    "search_case_law",
    "get_legal_document_markdown",
    "list_court_hierarchy",
    "search_tiered_court_decisions",
    "verify_citation",
}

EXPECTED_PROMPT_NAMES = {
    "verify_citations_in_draft",
    "research_statute_and_precedent",
    "map_court_hierarchy",
}


def validate_manifest_dict(
    manifest: Dict[str, Any],
    *,
    expected_version: Optional[str] = None,
    archive_members: Optional[List[str]] = None,
) -> None:
    """Validate an MCPB v0.4 manifest dict strictly, raising ValueError on any issue."""
    if manifest.get("manifest_version") != "0.4":
        raise ValueError(
            f"Expected manifest_version '0.4', got {manifest.get('manifest_version')!r}"
        )

    for key in ("name", "display_name", "version", "description", "author", "server", "license"):
        if not manifest.get(key):
            raise ValueError(f"Missing required manifest field: {key!r}")

    if expected_version and manifest["version"] != expected_version:
        raise ValueError(
            f"Manifest version {manifest['version']!r} does not match pyproject.toml version {expected_version!r}"
        )

    server = manifest["server"]
    if not isinstance(server, dict) or server.get("type") != "uv":
        raise ValueError(f"Expected server.type == 'uv', got {server!r}")

    entry_point = server.get("entry_point", "")
    if not entry_point:
        raise ValueError("Missing server.entry_point in manifest.json")

    mcp_config = server.get("mcp_config", {})
    if not isinstance(mcp_config, dict) or mcp_config.get("command") != "uv":
        raise ValueError(f"Expected server.mcp_config.command == 'uv', got {mcp_config!r}")

    args = mcp_config.get("args", [])
    if not isinstance(args, list) or "${__dirname}" not in args:
        raise ValueError("server.mcp_config.args must reference '${__dirname}'")

    user_config = manifest.get("user_config", {})
    if "countries" not in user_config:
        raise ValueError("manifest.json must declare user_config.countries")

    tools = manifest.get("tools", [])
    declared_tools = {t.get("name") for t in tools if isinstance(t, dict)}
    if declared_tools != EXPECTED_TOOL_NAMES:
        raise ValueError(
            f"Manifest tools mismatch. Expected {sorted(EXPECTED_TOOL_NAMES)}, got {sorted(declared_tools)}"
        )

    prompts = manifest.get("prompts", [])
    declared_prompts = {p.get("name") for p in prompts if isinstance(p, dict)}
    if declared_prompts != EXPECTED_PROMPT_NAMES:
        raise ValueError(
            f"Manifest prompts mismatch. Expected {sorted(EXPECTED_PROMPT_NAMES)}, got {sorted(declared_prompts)}"
        )

    if archive_members is not None:
        member_set = set(archive_members)
        for req in REQUIRED_ROOT_FILES:
            if req not in member_set:
                raise ValueError(f"Required file {req!r} missing from .mcpb archive")
        if entry_point not in member_set:
            raise ValueError(
                f"Manifest server.entry_point {entry_point!r} does not exist in .mcpb archive"
            )
        for forbidden in ("__pycache__", ".pyc", ".venv/", "tests/", "dist/"):
            bad = [m for m in archive_members if forbidden in m]
            if bad:
                raise ValueError(f"Archive contains excluded files ({forbidden}): {bad[:3]}")


def collect_bundle_files(root_dir: pathlib.Path) -> List[pathlib.Path]:
    """Collect the clean list of files to include in the `.mcpb` ZIP archive."""
    files: List[pathlib.Path] = []

    for rel in REQUIRED_ROOT_FILES:
        path = root_dir / rel
        if not path.is_file():
            raise FileNotFoundError(f"Required bundle file not found: {path}")
        files.append(path)

    for rel in OPTIONAL_ROOT_FILES:
        path = root_dir / rel
        if path.is_file():
            files.append(path)

    src_pkg = root_dir / "src" / "jurisatlas_mcp"
    if not src_pkg.is_dir():
        raise FileNotFoundError(f"Package source directory not found: {src_pkg}")

    for py_file in sorted(src_pkg.rglob("*.py")):
        if "__pycache__" in py_file.parts:
            continue
        files.append(py_file)

    return files


def build_mcpb(
    root_dir: pathlib.Path = REPO_ROOT,
    output_path: pathlib.Path = DEFAULT_OUTPUT,
) -> pathlib.Path:
    """Build a deterministic `.mcpb` archive and validate it before returning its path."""
    root_dir = pathlib.Path(root_dir).resolve()
    output_path = pathlib.Path(output_path).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    pyproject_data = tomllib.loads((root_dir / "pyproject.toml").read_text(encoding="utf-8"))
    pkg_version = pyproject_data["project"]["version"]
    manifest_data = json.loads((root_dir / "manifest.json").read_text(encoding="utf-8"))

    bundle_files = collect_bundle_files(root_dir)

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in bundle_files:
            arcname = file_path.relative_to(root_dir).as_posix()
            info = zipfile.ZipInfo(filename=arcname, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, file_path.read_bytes())

    validate_mcpb(output_path, expected_version=pkg_version)
    return output_path


def validate_mcpb(
    mcpb_path: pathlib.Path,
    *,
    expected_version: Optional[str] = None,
) -> Dict[str, Any]:
    """Validate an existing `.mcpb` ZIP archive and return summary metadata."""
    mcpb_path = pathlib.Path(mcpb_path)
    if not mcpb_path.is_file():
        raise FileNotFoundError(f"MCPB file does not exist: {mcpb_path}")

    with zipfile.ZipFile(mcpb_path, "r") as zf:
        bad_member = zf.testzip()
        if bad_member is not None:
            raise ValueError(f"Corrupt ZIP member in {mcpb_path}: {bad_member}")

        members = zf.namelist()
        if "manifest.json" not in members:
            raise ValueError("manifest.json missing from .mcpb archive")
        if "pyproject.toml" not in members:
            raise ValueError("pyproject.toml missing from .mcpb archive")

        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        pyproject = tomllib.loads(zf.read("pyproject.toml").decode("utf-8"))
        pyproject_version = pyproject.get("project", {}).get("version")

        validate_manifest_dict(
            manifest,
            expected_version=expected_version or pyproject_version,
            archive_members=members,
        )

    return {
        "path": str(mcpb_path),
        "size_bytes": mcpb_path.stat().st_size,
        "member_count": len(members),
        "members": members,
        "manifest_version": manifest["manifest_version"],
        "package_version": manifest["version"],
        "server_type": manifest["server"]["type"],
        "entry_point": manifest["server"]["entry_point"],
        "tools": [t["name"] for t in manifest["tools"]],
        "prompts": [p["name"] for p in manifest["prompts"]],
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build and validate dist/jurisatlas-mcp.mcpb")
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=DEFAULT_OUTPUT,
        help=f"Output .mcpb path (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate an existing .mcpb archive without rebuilding it.",
    )
    args = parser.parse_args(argv)

    if args.validate_only:
        summary = validate_mcpb(args.output)
    else:
        built = build_mcpb(REPO_ROOT, args.output)
        summary = validate_mcpb(built)

    print(
        f"OK: {summary['path']} ({summary['size_bytes']:,} bytes, "
        f"{summary['member_count']} files, MCPB v{summary['manifest_version']}, "
        f"server.type={summary['server_type']}, {len(summary['tools'])} tools, "
        f"{len(summary['prompts'])} prompts)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
