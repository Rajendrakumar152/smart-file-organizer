import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path

FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx", ".csv"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Code": [".py", ".js", ".html", ".css", ".json", ".java", ".cpp"],
}

CATEGORY_NAMES = set(FILE_CATEGORIES.keys()) | {"Others"}
DEFAULT_LOG_FILE = ".organize_log.json"


def get_category(extension: str) -> str:
    ext = extension.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"


def get_unique_destination(dest_dir: Path, filename: str) -> Path:
    dest_path = dest_dir / filename
    if not dest_path.exists():
        return dest_path

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def iter_files(root_dir: Path, recursive: bool):
    if recursive:
        for item in root_dir.rglob("*"):
            if not item.is_file():
                continue
            rel_parts = item.relative_to(root_dir).parts
            if any(part.startswith(".") for part in rel_parts):
                continue
            # Output category folders ko dobara scan/move hone se roko
            if len(rel_parts) > 1 and rel_parts[0] in CATEGORY_NAMES:
                continue
            yield item
    else:
        for item in root_dir.iterdir():
            if item.is_file() and not item.name.startswith("."):
                yield item


def save_log(log_path: Path, entries: list[dict]):
    if not entries:
        return
    existing = []
    if log_path.exists():
        try:
            existing = json.loads(log_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            existing = []

    existing.extend(entries)
    log_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")


def organize_folder(target_dir: str, dry_run: bool = False, recursive: bool = False, log_file: str = DEFAULT_LOG_FILE):
    folder = Path(target_dir).resolve()
    if not folder.exists() or not folder.is_dir():
        print(f"Error: '{folder}' valid folder nahi hai.")
        return

    log_path = folder / log_file
    moved_count = 0
    new_records = []

    for item in iter_files(folder, recursive=recursive):
        category = get_category(item.suffix)
        dest_dir = folder / category
        dest_path = get_unique_destination(dest_dir, item.name)

        if dry_run:
            print(f"[DRY RUN] {item.relative_to(folder)} -> {dest_path.relative_to(folder)}")
        else:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(item), str(dest_path))
            print(f"Moved: {item.relative_to(folder)} -> {dest_path.relative_to(folder)}")
            new_records.append({
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "source": str(item.resolve()),
                "destination": str(dest_path.resolve()),
            })
        moved_count += 1

    if not dry_run and new_records:
        save_log(log_path, new_records)

    print(f"\nDone! Total files processed: {moved_count}")
    if not dry_run and new_records:
        print(f"Log saved: {log_path}")


def undo_organize(target_dir: str, log_file: str = DEFAULT_LOG_FILE):
    folder = Path(target_dir).resolve()
    log_path = folder / log_file

    if not log_path.exists():
        print(f"Error: Log file '{log_path}' nahi mili.")
        return

    try:
        records = json.loads(log_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print(f"Error: Log file read nahi ho saki ({exc}).")
        return

    restored = 0
    remaining = []

    for entry in reversed(records):
        src = Path(entry["destination"])
        dst = Path(entry["source"])

        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            final_dst = get_unique_destination(dst.parent, dst.name)
            shutil.move(str(src), str(final_dst))
            print(f"Restored: {src.name} -> {final_dst}")
            restored += 1
        else:
            remaining.append(entry)

    remaining.reverse()
    if remaining:
        log_path.write_text(json.dumps(remaining, indent=2), encoding="utf-8")
    else:
        log_path.unlink(missing_ok=True)

    print(f"\nUndo complete! Total files restored: {restored}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Organize files in a folder by type.")
    parser.add_argument("path", help="Path to the folder you want to organize")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without moving files")
    parser.add_argument("-r", "--recursive", action="store_true", help="Also organize files inside subfolders")
    parser.add_argument("--undo", action="store_true", help="Revert moves using the saved log file")
    parser.add_argument("--log-file", default=DEFAULT_LOG_FILE, help="Log file name inside target folder")
    args = parser.parse_args()

    if args.undo:
        undo_organize(args.path, log_file=args.log_file)
    else:
        organize_folder(
            args.path,
            dry_run=args.dry_run,
            recursive=args.recursive,
            log_file=args.log_file,
        )
