"""
database.py - SQLite 数据库层

负责分类和文件信息的持久化存储。
使用 SQLite 存储分类元数据和文件索引信息。
"""

import os
import sqlite3
from datetime import datetime


class Database:
    """数据库管理器，处理分类和文件的 CRUD 操作。"""

    def __init__(self, db_path: str):
        """
        初始化数据库连接。

        Args:
            db_path: 数据库文件路径
        """
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        """创建数据库表（如果不存在）。"""
        cursor = self.conn.cursor()
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                note TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS cfg_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
            );
        """)
        self.conn.commit()

    # ── 分类操作 ──────────────────────────────────────────

    def add_category(self, name: str, note: str = "") -> int:
        """
        添加新分类。

        Returns:
            新分类的 ID
        """
        now = datetime.now().isoformat()
        cursor = self.conn.execute(
            "INSERT INTO categories (name, note, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (name, note, now, now),
        )
        self.conn.commit()
        return cursor.lastrowid

    def delete_category(self, category_id: int):
        """删除分类（级联删除关联文件记录）。"""
        self.conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.conn.commit()

    def rename_category(self, category_id: int, new_name: str):
        """重命名分类。"""
        now = datetime.now().isoformat()
        self.conn.execute(
            "UPDATE categories SET name = ?, updated_at = ? WHERE id = ?",
            (new_name, now, category_id),
        )
        self.conn.commit()

    def update_category_note(self, category_id: int, note: str):
        """更新分类备注。"""
        now = datetime.now().isoformat()
        self.conn.execute(
            "UPDATE categories SET note = ?, updated_at = ? WHERE id = ?",
            (note, now, category_id),
        )
        self.conn.commit()

    def get_all_categories(self) -> list:
        """获取所有分类列表。"""
        cursor = self.conn.execute(
            "SELECT id, name, note, created_at, updated_at FROM categories ORDER BY id"
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_category(self, category_id: int) -> dict:
        """获取单个分类信息。"""
        cursor = self.conn.execute(
            "SELECT id, name, note, created_at, updated_at FROM categories WHERE id = ?",
            (category_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_category_by_name(self, name: str) -> dict:
        """按名称获取分类。"""
        cursor = self.conn.execute(
            "SELECT id, name, note, created_at, updated_at FROM categories WHERE name = ?",
            (name,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    # ── CFG 文件操作 ──────────────────────────────────────

    def add_cfg_file(
        self, category_id: int, name: str, file_path: str, file_size: int = 0
    ) -> int:
        """
        添加 CFG 文件记录。

        Returns:
            新文件记录的 ID
        """
        now = datetime.now().isoformat()
        cursor = self.conn.execute(
            "INSERT INTO cfg_files (category_id, name, file_path, file_size, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (category_id, name, file_path, file_size, now, now),
        )
        self.conn.commit()
        return cursor.lastrowid

    def delete_cfg_file(self, file_id: int):
        """删除 CFG 文件记录。"""
        self.conn.execute("DELETE FROM cfg_files WHERE id = ?", (file_id,))
        self.conn.commit()

    def rename_cfg_file(self, file_id: int, new_name: str):
        """重命名 CFG 文件记录。"""
        now = datetime.now().isoformat()
        self.conn.execute(
            "UPDATE cfg_files SET name = ?, updated_at = ? WHERE id = ?",
            (new_name, now, file_id),
        )
        self.conn.commit()

    def update_cfg_file_path(self, file_id: int, new_path: str):
        """更新 CFG 文件路径。"""
        now = datetime.now().isoformat()
        self.conn.execute(
            "UPDATE cfg_files SET file_path = ?, updated_at = ? WHERE id = ?",
            (new_path, now, file_id),
        )
        self.conn.commit()

    def update_cfg_file_size(self, file_id: int, file_size: int):
        """更新文件大小。"""
        now = datetime.now().isoformat()
        self.conn.execute(
            "UPDATE cfg_files SET file_size = ?, updated_at = ? WHERE id = ?",
            (file_size, now, file_id),
        )
        self.conn.commit()

    def get_files_by_category(self, category_id: int) -> list:
        """获取某个分类下的所有 CFG 文件。"""
        cursor = self.conn.execute(
            "SELECT id, category_id, name, file_path, file_size, created_at, updated_at "
            "FROM cfg_files WHERE category_id = ? ORDER BY name",
            (category_id,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_cfg_file(self, file_id: int) -> dict:
        """获取单个 CFG 文件信息。"""
        cursor = self.conn.execute(
            "SELECT id, category_id, name, file_path, file_size, created_at, updated_at "
            "FROM cfg_files WHERE id = ?",
            (file_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_cfg_file_by_path(self, file_path: str) -> dict:
        """按路径获取 CFG 文件。"""
        cursor = self.conn.execute(
            "SELECT id, category_id, name, file_path, file_size, created_at, updated_at "
            "FROM cfg_files WHERE file_path = ?",
            (file_path,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    # ── 搜索 ──────────────────────────────────────────────

    def search_by_filename(self, keyword: str) -> list:
        """按文件名搜索。"""
        cursor = self.conn.execute(
            "SELECT f.id, f.name, f.file_path, f.file_size, f.updated_at, "
            "c.name as category_name "
            "FROM cfg_files f JOIN categories c ON f.category_id = c.id "
            "WHERE f.name LIKE ? ORDER BY f.name",
            (f"%{keyword}%",),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_all_files(self) -> list:
        """获取所有文件的路径列表（用于内容搜索）。"""
        cursor = self.conn.execute(
            "SELECT f.id, f.name, f.file_path, c.name as category_name "
            "FROM cfg_files f JOIN categories c ON f.category_id = c.id"
        )
        return [dict(row) for row in cursor.fetchall()]

    # ── 维护 ──────────────────────────────────────────────

    def close(self):
        """关闭数据库连接。"""
        self.conn.close()
