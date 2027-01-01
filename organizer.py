import os
import shutil
import argparse
from pathlib import Path

FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx", ".csv"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Code": [".py", ".js", ".html", ".css", ".json", ".java", ".cpp"],
}

def get_category(extension):
    ext = extension.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"

def organize_folder(target_dir, dry_run=False):
    folder = Path(target_dir).resolve()
    if not folder.exists() or not folder.is_dir():
        print(f"Error: '{folder}' valid folder nahi hai.")
        return

    moved_count = 0
    for item in folder.iterdir():
        if item.is_file() and not item.name.startswith("."):
            category = get_category(item.suffix)
            dest_dir = folder / category
            dest_path = dest_dir / item.name

            if dry_run:
                print(f"[DRY RUN] {item.name} -> {category}/")
            else:
                dest_dir.mkdir(exist_ok=True)
                if dest_path.exists():
                    dest_path = dest_dir / f"{item.stem}_copy{item.suffix}"
                shutil.move(str(item), str(dest_path))
                print(f"Moved: {item.name} -> {category}/")
            moved_count += 1

    print(f"\nDone! Total files processed: {moved_count}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Organize files in a folder by type.")
    parser.add_argument("path", help="Path to the folder you want to organize")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without moving files")
    args = parser.parse_args()

    organize_folder(args.path, dry_run=args.dry_run)
