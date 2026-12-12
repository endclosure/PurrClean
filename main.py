#!/usr/bin/env python3
import argparse
import os
import sys
import time
from pathlib import Path

VERSION = "1.0.0"
HOME = Path.home()

CATEGORIES = [
    {
        "key": "temp",
        "name": "Temporary files",
        "paths": ["/tmp", "/var/tmp"],
        "age": 7,
    },
    {
        "key": "cache",
        "name": "User cache",
        "paths": [HOME / ".cache"],
        "age": 7,
    },
    {
        "key": "trash",
        "name": "Trash",
        "paths": [HOME / ".local/share/Trash"],
        "age": 0,
    },
    {
        "key": "packages",
        "name": "Package cache",
        "paths": [
            "/var/cache/apt/archives",
            "/var/cache/pacman/pkg",
            "/var/cache/dnf",
            "/var/cache/zypp/packages",
        ],
        "age": 7,
    },
]

SAFE_ROOTS = [
    "/tmp",
    "/var/tmp",
    "/var/cache/apt/archives",
    "/var/cache/pacman/pkg",
    "/var/cache/dnf",
    "/var/cache/zypp/packages",
    str(HOME / ".cache"),
    str(HOME / ".local/share/Trash"),
]


def color(text, code):
    if sys.stdout.isatty():
        return f"\033[{code}m{text}\033[0m"
    return text


def human(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(value)} B"
            return f"{value:.1f} {unit}"
        value /= 1024


def is_safe(path):
    parent = os.path.realpath(path.parent)
    for root in SAFE_ROOTS:
        if parent == root or parent.startswith(root + os.sep):
            return True
    return False


def collect(paths, age):
    cutoff = time.time() - age * 86400 if age > 0 else None
    items = []
    denied = []

    def on_error(error):
        denied.append(error.filename or str(error))

    for raw in paths:
        root = Path(raw)
        if not root.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False, onerror=on_error):
            for name in list(dirnames):
                if os.path.islink(os.path.join(dirpath, name)):
                    dirnames.remove(name)
                    filenames.append(name)
            for name in filenames:
                path = Path(dirpath) / name
                try:
                    info = path.lstat()
                except OSError:
                    denied.append(str(path))
                    continue
                if cutoff is not None and info.st_mtime >= cutoff:
                    continue
                if not is_safe(path):
                    continue
                items.append((path, info.st_size))
    return items, denied


def remove(items):
    freed = 0
    removed = 0
    failed = 0
    for path, size in items:
        try:
            path.unlink()
            freed += size
            removed += 1
        except OSError:
            failed += 1
    return freed, removed, failed


def select(args):
    keys = [item["key"] for item in CATEGORIES]
    chosen = list(keys)
    if args.only:
        wanted = [part.strip() for part in args.only.split(",") if part.strip()]
        unknown = [part for part in wanted if part not in keys]
        if unknown:
            raise SystemExit(f"Unknown category: {', '.join(unknown)}. Use --list to see them.")
        chosen = wanted
    if args.skip:
        dropped = [part.strip() for part in args.skip.split(",") if part.strip()]
        unknown = [part for part in dropped if part not in keys]
        if unknown:
            raise SystemExit(f"Unknown category: {', '.join(unknown)}. Use --list to see them.")
        chosen = [key for key in chosen if key not in dropped]
    return [item for item in CATEGORIES if item["key"] in chosen]


def ask(question):
    try:
        answer = input(question)
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="purrclean",
        description="Clean temporary files on Linux.",
        epilog="Dry run by default. Add --clean to delete files.",
    )
    parser.add_argument("--clean", action="store_true", help="delete the files, after a confirmation")
    parser.add_argument("--yes", "-y", action="store_true", help="do not ask for confirmation")
    parser.add_argument("--older-than", type=int, metavar="DAYS", help="change the minimum file age (0 = all files)")
    parser.add_argument("--only", metavar="KEYS", help="only these categories: temp,cache,trash,packages")
    parser.add_argument("--skip", metavar="KEYS", help="skip these categories")
    parser.add_argument("--list", action="store_true", help="list the categories and exit")
    parser.add_argument("--version", action="version", version=f"PurrClean {VERSION}")
    args = parser.parse_args(argv)

    if args.older_than is not None and args.older_than < 0:
        raise SystemExit("--older-than must be 0 or more.")

    if args.list:
        for item in CATEGORIES:
            age = f"{item['age']} days" if item["age"] > 0 else "all files"
            print(f"{item['key']:<10} {item['name']:<18} age: {age}")
        return 0

    selected = select(args)
    print(color(f"PurrClean {VERSION}", "1"))
    print()

    total_size = 0
    total_files = 0
    plans = []

    for item in selected:
        age = args.older_than if args.older_than is not None else item["age"]
        items, denied = collect(item["paths"], age)
        size = sum(entry[1] for entry in items)
        plans.append((item, items, size, denied))
        total_size += size
        total_files += len(items)
        note = color(" (no access, try sudo)", "33") if denied and not items else ""
        print(f"  {item['name']:<18} {len(items):>5} files {human(size):>10}{note}")

    print()
    print(f"Total: {total_files} files, {human(total_size)}")
    print()

    if not args.clean:
        print("Dry run. Run with --clean to delete these files.")
        return 0

    if total_files == 0:
        print("Nothing to delete.")
        return 0

    if not args.yes and not ask("Delete these files? [y/N] "):
        print("Cancelled.")
        return 1

    freed = 0
    removed = 0
    failed = 0
    for item, items, size, denied in plans:
        got, count, errors = remove(items)
        freed += got
        removed += count
        failed += errors

    print()
    print(f"Removed {removed} files, freed {human(freed)}.")
    if failed:
        print(color(f"Skipped {failed} files (permission denied or in use).", "33"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
