# Smart File Organizer

A lightweight Python CLI tool that automatically sorts cluttered folders (like Downloads or Desktop) into clean categories based on file extensions.

## Features
- Zero external dependencies (uses Python standard library)
- Automatically creates folders: Images, Documents, Videos, Audio, Archives, Code, and Others
- Safe --dry-run mode to preview changes before moving files
- Recursive mode (-r) to organize subfolders
- Duplicate handling with unique naming (e.g., file_1.ext)
- Undo/Log support (--undo) to easily revert operations

## Usage

### 1. Preview changes (Dry Run)
python organizer.py /path/to/your/folder --dry-run

### 2. Organize files
python organizer.py /path/to/your/folder

### 3. Organize recursively (including subfolders)
python organizer.py /path/to/your/folder -r

### 4. Undo previous organization
python organizer.py /path/to/your/folder --undo

## License
MIT License
