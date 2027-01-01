# Smart File Organizer

A lightweight Python CLI tool that automatically sorts cluttered folders (like Downloads or Desktop) into clean categories based on file extensions.

## Features
- Zero external dependencies (uses Python standard library)
- Automatically creates folders: `Images`, `Documents`, `Videos`, `Audio`, `Archives`, `Code`, and `Others`
- Safe `--dry-run` mode to preview changes before moving files
- Prevents overwriting existing files with the same name

## Usage

### Preview changes (Dry Run)
```bash
python organizer.py /path/to/your/folder --dry-run
