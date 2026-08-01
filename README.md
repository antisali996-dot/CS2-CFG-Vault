<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="icon256.png" alt="CS2 CFG Vault" width="120">
</p>

<h1 align="center">CS2 CFG Vault</h1>

<p align="center">一个用于管理多个 CS2 账号 CFG 配置文件的桌面工具</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
</p>

## 介绍

CS2 CFG Vault 是一款基于 Python + PyQt6 的桌面工具，用来管理多个 CS2 账号的 CFG 配置文件。你可以按账号或场景创建分类，把 CFG 文件统一保存、编辑和搜索，需要时一键复制到剪贴板，也可以导出 ZIP 备份或迁移到其他设备。

## 功能

- 分类管理：新建、重命名、删除分类，支持备注；首次启动自动创建示例分类
- 文件管理：多选导入、重命名、删除、查看文件信息；文件夹拖入后自动打包为 ZIP 存档
- 快速复制：复制单个 CFG 文件内容，或把整个分类合并复制到剪贴板
- 内置编辑器：等宽字体、行号、CS2 CFG 语法高亮，支持保存和取消
- 全文搜索：同时匹配文件名和文件内容
- 导入导出：分类导出为 ZIP，也可从 ZIP 导入恢复

## 使用流程

```mermaid
flowchart TD
    A[启动 CS2 CFG Vault] --> B[创建或选择分类]
    B --> C[导入 CFG 文件]
    B --> C2[拖入文件夹自动打包 ZIP]
    C --> D[编辑、重命名、搜索、管理文件]
    C2 --> D
    D --> E[复制到剪贴板]
    E --> F[粘贴到 CS2 cfg 目录]
    D --> G[导出分类 ZIP]
    G --> H[备份或分享给其他设备]
    H --> I[在其他设备导入 ZIP]
    I --> B
```

## 使用说明

### 首次使用

1. 运行程序后会自动创建 `configs/cfg_vault.db` 和示例分类：主号、小号1、小号2、训练、测试
2. 可以删除示例分类，再创建自己的分类

### 新建分类

1. 点击左侧“+ 新建分类”
2. 输入分类名称，可选填备注
3. 分类会出现在左侧列表，对应文件夹为 `configs/<分类名>/`

### 导入 CFG

1. 在左侧选中一个分类
2. 点击中间区域的“导入 CFG”
3. 选择一个或多个 `.cfg` 文件
4. 文件会复制到对应分类目录并记录到数据库；重名文件会自动加序号

也可以直接把整个文件夹拖到中间文件列表，程序会自动打包为 ZIP 存入 `configs/<分类名>/zips/`。

### 编辑 CFG

1. 选中一个 CFG 文件
2. 双击文件，或点击右侧“编辑文件”
3. 在编辑器中修改，编辑器带行号和语法高亮
4. 点击“保存”或“取消”

### 复制 CFG

1. 选中一个 CFG 文件
2. 点击“复制文件”，内容会写入系统剪贴板
3. 粘贴到 Steam 库中 CS2 的 `cfg` 目录即可生效

点击“复制整个分类”会把分类下所有文件合并复制，文件之间用 `// === 文件名 ===` 分隔。

### 搜索

1. 在顶部搜索框输入关键词
2. 结果会同时匹配文件名和文件内容
3. 清空搜索框即可回到当前分类

### 导出与导入 ZIP

导出：

1. 选中一个分类
2. 点击右侧“导出 ZIP”
3. 选择保存位置，生成包含所有 CFG 文件的 ZIP

导入：

1. 点击“导入 ZIP”，或使用菜单“文件 -> 导入 ZIP...”
2. 选择之前导出的 ZIP 文件
3. 程序会以 ZIP 文件名创建分类并恢复文件；分类重名时自动添加导入标记

## 环境要求

- Python 3.12+
- PyQt6

## 安装与运行

```bash
git clone https://github.com/antisali996-dot/CS2-CFG-Vault.git
cd CS2-CFG-Vault
pip install -r requirements.txt
python main.py
```

## 打包 EXE

直接运行 `build_exe.bat`，脚本会自动安装依赖、生成图标、用 PyInstaller 打包，并在桌面创建快捷方式。

也可以手动打包：

```bash
pip install pyinstaller
pyinstaller CS2_CFG_Vault.spec
```

## 项目结构

```
CS2_CFG_Vault
├── main.py              # 程序入口
├── ui/
│   ├── main_window.py   # 主窗口
│   └── widgets.py       # 自定义组件
├── core/
│   ├── cfg_manager.py   # 配置管理逻辑
│   └── file_manager.py  # 文件操作
├── database/
│   └── database.py      # SQLite 数据库层
├── configs/             # CFG 文件存储（运行时自动创建）
├── resources/           # 资源文件
├── generate_icon.py     # 图标生成脚本
├── requirements.txt     # 依赖
└── README.md            # 本文档
```

## 数据存储

- SQLite 数据库：`configs/cfg_vault.db`
- CFG 文件：`configs/<分类名>/`
- 拖入文件夹生成的 ZIP：`configs/<分类名>/zips/`

## 许可证

本项目基于 [MIT License](LICENSE) 开源。
