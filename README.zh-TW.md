<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="icon256.png" alt="CS2 CFG Vault" width="120">
</p>

<h1 align="center">CS2 CFG Vault</h1>

<p align="center">用於管理多個 CS2 帳號 CFG 設定檔的桌面工具</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
</p>

## 介紹

CS2 CFG Vault 是一款基於 Python + PyQt6 的桌面工具，用於管理多個 CS2 帳號的 CFG 設定檔。你可以依帳號或場景建立分類，統一保存、編輯和搜尋 CFG 檔案，需要時一鍵複製到剪貼簿，也可以匯出 ZIP 備份或遷移到其他裝置。

## 功能

- 分類管理：新增、重新命名、刪除分類，支援備註；首次啟動自動建立範例分類
- 檔案管理：多選匯入、重新命名、刪除、檢視檔案資訊；拖入資料夾後自動打包為 ZIP 封存
- 快速複製：複製單一 CFG 檔案內容，或將整個分類合併複製到剪貼簿
- 內建編輯器：等寬字型、行號、CS2 CFG 語法高亮，支援儲存和取消
- 全文搜尋：同時比對檔案名稱和檔案內容
- 匯入匯出：分類匯出為 ZIP，也可從 ZIP 匯入還原

## 使用流程

```mermaid
flowchart TD
    A[啟動 CS2 CFG Vault] --> B[建立或選擇分類]
    B --> C[匯入 CFG 檔案]
    B --> C2[拖入資料夾自動打包 ZIP]
    C --> D[編輯、重新命名、搜尋、管理檔案]
    C2 --> D
    D --> E[複製到剪貼簿]
    E --> F[貼到 CS2 cfg 目錄]
    D --> G[匯出分類 ZIP]
    G --> H[備份或分享給其他裝置]
    H --> I[在其他裝置匯入 ZIP]
    I --> B
```

## 使用說明

### 首次使用

1. 執行後會自動建立 `configs/cfg_vault.db` 和範例分類：主号、小号1、小号2、训练、测试
2. 可以刪除範例分類，再建立自己的分類

### 建立分類

1. 點擊左側「+ 新建分类」（新增分類）
2. 輸入分類名稱，可選填備註
3. 分類會出現在左側清單，對應資料夾為 `configs/<分類名>/`

### 匯入 CFG

1. 在左側選取一個分類
2. 點擊中間區域的「导入 CFG」（匯入 CFG）
3. 選擇一個或多個 `.cfg` 檔案
4. 檔案會複製到對應分類目錄並記錄到資料庫；重名檔案會自動加上序號

也可以直接把整個資料夾拖到中間檔案清單，程式會自動打包為 ZIP 存入 `configs/<分類名>/zips/`。

### 編輯 CFG

1. 選取一個 CFG 檔案
2. 雙擊檔案，或點擊右側「编辑文件」（編輯檔案）
3. 在編輯器中修改，編輯器帶行號和語法高亮
4. 點擊「保存」（儲存）或「取消」

### 複製 CFG

1. 選取一個 CFG 檔案
2. 點擊「复制文件」（複製檔案），內容會寫入系統剪貼簿
3. 貼到 Steam 收藏庫中 CS2 的 `cfg` 目錄即可生效

點擊「复制整个分类」（複製整個分類）會把分類下所有檔案合併複製，檔案之間用 `// === 檔案名稱 ===` 分隔。

### 搜尋

1. 在頂部搜尋框輸入關鍵字
2. 結果會同時比對檔案名稱和檔案內容
3. 清空搜尋框即可回到目前分類

### 匯出與匯入 ZIP

匯出：

1. 選取一個分類
2. 點擊右側「导出 ZIP」（匯出 ZIP）
3. 選擇儲存位置，產生包含所有 CFG 檔案的 ZIP

匯入：

1. 點擊「导入 ZIP」（匯入 ZIP），或使用選單「文件 -> 导入 ZIP...」（檔案 -> 匯入 ZIP...）
2. 選擇之前匯出的 ZIP 檔案
3. 程式會以 ZIP 檔名建立分類並還原檔案；分類重名時自動加入匯入標記

## 環境需求

- Python 3.12+
- PyQt6

## 安裝與執行

```bash
git clone https://github.com/antisali996-dot/CS2-CFG-Vault.git
cd CS2-CFG-Vault
pip install -r requirements.txt
python main.py
```

## 打包 EXE

直接執行 `build_exe.bat`，腳本會自動安裝依賴、產生圖示、用 PyInstaller 打包，並在桌面建立捷徑。

也可以手動打包：

```bash
pip install pyinstaller
pyinstaller CS2_CFG_Vault.spec
```

## 專案結構

```
CS2_CFG_Vault
├── main.py              # 程式進入點
├── ui/
│   ├── main_window.py   # 主視窗
│   └── widgets.py       # 自訂元件
├── core/
│   ├── cfg_manager.py   # 設定管理邏輯
│   └── file_manager.py  # 檔案操作
├── database/
│   └── database.py      # SQLite 資料庫層
├── configs/             # CFG 檔案儲存（執行時自動建立）
├── resources/           # 資源檔
├── generate_icon.py     # 圖示產生腳本
├── requirements.txt     # 相依套件
└── README.md            # 本文件
```

## 資料儲存

- SQLite 資料庫：`configs/cfg_vault.db`
- CFG 檔案：`configs/<分類名>/`
- 拖入資料夾產生的 ZIP：`configs/<分類名>/zips/`

## 授權

本專案基於 [MIT License](LICENSE) 開源。
