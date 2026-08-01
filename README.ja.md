<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="icon256.png" alt="CS2 CFG Vault" width="120">
</p>

<h1 align="center">CS2 CFG Vault</h1>

<p align="center">複数の CS2 アカウントの CFG 設定ファイルを管理するデスクトップツール</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
</p>

## 紹介

CS2 CFG Vault は、Python + PyQt6 で作られた、複数の CS2 アカウントの CFG 設定ファイルを管理するためのデスクトップツールです。アカウントや用途ごとにカテゴリを作成し、CFG ファイルの保存・編集・検索をまとめて行えます。必要なときにワンクリックでクリップボードへコピーし、ZIP でバックアップして別の端末へ移行することもできます。

## 機能

- カテゴリ管理：カテゴリの作成・名前変更・削除、メモ対応。初回起動時にサンプルカテゴリを自動作成
- ファイル管理：複数選択でのインポート、名前変更、削除、ファイル情報の表示。フォルダをドロップすると ZIP として自動保存
- クイックコピー：単一の CFG ファイルをコピー、またはカテゴリ全体をまとめてクリップボードにコピー
- 内蔵エディタ：等幅フォント、行番号、CS2 CFG 構文ハイライト、保存・キャンセル対応
- 全文検索：ファイル名とファイル内容の両方を検索
- インポート/エクスポート：カテゴリを ZIP でエクスポート、ZIP からインポートして復元

## 利用フロー

```mermaid
flowchart TD
    A[CS2 CFG Vault を起動] --> B[カテゴリを作成または選択]
    B --> C[CFG ファイルをインポート]
    B --> C2[フォルダをドロップして ZIP に自動保存]
    C --> D[編集・名前変更・検索・ファイル管理]
    C2 --> D
    D --> E[クリップボードにコピー]
    E --> F[CS2 の cfg フォルダに貼り付け]
    D --> G[カテゴリを ZIP でエクスポート]
    G --> H[バックアップまたは他の端末へ共有]
    H --> I[別の端末で ZIP をインポート]
    I --> B
```

## 使い方

### 初回起動時

1. 起動すると `configs/cfg_vault.db` とサンプルカテゴリ（主号、小号1、小号2、训练、测试）が自動的に作成されます
2. サンプルを削除して自分のカテゴリを作成できます

### カテゴリを作成

1. 左側の「+ 新建分类」（カテゴリを新規作成）をクリック
2. カテゴリ名を入力し、必要に応じてメモを追加
3. カテゴリが左側のリストに表示され、フォルダは `configs/<カテゴリ名>/` になります

### CFG をインポート

1. 左側でカテゴリを選択
2. 中央の「导入 CFG」（CFG をインポート）をクリック
3. `.cfg` ファイルを 1 つ以上選択
4. ファイルはカテゴリフォルダにコピーされデータベースに記録されます。同名のファイルには自動的に番号が付きます

フォルダ全体を中央のファイルリストにドラッグすることもできます。ZIP に自動パッケージされ、`configs/<カテゴリ名>/zips/` に保存されます。

### CFG を編集

1. CFG ファイルを選択
2. ファイルをダブルクリックするか、右側の「编辑文件」（ファイルを編集）をクリック
3. 行番号と構文ハイライト付きのエディタで編集
4. 「保存」（保存）または「取消」（キャンセル）をクリック

### CFG をコピー

1. CFG ファイルを選択
2. 「复制文件」（ファイルをコピー）をクリックすると内容がクリップボードにコピーされます
3. Steam ライブラリの CS2 にある `cfg` フォルダに貼り付けると適用されます

「复制整个分类」（カテゴリ全体をコピー）をクリックすると、すべてのファイルが `// === ファイル名 ===` 区切りでまとめてコピーされます。

### 検索

1. 上部の検索ボックスにキーワードを入力
2. ファイル名とファイル内容の両方が検索されます
3. 検索ボックスを空にすると現在のカテゴリに戻ります

### ZIP のエクスポートとインポート

エクスポート：

1. カテゴリを選択
2. 右側の「导出 ZIP」（ZIP をエクスポート）をクリック
3. 保存先を選び、すべての CFG ファイルを含む ZIP を作成

インポート：

1. 「导入 ZIP」（ZIP をインポート）をクリックするか、メニュー「文件 -> 导入 ZIP...」（ファイル -> ZIP をインポート...）を使用
2. 以前にエクスポートした ZIP ファイルを選択
3. ZIP ファイル名のカテゴリが作成されファイルが復元されます。名前が重複する場合はインポートマーカーが付きます

## 必要環境

- Python 3.12+
- PyQt6

## インストールと実行

```bash
git clone https://github.com/antisali996-dot/CS2-CFG-Vault.git
cd CS2-CFG-Vault
pip install -r requirements.txt
python main.py
```

## EXE のビルド

`build_exe.bat` を実行すると、依存関係のインストール、アイコンの生成、PyInstaller でのパッケージ化、デスクトップショートカットの作成まで自動で行われます。

手動でビルドする場合：

```bash
pip install pyinstaller
pyinstaller CS2_CFG_Vault.spec
```

## プロジェクト構成

```
CS2_CFG_Vault
├── main.py              # プログラムのエントリーポイント
├── ui/
│   ├── main_window.py   # メインウィンドウ
│   └── widgets.py       # カスタムウィジェット
├── core/
│   ├── cfg_manager.py   # 設定管理ロジック
│   └── file_manager.py  # ファイル操作
├── database/
│   └── database.py      # SQLite データベース層
├── configs/             # CFG 保存先（実行時に自動作成）
├── resources/           # リソースファイル
├── generate_icon.py     # アイコン生成スクリプト
├── requirements.txt     # 依存関係
└── README.md            # このドキュメント
```

## データ保存先

- SQLite データベース：`configs/cfg_vault.db`
- CFG ファイル：`configs/<カテゴリ名>/`
- ドロップしたフォルダの ZIP：`configs/<カテゴリ名>/zips/`

## ライセンス

このプロジェクトは [MIT License](LICENSE) で公開されています。
