"""
file_manager.py - 文件操作工具

提供文件和文件夹操作的辅助函数。
"""

import os
import shutil
from pathlib import Path


class FileManager:
    """文件管理器，封装文件系统操作。"""

    @staticmethod
    def get_file_size_str(size_bytes: int) -> str:
        """将字节数转为人类可读的格式。"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"

    @staticmethod
    def get_file_info(file_path: str) -> dict:
        """
        获取文件信息。

        Returns:
            {"name": str, "size": int, "size_str": str, "modified": float, "modified_str": str}
        """
        p = Path(file_path)
        if not p.exists():
            return None

        stat = p.stat()
        from datetime import datetime
        mtime = datetime.fromtimestamp(stat.st_mtime)

        return {
            "name": p.name,
            "size": stat.st_size,
            "size_str": FileManager.get_file_size_str(stat.st_size),
            "modified": stat.st_mtime,
            "modified_str": mtime.strftime("%Y-%m-%d %H:%M:%S"),
        }

    @staticmethod
    def ensure_dir(dir_path: str):
        """确保目录存在。"""
        os.makedirs(dir_path, exist_ok=True)

    @staticmethod
    def copy_file(src: str, dst: str) -> bool:
        """复制文件。"""
        try:
            shutil.copy2(src, dst)
            return True
        except (OSError, shutil.Error):
            return False

    @staticmethod
    def delete_file(file_path: str) -> bool:
        """删除文件。"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except OSError:
            return False

    @staticmethod
    def open_in_explorer(file_path: str):
        """在文件管理器中打开文件所在位置。"""
        import subprocess
        folder = os.path.dirname(file_path)
        if os.path.exists(folder):
            if os.name == "nt":  # Windows
                subprocess.Popen(["explorer", "/select,", os.path.normpath(file_path)])
            else:
                subprocess.Popen(["xdg-open", folder])
