#!/usr/bin/env python3
"""Reject staged paths that violate the repository's root structure policy."""

import subprocess
import sys
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parent.parent

ALLOWED_ROOT_DIRS = {
    "src",
    "public",
    "scripts",
    "local_assets",
    "docs",
    "tests",
    ".husky",
}
ALLOWED_ROOT_FILES = {
    ".env",
    ".env.example",
    ".gitignore",
    ".npmrc",
    "AGENT-v2.md",
    "AGENT.md",
    "CENTRALIZED_ASSET_VAULT_PIPELINE_PROTOCOL.md",
    "README.md",
    "STATE.json",
    "TREE.txt",
    "bun.lock",
    "index.html",
    "metadata.json",
    "package-lock.json",
    "package.json",
    "tsconfig.json",
    "tsconfig.node.json",
    "vite.config.ts",
}


def get_staged_files() -> list[str]:
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMRT"],
        cwd=REPO_ROOT,
        capture_output=True,
        check=True,
    )
    return [path.decode("utf-8", errors="surrogateescape") for path in result.stdout.split(b"\0") if path]


def main() -> int:
    violations = []
    for file_path in get_staged_files():
        parts = PurePosixPath(file_path).parts
        if len(parts) == 1:
            if parts[0] not in ALLOWED_ROOT_FILES:
                violations.append(f"  ❌ File không được phép tại root: {parts[0]}")
        elif parts[0] not in ALLOWED_ROOT_DIRS:
            violations.append(
                f"  ❌ Thư mục không được phép: {parts[0]}/ (chứa file {file_path})"
            )

    if violations:
        print("\n" + "=" * 75, file=sys.stderr)
        print(
            "🚨 [COMMIT BỊ CHẶN ĐỨNG]: AI Worker đã vi phạm quy định cấu trúc!",
            file=sys.stderr,
        )
        print("=" * 75, file=sys.stderr)
        print("Chi tiết vi phạm:", file=sys.stderr)
        for violation in violations:
            print(violation, file=sys.stderr)
        print(
            "\nHãy xóa file khỏi staging hoặc chuyển file vào đúng thư mục được phép.",
            file=sys.stderr,
        )
        return 1

    print("🛡️ [GATEKEEPER]: Toàn bộ file staged đều nằm trong danh mục cho phép!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
