<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="icon256.png" alt="CS2 CFG Vault" width="120">
</p>

<h1 align="center">CS2 CFG Vault</h1>

<p align="center">A desktop tool for managing CFG configuration files for multiple CS2 accounts</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
</p>

## Introduction

CS2 CFG Vault is a desktop tool built with Python and PyQt6 for managing CFG configuration files across multiple CS2 accounts. Create categories by account or scenario, keep files organized, edit and search them, copy to the clipboard with one click, or export ZIP backups to migrate to another device.

## Features

- Category management: create, rename, and delete categories with notes; sample categories are created on first launch
- File management: multi-select import, rename, delete, and view file info; drop a folder to auto-package it as a ZIP archive
- Quick copy: copy a single CFG file, or merge and copy an entire category to the clipboard
- Built-in editor: monospaced font, line numbers, CS2 CFG syntax highlighting, save and cancel support
- Full-text search: matches file names and file contents
- Import/export: export categories as ZIP, import ZIP to restore

## Workflow

```mermaid
flowchart TD
    A[Start CS2 CFG Vault] --> B[Create or select a category]
    B --> C[Import CFG files]
    B --> C2[Drop a folder to auto-package ZIP]
    C --> D[Edit, rename, search, and manage files]
    C2 --> D
    D --> E[Copy to clipboard]
    E --> F[Paste into the CS2 cfg folder]
    D --> G[Export category ZIP]
    G --> H[Back up or share with another device]
    H --> I[Import ZIP on another device]
    I --> B
```

## Usage

### First launch

1. The app creates `configs/cfg_vault.db` and sample categories: 主号, 小号1, 小号2, 训练, 测试
2. You can delete the sample categories and create your own

### Create a category

1. Click “+ 新建分类” (New Category) on the left
2. Enter a category name, optionally add a note
3. The category appears in the left list, and its folder is `configs/<category name>/`

### Import CFG

1. Select a category on the left
2. Click “导入 CFG” (Import CFG) in the middle panel
3. Choose one or more `.cfg` files
4. Files are copied to the category folder and recorded in the database; duplicate names get a number suffix

You can also drag an entire folder onto the middle file list. The app automatically packages it as a ZIP under `configs/<category name>/zips/`.

### Edit CFG

1. Select a CFG file
2. Double-click the file, or click “编辑文件” (Edit File) on the right
3. Edit in the built-in editor with line numbers and syntax highlighting
4. Click “Save” or “Cancel”

### Copy CFG

1. Select a CFG file
2. Click “复制文件” (Copy File) to copy its content to the clipboard
3. Paste it into the `cfg` folder of CS2 in your Steam library

Click “复制整个分类” (Copy Entire Category) to merge and copy all files, separated by `// === file name ===` markers.

### Search

1. Type a keyword in the search box at the top
2. Results match both file names and file contents
3. Clear the search box to return to the current category

### Export and import ZIP

Export:

1. Select a category
2. Click “导出 ZIP” (Export ZIP) on the right
3. Choose a save location to generate a ZIP with all CFG files

Import:

1. Click “导入 ZIP” (Import ZIP), or use the menu “文件 -> 导入 ZIP...” (File -> Import ZIP...)
2. Choose a previously exported ZIP file
3. The app creates a category named after the ZIP file and restores the files; duplicates get an import marker

## Requirements

- Python 3.12+
- PyQt6

## Install and run

```bash
git clone https://github.com/antisali996-dot/CS2-CFG-Vault.git
cd CS2-CFG-Vault
pip install -r requirements.txt
python main.py
```

## Build EXE

Run `build_exe.bat` directly. The script installs dependencies, generates the icon, packages the app with PyInstaller, and creates a desktop shortcut.

You can also build manually:

```bash
pip install pyinstaller
pyinstaller CS2_CFG_Vault.spec
```

## Project structure

```
CS2_CFG_Vault
├── main.py              # Program entry
├── ui/
│   ├── main_window.py   # Main window
│   └── widgets.py       # Custom widgets
├── core/
│   ├── cfg_manager.py   # Config management logic
│   └── file_manager.py  # File operations
├── database/
│   └── database.py      # SQLite database layer
├── configs/             # CFG storage (auto-created at runtime)
├── resources/           # Resource files
├── generate_icon.py     # Icon generation script
├── requirements.txt     # Dependencies
└── README.md            # This document
```

## Data storage

- SQLite database: `configs/cfg_vault.db`
- CFG files: `configs/<category name>/`
- ZIP archives from dropped folders: `configs/<category name>/zips/`

## License

This project is open source under the [MIT License](LICENSE).
