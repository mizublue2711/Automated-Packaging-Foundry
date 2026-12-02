#!/usr/bin/env python3
"""Generate a clean, deterministic repository tree in TREE.txt."""

from fnmatch import fnmatch
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = REPO_ROOT / "TREE.txt"

IGNORE_DIRS = {
    ".git",
    ".next",
    ".pytest_cache",
    ".venv",
    ".vscode",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    ".idea",
    ".wrangler",
    "venv",
}
IGNORE_FILES = {".DS_Store", "Thumbs.db", "TREE.txt", "*.pyc"}


def generate_tree(dir_path: Path, prefix: str = "") -> list[str]:
    entries = sorted(
        (
            entry
            for entry in dir_path.iterdir()
            if entry.name not in IGNORE_DIRS
            and not (dir_path == REPO_ROOT / ".husky" and entry.name == "_")
            and not any(fnmatch(entry.name, pattern) for pattern in IGNORE_FILES)
        ),
        key=lambda entry: (not entry.is_dir(), entry.name.casefold(), entry.name),
    )
    lines: list[str] = []
    for index, entry in enumerate(entries):
        is_last = index == len(entries) - 1
        connector = "└── " if is_last else "├── "
        is_directory = entry.is_dir()
        lines.append(f"{prefix}{connector}{entry.name}{'/' if is_directory else ''}")
        if is_directory and not entry.is_symlink():
            extension = "    " if is_last else "│   "
            lines.extend(generate_tree(entry, prefix + extension))
    return lines


def main() -> None:
    header = [
        "# =====================================================================",
        "# SỔ HỘ KHẨU DỰ ÁN (AUTOMATED PACKAGING FOUNDRY REPO TREE)",
        "# Cập nhật tự động. Mọi file/folder hợp lệ đều phải có mặt tại đây.",
        "# =====================================================================",
        f"{REPO_ROOT.name}/",
    ]
    content = "\n".join(header + generate_tree(REPO_ROOT)) + "\n"
    OUTPUT_FILE.write_text(content, encoding="utf-8")
    print(f"Updated repository tree: {OUTPUT_FILE.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
