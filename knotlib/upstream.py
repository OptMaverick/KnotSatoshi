from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any


class UpstreamError(RuntimeError):
    pass


def run(cmd: list[str], cwd: Path | None = None, capture: bool = False) -> str:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=capture,
        check=True,
    )
    return proc.stdout.strip() if capture else ""


def require_tools(*tools: str) -> None:
    missing = [t for t in tools if shutil.which(t) is None]
    if missing:
        raise UpstreamError("Missing required tools: " + ", ".join(missing))


def clone_pinned(config: dict[str, Any], output: Path) -> str:
    require_tools("git")
    if output.exists() and any(output.iterdir()):
        raise UpstreamError(f"Refusing to overwrite non-empty directory: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    up = config["upstream"]
    run([
        "git",
        "clone",
        "--depth",
        "1",
        "--branch",
        up["tag"],
        "--single-branch",
        up["source"],
        str(output),
    ])
    return verify_checkout(config, output, require_clean=True)


def verify_checkout(config: dict[str, Any], output: Path, *, require_clean: bool = True) -> str:
    require_tools("git")
    if not (output / ".git").exists():
        raise UpstreamError(f"Expected a Git checkout at {output}")

    head = run(["git", "rev-parse", "HEAD"], cwd=output, capture=True)
    prefix = str(config["upstream"].get("expected_commit_prefix", ""))
    if prefix and not head.startswith(prefix):
        raise UpstreamError(f"Upstream verification failed: HEAD {head} does not start with {prefix}")

    expected_tag = str(config["upstream"].get("tag", ""))
    tags = run(["git", "tag", "--points-at", "HEAD"], cwd=output, capture=True).splitlines()
    if expected_tag and expected_tag not in tags:
        raise UpstreamError(
            f"Upstream verification failed: HEAD {head} is not tagged {expected_tag}; tags={tags or ['none']}"
        )

    if require_clean:
        dirty = run(["git", "status", "--porcelain=v1", "--untracked-files=no"], cwd=output, capture=True)
        if dirty:
            raise UpstreamError("Refusing to patch a dirty upstream checkout")
    return head
