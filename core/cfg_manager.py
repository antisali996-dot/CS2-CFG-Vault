"""
cfg_manager.py - 配置管理逻辑

负责协调数据库和文件系统的操作，
提供高层 API 供 UI 层调用。
"""

import os
import shutil
import time
import zipfile
from pathlib import Path
from typing import Optional

from database import Database


class CfgManager:
    """CFG 管理器，封装分类和文件的业务逻辑。"""

    def __init__(self, db: Database, config_dir: str):
        """
        Args:
            db: 数据库实例
            config_dir: CFG 文件存储根目录
        """
        self.db = db
        self.config_dir = config_dir
        os.makedirs(config_dir, exist_ok=True)

    # ── 分类管理 ──────────────────────────────────────────

    def create_category(self, name: str, note: str = "") -> dict:
        """
        创建新分类（先写数据库，再创建文件夹）。

        Returns:
            创建后的分类 dict
        """
        cat = self.db.get_category_by_name(name)
        if cat:
            raise ValueError(f"分类 '{name}' 已存在")

        cat_id = self.db.add_category(name, note)
        cat_dir = os.path.join(self.config_dir, name)
        os.makedirs(cat_dir, exist_ok=True)
        return self.db.get_category(cat_id)

    def delete_category(self, category_id: int) -> bool:
        """
        删除分类（数据库 + 文件夹）。

        Returns:
            是否成功
        """
        cat = self.db.get_category(category_id)
        if not cat:
            return False

        # 删除物理文件夹
        cat_dir = os.path.join(self.config_dir, cat["name"])
        if os.path.exists(cat_dir):
            shutil.rmtree(cat_dir)

        self.db.delete_category(category_id)
        return True

    def rename_category(self, category_id: int, new_name: str) -> bool:
        """
        重命名分类（数据库 + 重命名文件夹）。

        Raises:
            ValueError: 新名称与现有分类重复
        """
        cat = self.db.get_category(category_id)
        if not cat:
            return False

        # 检查新名称是否已存在（排除自身）
        existing = self.db.get_category_by_name(new_name)
        if existing and existing["id"] != category_id:
            raise ValueError(f"分类「{new_name}」已存在")

        old_dir = os.path.join(self.config_dir, cat["name"])
        new_dir = os.path.join(self.config_dir, new_name)

        if os.path.exists(old_dir) and old_dir != new_dir:
            os.renames(old_dir, new_dir)

        self.db.rename_category(category_id, new_name)
        return True

    def update_category_note(self, category_id: int, note: str):
        """更新分类备注。"""
        self.db.update_category_note(category_id, note)

    def get_all_categories(self) -> list:
        """获取所有分类。"""
        return self.db.get_all_categories()

    def get_category(self, category_id: int) -> dict:
        """获取单个分类。"""
        return self.db.get_category(category_id)

    # ── CFG 文件管理 ──────────────────────────────────────

    def import_cfg_files(self, category_id: int, src_paths: list[str]) -> list[dict]:
        """
        导入 CFG 文件到指定分类。

        Args:
            category_id: 分类 ID
            src_paths: 源文件路径列表

        Returns:
            导入的文件 dict 列表
        """
        cat = self.db.get_category(category_id)
        if not cat:
            raise ValueError("分类不存在")

        cat_dir = os.path.join(self.config_dir, cat["name"])
        os.makedirs(cat_dir, exist_ok=True)

        imported = []
        for src in src_paths:
            src_path = Path(src)
            if not src_path.exists() or not src_path.is_file():
                continue

            name = src_path.name
            dst = os.path.join(cat_dir, name)

            # 如果目标已存在，添加序号
            counter = 1
            while os.path.exists(dst):
                stem = src_path.stem
                ext = src_path.suffix
                name = f"{stem}_{counter}{ext}"
                dst = os.path.join(cat_dir, name)
                counter += 1

            shutil.copy2(str(src_path), dst)
            file_size = os.path.getsize(dst)
            file_id = self.db.add_cfg_file(category_id, name, dst, file_size)
            imported.append(self.db.get_cfg_file(file_id))

        return imported

    def import_folder_as_zip(self, category_id: int, folder_path: str) -> dict:
        """
        将整个文件夹打包为 ZIP 存入仓库，并注册到数据库。

        Args:
            category_id: 分类 ID
            folder_path: 文件夹路径

        Returns:
            导入的 ZIP 文件 dict
        """
        cat = self.db.get_category(category_id)
        if not cat:
            raise ValueError("分类不存在")

        folder_path = Path(folder_path)
        if not folder_path.exists() or not folder_path.is_dir():
            raise FileNotFoundError(f"文件夹不存在: {folder_path}")

        # 仓库路径：configs/<分类名>/zips/
        cat_dir = os.path.join(self.config_dir, cat["name"])
        zip_dir = os.path.join(cat_dir, "zips")
        os.makedirs(zip_dir, exist_ok=True)

        # ZIP 文件名 = 文件夹名.zip，重名自动加序号
        zip_base = folder_path.name
        zip_name = f"{zip_base}.zip"
        zip_path = os.path.join(zip_dir, zip_name)
        counter = 1
        while os.path.exists(zip_path):
            zip_name = f"{zip_base}_{counter}.zip"
            zip_path = os.path.join(zip_dir, zip_name)
            counter += 1

        # 打包整个文件夹（保持目录结构）
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for file_path in sorted(folder_path.rglob("*")):
                if file_path.is_file():
                    arcname = str(file_path.relative_to(folder_path))
                    zf.write(file_path, arcname)

        file_size = os.path.getsize(zip_path)
        file_id = self.db.add_cfg_file(category_id, zip_name, str(zip_path), file_size)
        return self.db.get_cfg_file(file_id)

    def delete_cfg_file(self, file_id: int) -> bool:
        """
        删除 CFG 文件（数据库 + 物理文件）。

        Returns:
            是否成功
        """
        file_info = self.db.get_cfg_file(file_id)
        if not file_info:
            return False

        # 删除物理文件
        fp = file_info["file_path"]
        if os.path.exists(fp):
            os.remove(fp)

        self.db.delete_cfg_file(file_id)
        return True

    def rename_cfg_file(self, file_id: int, new_name: str) -> bool:
        """
        重命名 CFG 文件（数据库 + 物理文件）。

        Raises:
            ValueError: 新文件名在当前分类下已存在
        """
        file_info = self.db.get_cfg_file(file_id)
        if not file_info:
            return False

        old_path = file_info["file_path"]
        dir_name = os.path.dirname(old_path)
        new_path = os.path.join(dir_name, new_name)

        # 检查文件名冲突（忽略自身）
        if new_name.lower() != file_info["name"].lower() and os.path.exists(new_path):
            raise OSError(f"文件「{new_name}」已存在")

        if os.path.exists(old_path):
            os.rename(old_path, new_path)

        self.db.rename_cfg_file(file_id, new_name)
        self.db.update_cfg_file_path(file_id, new_path)
        self.db.update_cfg_file_size(file_id, os.path.getsize(new_path))
        return True

    def get_files_by_category(self, category_id: int) -> list:
        """获取分类下的所有文件。"""
        return self.db.get_files_by_category(category_id)

    def get_cfg_file(self, file_id: int) -> dict:
        """获取单个文件信息。"""
        return self.db.get_cfg_file(file_id)

    def read_cfg_content(self, file_id: int) -> Optional[str]:
        """读取 CFG 文件内容。"""
        file_info = self.db.get_cfg_file(file_id)
        if not file_info:
            return None
        try:
            with open(file_info["file_path"], "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except FileNotFoundError:
            return None

    def save_cfg_content(self, file_id: int, content: str) -> bool:
        """保存 CFG 文件内容。"""
        file_info = self.db.get_cfg_file(file_id)
        if not file_info:
            return False
        try:
            with open(file_info["file_path"], "w", encoding="utf-8") as f:
                f.write(content)
            self.db.update_cfg_file_size(file_id, os.path.getsize(file_info["file_path"]))
            return True
        except OSError:
            return False

    def copy_cfg_to_clipboard(self, file_id: int) -> Optional[str]:
        """
        将 CFG 文件内容读取出来（便于复制到剪贴板）。

        Returns:
            文件内容字符串
        """
        return self.read_cfg_content(file_id)

    # ── 搜索 ──────────────────────────────────────────────

    def search(self, keyword: str) -> list:
        """
        全局搜索 CFG 文件（文件名 + 文件内容）。

        Returns:
            [{"id": ..., "name": ..., "category_name": ..., "matched_in": "filename|content"}, ...]
        """
        results = []
        # 文件名搜索
        name_results = self.db.search_by_filename(keyword)
        for r in name_results:
            results.append({
                "id": r["id"],
                "name": r["name"],
                "category_name": r["category_name"],
                "matched_in": "filename",
                "file_path": r["file_path"],
            })

        # 文件内容搜索
        all_files = self.db.get_all_files()
        searched_paths = {r["file_path"] for r in name_results}
        for f in all_files:
            if f["file_path"] in searched_paths:
                continue
            try:
                with open(f["file_path"], "r", encoding="utf-8", errors="replace") as fh:
                    if keyword.lower() in fh.read().lower():
                        results.append({
                            "id": f["id"],
                            "name": f["name"],
                            "category_name": f["category_name"],
                            "matched_in": "content",
                            "file_path": f["file_path"],
                        })
            except (FileNotFoundError, OSError):
                continue

        return results

    # ── 维护 ──────────────────────────────────────────────

    def cleanup_stale_records(self):
        """清理数据库中已失效的文件记录（物理文件不存在的）。"""
        all_files = self.db.get_all_files()
        cleaned = 0
        for f in all_files:
            if not os.path.exists(f["file_path"]):
                self.db.delete_cfg_file(f["id"])
                cleaned += 1
        if cleaned:
            print(f"[cleanup] Removed {cleaned} stale file record(s)")

    # ── 导入导出 ──────────────────────────────────────────

    def export_category_to_zip(self, category_id: int, zip_path: str) -> bool:
        """
        将整个分类导出为 ZIP 文件。
        """
        cat = self.db.get_category(category_id)
        if not cat:
            return False

        cat_dir = os.path.join(self.config_dir, cat["name"])
        if not os.path.exists(cat_dir):
            return False

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(cat_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.config_dir)
                    zf.write(file_path, arcname)

        return True

    def import_category_from_zip(self, zip_path: str) -> Optional[dict]:
        """
        从 ZIP 文件导入分类。
        假设 ZIP 内文件夹名即为分类名，或 ZI P 根目录下直接是 CFG 文件。

        Returns:
            创建的分类 dict
        """
        zip_path = Path(zip_path)
        if not zip_path.exists():
            raise FileNotFoundError(f"文件不存在: {zip_path}")

        # 确定分类名（使用 ZIP 文件名，不含扩展名）
        cat_name = zip_path.stem
        existing = self.db.get_category_by_name(cat_name)
        if existing:
            cat_name = f"{cat_name}_import_{int(time.time())}"

        cat = self.create_category(cat_name, note="从 ZIP 导入")

        extract_dir = os.path.join(self.config_dir, cat_name)
        os.makedirs(extract_dir, exist_ok=True)

        with zipfile.ZipFile(str(zip_path), "r") as zf:
            zf.extractall(extract_dir)

        # 处理嵌套目录：将子目录中的文件移到根目录
        for root, _, files in os.walk(extract_dir):
            for file in files:
                src = os.path.join(root, file)
                if root != extract_dir:
                    dst = os.path.join(extract_dir, file)
                    counter = 1
                    while os.path.exists(dst):
                        p = Path(file)
                        dst = os.path.join(extract_dir, f"{p.stem}_{counter}{p.suffix}")
                        counter += 1
                    shutil.move(src, dst)

        # 清理空子目录
        for root, dirs, files in os.walk(extract_dir, topdown=False):
            for d in dirs:
                dpath = os.path.join(root, d)
                try:
                    os.rmdir(dpath)
                except OSError:
                    pass

        # 注册文件到数据库
        for file in sorted(os.listdir(extract_dir)):
            file_path = os.path.join(extract_dir, file)
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                self.db.add_cfg_file(cat["id"], file, file_path, file_size)

        return self.db.get_category(cat["id"])
